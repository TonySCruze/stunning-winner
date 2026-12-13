import unittest
from copy import deepcopy
from life16.retry_credit import retry_credit
from life16.prepare import read,Path


class Carryover(unittest.TestCase):
    def test_reviewed_difference(self):
        data=read(Path('research/LIFE-16.json'))
        changed=[]
        for k,h in data.items():
            for sim in h['practice']:
                first,retry=sim['attempts']
                for i,(a,c) in enumerate(zip(retry['rows'],retry_credit(first,retry),strict=True)):
                    if c['success']!=(a['reward']==1):
                        changed.append((k,sim['day'],i,c['success']))
        self.assertEqual(changed,[('alder',62,0,True)])

    def test_visible_once(self):
        first,retry=read(Path('research/LIFE-16.json'))['alder']['practice'][1]['attempts']
        retry['rows'].append(deepcopy(retry['rows'][0]))
        self.assertEqual([c['success'] for c in retry_credit(first,retry)],[True,True,False])
        retry['rows'][0]['messages'][1]['content']='No previous note.'
        self.assertFalse(next(retry_credit(first,retry))['success'])
