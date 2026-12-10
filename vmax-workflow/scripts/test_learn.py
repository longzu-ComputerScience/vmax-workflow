"""Isolated regression tests; never writes to the actual user's store."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import tempfile
import unittest
from learn import Store


def sample(rule='Check actual target runtime.', topic='verification', confirmation='synthetic user confirmation'):
    return dict(agent='test',topic=topic,rule=rule,evidence='synthetic failing case',
        baseline='synthetic old failure',evaluation='synthetic controlled trial',scope='global',
        conflict_review='synthetic comparison',user_confirmation=confirmation)

class LearningTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.st = Store(Path(self.temp.name))
    def tearDown(self):
        self.temp.cleanup()
    def test_propose_not_active(self):
        r = self.st.snapshot()[0]
        self.st.propose(sample())
        self.assertEqual(self.st.snapshot(), (r,{},0))
    def test_promote_revoke_audit(self):
        i = self.st.propose(sample())
        rev = self.st.promote(i,self.st.snapshot()[0])
        self.assertIn(i,self.st.snapshot()[1])
        self.st.revoke(i,rev,'synthetic approval')
        self.assertEqual(self.st.snapshot()[1],{})
        self.assertEqual(self.st.snapshot()[2],2)
        with self.assertRaisesRegex(ValueError,'already used'):
            self.st.promote(i,self.st.snapshot()[0])
    def test_stale(self):
        a,b = self.st.propose(sample()),self.st.propose(sample('Other rule'))
        r = self.st.snapshot()[0]
        self.st.promote(a,r)
        with self.assertRaisesRegex(ValueError,'stale'):
            self.st.promote(b,r)
    def test_duplicate(self):
        a,b = self.st.propose(sample()),self.st.propose(sample(' check ACTUAL target runtime '))
        self.st.promote(a,self.st.snapshot()[0])
        with self.assertRaisesRegex(ValueError,'duplicate'):
            self.st.promote(b,self.st.snapshot()[0])
    def test_unconfirmed_and_permissions(self):
        for p in [sample(confirmation=''),sample(topic='permissions')]:
            with self.assertRaises(ValueError):
                self.st.promote(self.st.propose(p),self.st.snapshot()[0])
        self.assertEqual(self.st.snapshot()[2],0)
    def test_lock(self):
        i = self.st.propose(sample()); r = self.st.snapshot()[0]
        with self.st.writer():
            with self.assertRaisesRegex(ValueError,'lock'):
                self.st.promote(i,r)
        self.assertEqual(self.st.snapshot()[2],0)
    def test_two_writers_one_revision(self):
        ids = [self.st.propose(sample('Rule '+str(i))) for i in range(2)]
        r = self.st.snapshot()[0]
        def go(i):
            try:
                self.st.promote(i,r); return True
            except ValueError:
                return False
        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sum(pool.map(go,ids)),1)
        self.assertEqual(self.st.snapshot()[2],1)
    def test_invalid_scope(self):
        p=sample(); p['scope']='project'
        with self.assertRaises(ValueError): self.st.propose(p)
    def test_approval_required_revoke(self):
        i=self.st.propose(sample()); r=self.st.promote(i,self.st.snapshot()[0])
        with self.assertRaises(ValueError): self.st.revoke(i,r,'')
        self.assertIn(i,self.st.snapshot()[1])
    def test_concurrent_proposals(self):
        with ThreadPoolExecutor(4) as pool:
            ids=list(pool.map(lambda i:self.st.propose(sample('Rule '+str(i))),range(12)))
        self.assertEqual(len(set(ids)),12)
        self.assertEqual(len(list(self.st.proposals.glob('*.json'))),12)
        self.assertEqual(self.st.snapshot()[2],0)

if __name__ == '__main__': unittest.main()
