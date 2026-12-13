from unittest.mock import patch
import unittest
from pa04.prepare import *
from campus.learning import prepare_rows,training_loss
from campus.runtime import recall
from autoresearch.runner import preflight
from autoresearch.profiles import Study


class Tokenizer:
    def encode(self,s,**kw):
        return s.split()

    def apply_chat_template(self,msg,tokenize=True,**kwargs):
        s=' '.join(m['content'] for m in msg)+'<|im_start|>assistant\n'
        return self.encode(s) if tokenize else s


class Checks(unittest.TestCase):
    def setUp(self):
        self.t=Tokenizer()
        self.cards,self.o=next(curriculum())

    def test_training_enabled(self):
        from campus.hold import allow_training
        allow_training()

    @patch('campus.hold.HOLD',True)
    def test_hold(self):
        with self.assertRaises(RuntimeError):
            next(training_loss(None,[]))
        with self.assertRaises(RuntimeError):
            preflight(Study('LIFE-20','unused',Path('.'),None),'develop')

    def test_balance(self):
        plants=set()
        deliveries=set()
        for job in examples(self.t):
            o=job.o
            if o['tag']:
                plants.add((o['key'],o['tag'],o['target']))
            else:
                deliveries.add((o['kind'],o['key'],o['item'],o['target']))
            self.assertTrue(job.rows[-1]['evidence'])
        self.assertEqual((len(plants),len(deliveries)),(32,32))

    def test_boundaries(self):
        s=sandbox()
        j=Job('alder',self.o,self.cards,s,source='simulation')
        for _ in range(5):
            j.step(self.t,lambda _:dict(text=wrong(self.o)))
        self.assertAlmostEqual(sum(a['weight'] for a in prepare_rows(self.t,j)),-0.25)
        self.assertEqual(s,sandbox())
        self.assertEqual(j.messages()[1]['content'].count(wrong(self.o)),1)
        with self.assertRaises(ValueError):
            list(prepare_rows(self.t,Job('alder',self.o,self.cards,s)))
        with self.assertRaises(ValueError):
            j.step(self.t,lambda _:dict(text='invalid'))
        self.assertEqual(len(j.rows),5)

    def test_retry(self):
        j=Job('willow',self.o,self.cards,sandbox(),source='simulation')
        j.step(self.t,lambda _:dict(text=intended(self.o,0)))
        retry=Job('willow',self.o,self.cards,sandbox(),source='simulation',previous=j)
        for i in range(3):
            retry.step(self.t,lambda _:dict(text=intended(self.o,i)))
        self.assertEqual([r['weight'] for r in prepare_rows(self.t,retry)],[0,.25,.25])
        retry.rows[0]['messages'][0]['content']='bad'
        with self.assertRaises(ValueError):
            list(prepare_rows(self.t,retry))

    def test_recall(self):
        m=[dict(day=44,done=True,events=['x'*500,'I shipped paper to the east room.'])]
        self.assertIn('east',recall(m,self.o))
        self.assertNotIn('east',recall(m,dict(self.o,day=46)))
        self.assertNotIn('east',recall(m,dict(self.o,day=48)))

    def test_reject_tampered_credit_and_provenance(self):
        j=Job('willow',self.o,self.cards,sandbox(),source='foundation')
        j.step(self.t,lambda _:dict(text=wrong(self.o)))
        j.rows[0]['credit']='progress'
        with self.assertRaisesRegex(ValueError,'replay'):
            list(prepare_rows(self.t,j))
        j.source='waking'
        with self.assertRaisesRegex(ValueError,'provenance'):
            list(prepare_rows(self.t,j))

    def test_replay_never_consumes_waking_stock(self):
        cards,o=list(curriculum())[-1]
        j=Job('alder',o,cards,sandbox(),source='waking')
        j.step(self.t,lambda _:dict(text=wrong(o)))
        stock=j.state['stock'].copy()
        self.assertEqual(list(prepare_rows(self.t,j))[0]['weight'],-1)
        self.assertEqual(stock,j.state['stock'])
