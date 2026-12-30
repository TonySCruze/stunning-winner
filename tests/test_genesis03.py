import unittest
from pathlib import Path

from autoresearch.runner import read
from genesis03.prepare import FOUNDER, ROOT, founder_digest, meta, probes, training
from genesis03.score import measure


class Diagnosis(unittest.TestCase):
    def test_balance(self):
        a,b=list(training(False)),list(training(True))
        self.assertEqual([x['answer'] for x in a],[x['answer'] for x in b])
        self.assertEqual(sum(x['user']!=y['user'] for x,y in zip(a,b)),120)
        self.assertFalse({x['user'] for x in a+b} & {x['user'] for x in probes()})

    def test_founder_digest_normalizes_checkout_newlines(self):
        lock = read(Path('research/GENESIS-02-choices.json'))
        content = FOUNDER.read_bytes().replace(b'\r\n', b'\n')
        for checkout in (content, content.replace(b'\n', b'\r\n')):
            self.assertEqual(founder_digest(checkout), lock['parent'])

    def test_archived_lineage_integrity(self):
        lock = read(Path('research/GENESIS-02-choices.json'))
        if not (ROOT / lock['file']).is_file():
            self.skipTest('Archived GENESIS-02 checkpoint is not present in this checkout')
        meta()

    def test_matched(self):
        rows=[dict(case=c,output=c['answer'],limit=False) for c in probes()]
        for m in measure(rows).values():
            self.assertEqual((m['semantic'],m['pairs'],m['constant']),(40,20,0))
        self.assertEqual(*[[r['case']['answer'] for r in rows if r['case']['novel']==v] for v in [True,False]])
