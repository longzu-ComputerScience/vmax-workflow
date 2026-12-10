"""Isolated integration tests for install, migration and update."""
import json
import os
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch

import install
import update
from learn import Store


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.home=self.root/'home'
        self.home.mkdir()
        env=patch.dict(os.environ,{'CODEX_HOME':str(self.home/'.codex'),'CLAUDE_CONFIG_DIR':str(self.home/'.claude')})
        env.start()
        self.addCleanup(env.stop)
        self.repo=self.root/'repo'
        self.repo.mkdir()
        self.source=self.repo/update.NAME
        shutil.copytree(Path(__file__).resolve().parents[1],self.source,ignore=shutil.ignore_patterns('__pycache__'))
        update.git(self.repo,'init','-b','main')
        update.git(self.repo,'config','user.name','Test')
        update.git(self.repo,'config','user.email','test@example.invalid')
        update.git(self.repo,'config','core.autocrlf','false')
        self.first=self.commit('initial')
        self.canon,self.link,self.state,self.configs=update.paths(self.home)
        for c in self.configs:
            c.parent.mkdir(parents=True,exist_ok=True)
            c.write_bytes(b'Existing user instructions.\n')

    def commit(self,msg):
        update.git(self.repo,'add','.')
        update.git(self.repo,'commit','-m',msg)
        return update.git(self.repo,'rev-parse','HEAD')

    def setup_install(self):
        install.install(self.home,self.source,update.source_commit(self.source))

    def change(self,v='1.2.0'):
        (self.source/'VERSION').write_text(v+'\n',encoding='utf-8')
        p=self.source/'SKILL.md'
        p.write_text(p.read_text(encoding='utf-8')+'\nA test revision.\n',encoding='utf-8')
        return self.commit('new skill')

    def test_install_repeat(self):
        self.setup_install()
        self.setup_install()
        self.assertTrue(self.link.samefile(self.canon))
        self.assertEqual(update.files(self.canon),update.files(self.source))
        self.assertEqual(json.loads((self.state/'installation.json').read_text())['commit'],self.first)
        for c in self.configs:
            self.assertTrue(c.read_bytes().startswith(b'Existing user instructions.\n'))
            self.assertEqual(c.read_bytes().count(b'<!-- vmax-workflow:start -->'),1)

    def test_update_check_backup_learning(self):
        self.setup_install()
        st=Store(self.state)
        p=dict(agent='test',topic='verification',rule='Test rule',evidence='Test evidence',baseline='Baseline',evaluation='Trial',scope='global',conflict_review='Reviewed',user_confirmation='Synthetic confirmation')
        id_=st.propose(p)
        st.promote(id_,st.snapshot()[0])
        def lessons():
            return {p.relative_to(self.state).as_posix():p.read_bytes() for d in ('proposals','events') for p in (self.state/d).glob('*.json')}
        prior=lessons()
        sha=self.change()
        before=update.files(self.canon)
        manifest=(self.state/'installation.json').read_bytes()
        self.assertEqual(update.run(self.home,True,str(self.repo)),'available')
        self.assertEqual(update.files(self.canon),before)
        self.assertEqual((self.state/'installation.json').read_bytes(),manifest)
        self.assertEqual(update.run(self.home,False,str(self.repo)),'updated')
        self.assertEqual(update.files(self.canon),update.files(self.source))
        self.assertTrue(self.link.samefile(self.canon))
        self.assertEqual(json.loads((self.state/'installation.json').read_text())['commit'],sha)
        self.assertEqual(update.run(self.home,False,str(self.repo)),'current')
        self.assertEqual(prior,lessons())
        self.assertTrue(any(update.files(b)==before for b in (self.state/'update-backups').glob('*/skill')))

    def test_local_conflict(self):
        self.setup_install()
        self.change()
        (self.canon/'SKILL.md').write_text('local edit',encoding='utf-8')
        with self.assertRaisesRegex(RuntimeError,'local skill conflict'):
            update.run(self.home,False,str(self.repo))
        self.assertEqual((self.canon/'SKILL.md').read_text(),'local edit')

    def test_untracked_conflict(self):
        self.setup_install()
        self.change()
        (self.canon/'user-notes.md').write_text('keep me')
        with self.assertRaisesRegex(RuntimeError,'user-notes'):
            update.run(self.home,False,str(self.repo))
        self.assertTrue((self.canon/'user-notes.md').exists())

    def test_downgrade(self):
        self.setup_install()
        self.change('0.9.0')
        with self.assertRaisesRegex(RuntimeError,'downgrade'):
            update.run(self.home,False,str(self.repo))

    def test_same_version_new_commit(self):
        self.setup_install()
        sha=self.change(update.version(self.source))
        self.assertEqual(update.run(self.home,False,str(self.repo)),'updated')
        self.assertEqual(json.loads((self.state/'installation.json').read_text())['commit'],sha)

    def test_docs_only_commit(self):
        self.setup_install()
        (self.repo/'README.md').write_text('documentation only')
        sha=self.commit('docs')
        self.assertEqual(update.run(self.home,False,str(self.repo)),'current')
        self.assertEqual(json.loads((self.state/'installation.json').read_text())['commit'],sha)

    def test_divergent_history(self):
        self.setup_install()
        update.git(self.repo,'checkout','--orphan','unrelated')
        update.git(self.repo,'commit','-m','unrelated')
        update.git(self.repo,'branch','-M','main')
        with self.assertRaisesRegex(RuntimeError,'merge-base'):
            update.run(self.home,False,str(self.repo))

    def test_invalid_bootstrap(self):
        self.setup_install()
        self.change()
        self.configs[0].write_bytes(b'custom')
        with self.assertRaisesRegex(RuntimeError,'bootstrap'):
            update.run(self.home,False,str(self.repo))

    def test_rollback(self):
        self.setup_install()
        self.change()
        before=update.files(self.canon)
        meta=(self.state/'installation.json').read_bytes()
        with patch.object(update,'atomic',side_effect=RuntimeError('simulated metadata failure')):
            with self.assertRaisesRegex(RuntimeError,'simulated'):
                update.run(self.home,False,str(self.repo))
        self.assertEqual(update.files(self.canon),before)
        self.assertEqual((self.state/'installation.json').read_bytes(),meta)
        self.assertTrue(self.link.samefile(self.canon))

    def test_legacy_migration(self):
        old=self.canon.with_name('vu-workflow')
        link=self.link.with_name('vu-workflow')
        state=self.home/'.vu-agent-workflow'
        old.mkdir(parents=True)
        (old/'SKILL.md').write_text('legacy custom content')
        state.mkdir()
        (state/'private-note.txt').write_text('keep')
        st=Store(state)
        p=dict(agent='test',topic='verification',rule='Legacy rule',evidence='Test evidence',baseline='Baseline',evaluation='Trial',scope='global',conflict_review='Reviewed',user_confirmation='Synthetic confirmation')
        st.promote(st.propose(p),st.snapshot()[0])
        previous=st.snapshot()
        install.make_link(link,old)
        for c in self.configs:
            c.write_bytes(c.read_bytes()+b'\n'+install.OLD_BLOCK+b'\n')
        with self.assertRaisesRegex(RuntimeError,'legacy skill modified'):
            install.install(self.home,self.source,self.first,True)
        self.assertTrue(old.exists())
        install.install(self.home,self.source,self.first,True,update.digest(update.files(old)))
        self.assertFalse(old.exists())
        self.assertFalse(os.path.lexists(link))
        self.assertFalse(state.exists())
        self.assertEqual((self.state/'private-note.txt').read_text(),'keep')
        self.assertEqual(Store(self.state).snapshot(),previous)
        self.assertTrue(self.link.samefile(self.canon))
        self.assertTrue(any((b/'SKILL.md').read_text()=='legacy custom content' for b in (self.state/'install-backups').glob('*/legacy-skill')))
        for c in self.configs:
            self.assertIn(b'Existing user instructions.',c.read_bytes())
            self.assertNotIn(b'<!-- vu-workflow:start -->',c.read_bytes())

    def test_dirty_source(self):
        (self.source/'SKILL.md').write_text('changed')
        with self.assertRaisesRegex(RuntimeError,'differs from Git HEAD'):
            update.source_commit(self.source)

    def test_update_lock(self):
        self.setup_install()
        with update.lock(self.home/'.vmax-workflow-install.lock'):
            with self.assertRaises(FileExistsError):
                update.run(self.home,False,str(self.repo))


if __name__=='__main__':
    unittest.main()
