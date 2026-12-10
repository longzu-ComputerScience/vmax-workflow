#!/usr/bin/env python3
"""Install the shared user-level skill without overwriting existing skills or instructions."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import uuid

START = '<!-- vu-workflow:start -->'
END = '<!-- vu-workflow:end -->'
BLOCK = '''

# Vu's engineering workflow
<!-- vu-workflow:start -->
- For coding, research, review, debugging, experiments, deployments, product/design, technical artifacts or substantial delegation, apply `vu-workflow` from `~/.agents/skills/vu-workflow/SKILL.md` (Codex: `$vu-workflow`; Claude Code: `/vu-workflow`). If automatic skill discovery is unavailable, read that path directly. For simple tasks apply the quick path, without unnecessary search or reports.
- Preserve applicable project instructions and scoped permissions; follow the skill's controlled learning process rather than editing global instructions directly.
<!-- vu-workflow:end -->
'''.encode('utf-8')


def files(root):
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def replace(path, old, new):
    if (path.read_bytes() if path.exists() else None) != old:
        raise RuntimeError('concurrent edit detected: '+str(path))
    fd, name = tempfile.mkstemp(dir=path.parent, prefix='.vu-install-')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(new); f.flush(); os.fsync(f.fileno())
        os.replace(name,path)
    finally:
        if os.path.exists(name): os.unlink(name)


def install(home, source):
    home, source = Path(home).resolve(), Path(source).resolve()
    canon = home/'.agents'/'skills'/'vu-workflow'
    claude_home = Path(os.environ.get('CLAUDE_CONFIG_DIR') or home/'.claude')
    codex_home = Path(os.environ.get('CODEX_HOME') or home/'.codex')
    link = claude_home/'skills'/'vu-workflow'
    configs = [codex_home/'AGENTS.md',claude_home/'CLAUDE.md']
    if (codex_home/'AGENTS.override.md').is_file():
        raise RuntimeError('AGENTS.override.md exists; inspect before changing global instructions')
    if (codex_home/'skills'/'vu-workflow').exists() and not (codex_home/'skills'/'vu-workflow').samefile(canon):
        raise RuntimeError('duplicate legacy Codex skill; reconcile manually')
    originals = {}
    for cfg in configs:
        old = cfg.read_bytes() if cfg.exists() else None
        if old is not None:
            s = old.decode('utf-8-sig')
            if START in s or END in s:
                if s.count(START)!=1 or s.count(END)!=1 or BLOCK.strip() not in old:
                    raise RuntimeError('existing different bootstrap: '+str(cfg))
        originals[cfg]=old
    if canon.exists() and files(canon)!=files(source):
        raise RuntimeError('existing different skill; review instead of overwrite')
    if os.path.lexists(link) and (not canon.exists() or not link.samefile(canon)):
        raise RuntimeError('existing separate Claude skill; review instead of overwrite')
    state=home/'.vu-agent-workflow'; state.mkdir(parents=True,exist_ok=True)
    lock=state/'install.lock'; fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600); os.close(fd)
    try:
        # Preserve an exact previous instruction copy before modifying either file.
        backup = state/'install-backups'/uuid.uuid4().hex
        backup.mkdir(parents=True)
        for cfg,old in originals.items():
            if old is not None: (backup/cfg.name).write_bytes(old)
        canon.parent.mkdir(parents=True,exist_ok=True)
        if not canon.exists():
            stage=Path(tempfile.mkdtemp(prefix='.vu-stage-',dir=canon.parent))
            try:
                shutil.copytree(source,stage/'vu-workflow',ignore=shutil.ignore_patterns('__pycache__'))
                (stage/'vu-workflow').rename(canon)
            finally:
                shutil.rmtree(stage)
        link.parent.mkdir(parents=True,exist_ok=True)
        if not os.path.lexists(link):
            if os.name=='nt':
                subprocess.run(['cmd.exe','/d','/c','mklink','/J',str(link),str(canon)],check=True)
            else:
                link.symlink_to(canon,target_is_directory=True)
        if not link.samefile(canon) or files(canon)!=files(source) or files(link)!=files(source):
            raise RuntimeError('shared path or file hash verification failed')
        for cfg,old in originals.items():
            cfg.parent.mkdir(parents=True,exist_ok=True)
            if old is None or BLOCK.strip() not in old:
                replace(cfg,old,(old or b'')+BLOCK)
        for cfg,old in originals.items():
            data=cfg.read_bytes()
            if not data.startswith(old or b'') or data.count(START.encode())!=1:
                raise RuntimeError('bootstrap verification failed: '+str(cfg))
        print('Canonical:',canon)
        print('Claude link:',link,'samefile=',link.samefile(canon))
        print('Verified skill files:',len(files(canon)))
        print('Original instruction backups:',backup)
        for cfg in configs: print('Verified bootstrap:',cfg)
    finally:
        lock.unlink()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--home',type=Path,default=Path.home())
    a=p.parse_args();install(a.home,Path(__file__).resolve().parents[1])
