#!/usr/bin/env python3
"""Local cooperative append-only learning store. No network or dependencies."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid
from datetime import datetime, timezone

TOPICS = ('context','research','delegation','engineering','experiment','design',
          'writing','verification','permissions','efficiency')
FIELDS = ('agent','topic','rule','evidence','baseline','evaluation','scope',
          'conflict_review','user_confirmation')


def now():
    return datetime.now(timezone.utc).isoformat()


def normalized(s):
    return ' '.join(s.casefold().split()).rstrip('.!?')


def validate(p, active=False):
    if not isinstance(p, dict) or set(p) != set(FIELDS):
        raise ValueError('proposal fields must exactly match learning.md')
    for k in FIELDS:
        if not isinstance(p[k], str) or len(p[k]) > (500 if k == 'rule' else 2000):
            raise ValueError('invalid length/type for ' + k)
        if k != 'user_confirmation' and not p[k].strip():
            raise ValueError('missing ' + k)
    if p['scope'] != 'global' or p['topic'] not in TOPICS:
        raise ValueError('only global lessons in a known topic; keep project rules local')
    if active and (not p['user_confirmation'].strip() or p['topic'] == 'permissions'):
        raise ValueError('explicit durable confirmation required; permission changes require core review')


def read_json(p):
    return json.loads(p.read_text(encoding='utf-8'))


def write_new(path, obj):
    if path.exists():
        raise ValueError('record already exists')
    fd, name = tempfile.mkstemp(prefix='.tmp-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write('\n')
            f.flush()
            os.fsync(f.fileno())
        # Unique proposal IDs or a held exclusive writer lock protect destination.
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)


class Store:
    def __init__(self, root):
        self.root = Path(root)
        self.proposals = self.root / 'proposals'
        self.events = self.root / 'events'
        self.proposals.mkdir(parents=True, exist_ok=True)
        self.events.mkdir(parents=True, exist_ok=True)

    @contextlib.contextmanager
    def writer(self):
        lock = self.root / 'writer.lock'
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            raise ValueError('writer lock exists; reconcile after current writer finishes') from None
        try:
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(f'{os.getpid()} {now()}\n')
            yield
        finally:
            lock.unlink()

    def snapshot(self):
        files = sorted(self.events.glob('*.json'))
        h = hashlib.sha256()
        active = {}
        for f in files:
            raw = f.read_bytes()
            h.update(f.name.encode('ascii') + b'\0' + raw + b'\0')
            e = json.loads(raw)
            if e['action'] == 'promote':
                active[e['id']] = e['proposal']
            elif e['action'] == 'revoke':
                if e['id'] not in active:
                    raise ValueError('invalid history: revocation without active rule')
                del active[e['id']]
            else:
                raise ValueError('unknown event type')
        return h.hexdigest(), active, len(files)

    def propose(self, p):
        validate(p)
        id_ = uuid.uuid4().hex
        write_new(self.proposals / (id_ + '.json'), {'id': id_, 'created': now(), 'proposal': p})
        return id_

    def get_proposal(self, id_):
        if not re.fullmatch('[a-f0-9]{32}', id_):
            raise ValueError('invalid proposal ID')
        return read_json(self.proposals / (id_ + '.json'))['proposal']

    def promote(self, id_, expected):
        with self.writer():
            revision, active, count = self.snapshot()
            if revision != expected:
                raise ValueError('stale revision; re-read and reconcile')
            p = self.get_proposal(id_)
            validate(p, active=True)
            if id_ in active or any(normalized(x['rule']) == normalized(p['rule']) for x in active.values()):
                raise ValueError('duplicate active rule')
            # Never re-activate an old proposal after revocation; create a new reviewed proposal.
            if any(read_json(f)['id'] == id_ for f in self.events.glob('*.json')):
                raise ValueError('proposal already used')
            write_new(self.events / f'{count+1:09d}.json', {
                'action':'promote', 'id':id_, 'proposal':p, 'at':now(), 'base_revision':revision})
            return self.snapshot()[0]

    def revoke(self, id_, expected, approval):
        if not approval.strip():
            raise ValueError('explicit user approval reference required')
        with self.writer():
            revision, active, count = self.snapshot()
            if revision != expected:
                raise ValueError('stale revision; re-read and reconcile')
            if id_ not in active:
                raise ValueError('not an active rule')
            write_new(self.events / f'{count+1:09d}.json', {
                'action':'revoke','id':id_,'approval':approval,'at':now(),'base_revision':revision})
            return self.snapshot()[0]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--store', type=Path, default=Path.home()/'.vmax-agent-workflow')
    sub = p.add_subparsers(dest='action', required=True)
    sub.add_parser('pending')
    li = sub.add_parser('list'); li.add_argument('--topic', action='append', choices=TOPICS)
    pr = sub.add_parser('propose'); pr.add_argument('--file', required=True)
    pm = sub.add_parser('promote'); pm.add_argument('id'); pm.add_argument('--expected', required=True)
    pm.add_argument('--decision', required=True, choices=['user-confirmed'])
    rv = sub.add_parser('revoke'); rv.add_argument('id'); rv.add_argument('--expected', required=True)
    rv.add_argument('--approval', required=True)
    a = p.parse_args()
    try:
        st = Store(a.store)
        if a.action == 'propose':
            obj = json.load(sys.stdin) if a.file == '-' else read_json(Path(a.file))
            result = {'id':st.propose(obj), 'status':'pending'}
        elif a.action == 'promote':
            result = {'revision':st.promote(a.id, a.expected), 'status':'promoted'}
        elif a.action == 'revoke':
            result = {'revision':st.revoke(a.id,a.expected,a.approval), 'status':'revoked'}
        elif a.action == 'pending':
            used = {read_json(f)['id'] for f in st.events.glob('*.json')}
            result = [read_json(f) for f in sorted(st.proposals.glob('*.json')) if f.stem not in used]
        else:
            rev, active, _ = st.snapshot()
            result = {'revision':rev,'rules':[{ 'id':k, 'topic':v['topic'], 'rule':v['rule']}
                      for k,v in active.items() if not a.topic or v['topic'] in a.topic]}
        print(json.dumps(result, ensure_ascii=True, indent=2))
    except (ValueError, OSError, KeyError) as e:
        print('ERROR: ' + str(e), file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    sys.exit(main())
