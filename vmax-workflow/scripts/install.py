#!/usr/bin/env python3
"""Install or migrate the shared Vmax Workflow skill without erasing user data."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

from update import (NAME, atomic, check_topology, digest, encode, files, linked,
                    lock, metadata, paths, read, source_commit)

LEGACY = 'vu-workflow'
LEGACY_DIGEST = '19c1766c499ae54e6dc08926c386fe416c1dbebad00404aba4ce52094c5acd69'
BLOCK = """
# Vmax engineering workflow
<!-- vmax-workflow:start -->
- For coding, research, review, debugging, experiments, deployments, product/design, technical artifacts or substantial delegation, apply `vmax-workflow` from `~/.agents/skills/vmax-workflow/SKILL.md` (Codex: `$vmax-workflow`; Claude Code: `/vmax-workflow`). If automatic skill discovery is unavailable, read that path directly. For simple tasks apply the quick path, without unnecessary search or reports.
- Preserve applicable project instructions and scoped permissions; follow the skill's controlled learning process rather than editing global instructions directly.
<!-- vmax-workflow:end -->
""".strip().encode()
OLD_BLOCK = BLOCK.replace(b'Vmax engineering workflow',b"Vu's engineering workflow").replace(NAME.encode(),LEGACY.encode())


def check_link(link,canon):
    if not linked(link) or not link.is_dir() or not link.samefile(canon):
        raise RuntimeError('not the expected shared Claude link: '+str(link))


def make_link(link,canon):
    link.parent.mkdir(parents=True,exist_ok=True)
    if os.name=='nt':
        subprocess.run(['cmd.exe','/d','/c','mklink','/J',str(link),str(canon)],check=True)
    else:
        link.symlink_to(canon,target_is_directory=True)
    check_link(link,canon)


def remove_link(link,canon):
    check_link(link,canon)
    if os.name=='nt' and not link.is_symlink():
        link.rmdir()
    else:
        link.unlink()


def matching_block(old,block,name):
    old=old or b''
    for marker in (b':start -->',b':end -->'):
        if old.count(b'<!-- '+name.encode()+marker)!=1:
            raise RuntimeError('missing or duplicate bootstrap marker: '+name)
    for candidate in (block,block.replace(b'\n',b'\r\n')):
        if candidate in old:
            return candidate
    raise RuntimeError('customized bootstrap block; reconcile before migrating')


def install(home,source,commit=None,migrate=False,accepted_digest=None):
    home,source=Path(home).resolve(),Path(source).resolve()
    info=metadata(source,commit)
    canon,link,state,configs=paths(home)
    oldcanon,oldlink,oldstate=canon.with_name(LEGACY),link.with_name(LEGACY),home/'.vu-agent-workflow'
    codex=configs[0].parent
    with lock(home/'.vmax-workflow-install.lock'):
        if (codex/'AGENTS.override.md').exists() or any(os.path.lexists(codex/'skills'/n) for n in (NAME,LEGACY)):
            raise RuntimeError('Codex override or duplicate skill; reconcile manually')
        legacy=any(os.path.lexists(p) for p in (oldcanon,oldlink,oldstate))
        if legacy and not migrate:
            raise RuntimeError('legacy Vu Workflow detected; use --migrate-legacy')
        if migrate:
            if not legacy or any(os.path.lexists(p) for p in (canon,link,state)):
                raise RuntimeError('missing legacy install or new and old paths coexist')
            if not oldstate.is_dir() or linked(oldstate):
                raise RuntimeError('legacy state missing or linked')
            if any((oldstate/n).exists() for n in ('install.lock','writer.lock')):
                raise RuntimeError('legacy writer or installer active; close sessions')
            check_link(oldlink,oldcanon)
            fp=digest(files(oldcanon))
            if fp!=LEGACY_DIGEST and fp!=accepted_digest:
                raise RuntimeError('legacy skill modified; review files and explicitly accept fingerprint '+fp)
        elif os.path.lexists(canon) or os.path.lexists(link):
            check_topology(home)
            if files(canon)!=info['files']:
                raise RuntimeError('different installed skill; use update.py')
            manifest=state/'installation.json'
            previous=read(manifest)
            if previous is None:
                atomic(manifest,None,encode(info))
            else:
                import json
                existing=json.loads(previous)
                if existing.get('files')!=info['files'] or existing.get('version')!=info['version']:
                    raise RuntimeError('installation manifest conflict')
            print('Already installed:',canon)
            return
        if linked(state) or (state/'installation.json').exists() or (state/'install.lock').exists():
            raise RuntimeError('state manifest or lock conflict')
        originals={cfg:read(cfg) for cfg in configs}
        changes={}
        for cfg,old in originals.items():
            if migrate:
                variant=matching_block(old,OLD_BLOCK,LEGACY)
                if b'vmax-workflow:start' in old or b'vmax-workflow:end' in old:
                    raise RuntimeError('new bootstrap already exists')
                new=BLOCK.replace(b'\n',b'\r\n') if b'\r\n' in variant else BLOCK
                changes[cfg]=old.replace(variant,new,1)
            else:
                if any(n.encode()+m in (old or b'') for n in (NAME,LEGACY) for m in (b':start',b':end')):
                    raise RuntimeError('orphaned bootstrap block: '+str(cfg))
                changes[cfg]=(old or b'')+b'\n\n'+BLOCK+b'\n'
        # Stage complete source before any changes to the old installation.
        canon.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.vmax-stage-',dir=canon.parent) as td:
            stage=Path(td)/NAME
            shutil.copytree(source,stage,ignore=shutil.ignore_patterns('__pycache__'))
            if files(stage)!=info['files']:
                raise RuntimeError('staged file hash mismatch')
            moved_state=moved_skill=removed_link=made_canon=made_link=False
            written=[]
            manifest=state/'installation.json'
            try:
                if migrate:
                    oldstate.rename(state)
                    moved_state=True
                state.mkdir(parents=True,exist_ok=True)
                backup=state/'install-backups'/uuid.uuid4().hex
                backup.mkdir(parents=True)
                for cfg,old in originals.items():
                    if old is not None:
                        (backup/cfg.name).write_bytes(old)
                if migrate:
                    remove_link(oldlink,oldcanon)
                    removed_link=True
                    oldcanon.rename(backup/'legacy-skill')
                    moved_skill=True
                stage.rename(canon)
                made_canon=True
                make_link(link,canon)
                made_link=True
                for cfg,new in changes.items():
                    cfg.parent.mkdir(parents=True,exist_ok=True)
                    atomic(cfg,originals[cfg],new)
                    written.append(cfg)
                atomic(manifest,None,encode(info))
                check_topology(home)
                if files(canon)!=info['files']:
                    raise RuntimeError('installed skill hash mismatch')
                print('Installed:',canon,'version:',info['version'],'commit:',commit)
                print('Claude link:',link)
                print('Backup:',backup)
            except BaseException:
                for cfg in reversed(written):
                    old=originals[cfg]
                    if old is None:
                        if read(cfg)!=changes[cfg]:
                            raise RuntimeError('rollback conflict: '+str(cfg))
                        cfg.unlink()
                    else:
                        atomic(cfg,changes[cfg],old)
                if read(manifest)==encode(info):
                    manifest.unlink()
                if made_link or (made_canon and linked(link) and link.exists() and link.samefile(canon)):
                    remove_link(link,canon)
                if made_canon:
                    canon.rename(stage)
                if moved_skill:
                    (backup/'legacy-skill').rename(oldcanon)
                if removed_link:
                    make_link(oldlink,oldcanon)
                if moved_state:
                    state.rename(oldstate)
                raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--home',type=Path,default=Path.home())
    p.add_argument('--migrate-legacy',action='store_true')
    p.add_argument('--accept-legacy-digest',help='exact reviewed fingerprint of a modified legacy installation')
    a=p.parse_args()
    try:
        if a.accept_legacy_digest and not a.migrate_legacy:
            raise RuntimeError('--accept-legacy-digest requires --migrate-legacy')
        source=Path(__file__).resolve().parents[1]
        install(a.home,source,source_commit(source),a.migrate_legacy,a.accept_legacy_digest)
    except (OSError,ValueError,RuntimeError,subprocess.SubprocessError) as e:
        p.exit(1,'ERROR: '+str(e)+'\n')


if __name__=='__main__':
    main()
