#!/usr/bin/env python3
"""Update Vmax Workflow from GitHub main, without touching learned rules."""
import argparse
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import tempfile
import uuid
import zipfile

NAME = 'vmax-workflow'
REMOTE = 'https://github.com/longzu-ComputerScience/vmax-workflow.git'
BRANCH = 'main'


def git(repo, *args, binary=False):
    p = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, timeout=120)
    if p.returncode:
        raise RuntimeError('git '+args[0]+' failed: '+p.stderr.decode(errors='replace').strip())
    return p.stdout if binary else p.stdout.decode('utf-8').strip()


def linked(path):
    try:
        s = path.lstat()
        return stat.S_ISLNK(s.st_mode) or bool(getattr(s,'st_file_attributes',0)&0x400)
    except FileNotFoundError:
        return False


def files(root):
    """All tracked skill files are UTF-8 text; normalize LF/CRLF only."""
    if not root.is_dir() or linked(root):
        raise RuntimeError('expected a real skill directory: '+str(root))
    result = {}
    for p in root.rglob('*'):
        if linked(p):
            raise RuntimeError('unexpected link: '+str(p))
        if '__pycache__' in p.relative_to(root).parts or p.is_dir():
            continue
        if not p.is_file():
            raise RuntimeError('unexpected special file: '+str(p))
        data = p.read_bytes()
        data.decode('utf-8')
        result[p.relative_to(root).as_posix()] = hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()
    return result


def digest(mapping):
    return hashlib.sha256(json.dumps(mapping,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def version(root):
    value = (root/'VERSION').read_text(encoding='utf-8').strip()
    version_key(value)
    return value


def version_key(value):
    if not isinstance(value,str) or not re.fullmatch(r'\d+\.\d+\.\d+',value):
        raise RuntimeError('invalid version: '+str(value))
    return tuple(int(n) for n in value.split('.'))


def metadata(root,commit):
    mapping = files(root)
    required = {'VERSION','SKILL.md','scripts/install.py','scripts/update.py','scripts/learn.py','agents/openai.yaml'}
    if not required <= mapping.keys():
        raise RuntimeError('incomplete skill bundle')
    if not (root/'SKILL.md').read_text(encoding='utf-8').startswith('---\nname: '+NAME+'\n'):
        raise RuntimeError('incorrect skill name')
    return {'schema':1,'name':NAME,'version':version(root),'commit':commit,'files':mapping}


def snapshot(repo,sha,dest):
    """Extract regular files from an exact commit; never run downloaded scripts."""
    dest.mkdir(parents=True)
    data = git(repo,'archive','--format=zip',sha,NAME,binary=True)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        total = 0
        for entry in z.infolist():
            p = PurePosixPath(entry.filename)
            if p.is_absolute() or not p.parts or p.parts[0]!=NAME or '..' in p.parts or '\\' in entry.filename or ':' in entry.filename:
                raise RuntimeError('unsafe archive path')
            if entry.is_dir():
                continue
            if stat.S_IFMT(entry.external_attr >> 16) not in (0,stat.S_IFREG):
                raise RuntimeError('non-regular archive file')
            total += entry.file_size
            if total > 10_000_000:
                raise RuntimeError('skill archive too large')
            target = dest.joinpath(*p.parts[1:])
            target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f:
                f.write(z.read(entry))
    metadata(dest,sha)


def source_commit(source):
    repo = source.parent
    if not (repo/'.git').exists():
        return None
    sha = git(repo,'rev-parse','HEAD')
    with tempfile.TemporaryDirectory() as td:
        dest = Path(td)/NAME
        snapshot(repo,sha,dest)
        if files(source)!=files(dest):
            raise RuntimeError('source skill differs from Git HEAD; reconcile first')
    return sha


def paths(home):
    home = Path(home).resolve()
    codex = Path(os.environ.get('CODEX_HOME') or home/'.codex').resolve()
    claude = Path(os.environ.get('CLAUDE_CONFIG_DIR') or home/'.claude').resolve()
    return home/'.agents'/'skills'/NAME, claude/'skills'/NAME, home/'.vmax-agent-workflow', (codex/'AGENTS.md',claude/'CLAUDE.md')


def read(path):
    if linked(path):
        raise RuntimeError('refusing linked file: '+str(path))
    return path.read_bytes() if path.exists() else None


def encode(obj):
    return (json.dumps(obj,indent=2,sort_keys=True)+'\n').encode()


def atomic(path,expected,data):
    if read(path)!=expected:
        raise RuntimeError('concurrent edit: '+str(path))
    fd,tmp = tempfile.mkstemp(prefix='.vmax-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextlib.contextmanager
def lock(path):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    os.close(fd)
    try:
        yield
    finally:
        path.unlink()


def check_topology(home):
    canon,link,state,configs = paths(home)
    if not canon.is_dir() or linked(canon) or linked(state):
        raise RuntimeError('invalid canonical skill or state directory')
    if not linked(link) or not link.is_dir() or not link.samefile(canon):
        raise RuntimeError('Claude shared link conflict')
    if (configs[0].parent/'AGENTS.override.md').exists() or os.path.lexists(configs[0].parent/'skills'/NAME):
        raise RuntimeError('Codex global override or duplicate skill; reconcile first')
    for cfg in configs:
        data=read(cfg) or b''
        start,end=b'<!-- vmax-workflow:start -->',b'<!-- vmax-workflow:end -->'
        if data.count(start)!=1 or data.count(end)!=1 or b'~/.agents/skills/vmax-workflow/SKILL.md' not in data.split(start)[1].split(end)[0]:
            raise RuntimeError('global bootstrap conflict: '+str(cfg))
    if any(os.path.lexists(p) for p in (canon.with_name('vu-workflow'),link.with_name('vu-workflow'),Path(home)/'.vu-agent-workflow')):
        raise RuntimeError('legacy installation or store also exists; reconcile before updating')
    return canon,state


def update_from_repo(home,repo,target,check=False):
    canon,state=check_topology(home)
    manifest=state/'installation.json'
    before=read(manifest)
    if before is None:
        raise RuntimeError('installation manifest missing; run installer with the matching source')
    installed=json.loads(before)
    if installed.get('schema')!=1 or installed.get('name')!=NAME:
        raise RuntimeError('unsupported installation manifest')
    local=files(canon)
    expected=installed.get('files')
    if not isinstance(expected,dict):
        raise RuntimeError('invalid installed file manifest')
    if local!=expected:
        changed=[p for p in sorted(local.keys()|expected.keys()) if local.get(p)!=expected.get(p)]
        raise RuntimeError('local skill conflict (nothing replaced): '+', '.join(changed))
    if version(canon)!=installed.get('version'):
        raise RuntimeError('installed version conflicts with manifest')
    current=installed.get('commit')
    if current is not None:
        if not isinstance(current,str) or not re.fullmatch(r'[0-9a-f]{40}',current):
            raise RuntimeError('invalid installed commit')
        try:
            git(repo,'merge-base','--is-ancestor',current,target)
        except RuntimeError as e:
            raise RuntimeError('installed commit is not a verified ancestor of remote main (merge-base); reconcile history before updating') from e
    with tempfile.TemporaryDirectory(prefix='.vmax-stage-',dir=canon.parent) as td:
        incoming=Path(td)/NAME
        snapshot(repo,target,incoming)
        new=metadata(incoming,target)
        old_v,new_v=version_key(installed['version']),version_key(new['version'])
        if new_v<old_v:
            raise RuntimeError('remote version is older; downgrade refused')
        if current is None and new_v==old_v and local!=new['files']:
            raise RuntimeError('same-version ZIP install with unknown commit; review a matching source first')
        print('Installed:',installed['version'],current or '(ZIP/no commit)')
        print('Remote:   ',new['version'],target)
        if local==new['files']:
            if not check and before!=encode(new):
                atomic(manifest,before,encode(new))
            print('Skill contents already current.')
            return 'current'
        changed=[p for p in sorted(local.keys()|new['files'].keys()) if local.get(p)!=new['files'].get(p)]
        print('Changed files:',', '.join(changed))
        if check:
            print('Update available. No installed files changed.')
            return 'available'
        if files(canon)!=local or read(manifest)!=before:
            raise RuntimeError('concurrent local modification; retry after review')
        backup=state/'update-backups'/uuid.uuid4().hex
        backup.mkdir(parents=True)
        (backup/'installation.json').write_bytes(before)
        previous=backup/'skill'
        canon.rename(previous)
        swapped=False
        try:
            incoming.rename(canon)
            swapped=True
            check_topology(home)
            if files(canon)!=new['files']:
                raise RuntimeError('updated skill hash mismatch')
            atomic(manifest,before,encode(new))
        except BaseException:
            if swapped:
                canon.rename(incoming)
            previous.rename(canon)
            if read(manifest)==encode(new):
                atomic(manifest,encode(new),before)
            raise
        print('Updated successfully. Backup:',backup)
        print('Learning store unchanged. Start new agent sessions.')
        return 'updated'


def run(home,check=False,remote=REMOTE):
    home=Path(home).resolve()
    _,state=check_topology(home)
    with lock(home/'.vmax-workflow-install.lock'):
        with tempfile.TemporaryDirectory(prefix='vmax-fetch-') as td:
            repo=Path(td)/'repo'
            p=subprocess.run(['git','clone','--no-checkout','--single-branch','--branch',BRANCH,remote,str(repo)],capture_output=True,timeout=120)
            if p.returncode:
                raise RuntimeError('Git fetch failed: '+p.stderr.decode(errors='replace').strip())
            return update_from_repo(home,repo,git(repo,'rev-parse','HEAD'),check)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--home',type=Path,default=Path.home())
    p.add_argument('--check',action='store_true',help='check remote and conflicts without updating')
    a=p.parse_args()
    try:
        run(a.home,a.check)
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as e:
        p.exit(1,'ERROR: '+str(e)+'\n')


if __name__=='__main__':
    main()
