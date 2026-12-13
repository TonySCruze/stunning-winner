import unittest
from pa03.prepare import *
from autoresearch.campus_review import require_ready


class Template:
    def encode(self,s,**kwargs):
        return s.split()

    def apply_chat_template(self,msg,tokenize=True,**kwargs):
        s=' '.join(m['content'] for m in msg)+'<|im_start|>assistant\n'
        return self.encode(s) if tokenize else s


class Audit(unittest.TestCase):
    def test_bound(self):
        validate()
        for case,msgs in cases('alder',True):
            task=request(case['order'])
            raw=intended(case['order'],0)
            require_ready(Template(),msgs['brief'],task,raw)
            with self.assertRaisesRegex(ValueError,'buried'):
                require_ready(Template(),msgs['original'],task,raw)
            if case['retries']:
                with self.assertRaisesRegex(ValueError,'duplicated'):
                    require_ready(Template(),msgs['last'],task,raw)

    def test_provenance_and_overflow(self):
        case,msgs=next(cases('willow',True))
        task=request(case['order'])
        with self.assertRaisesRegex(ValueError,'provenance'):
            require_ready(Template(),msgs['brief'],task,'x',True)
        with self.assertRaisesRegex(ValueError,'capacity'):
            require_ready(Template(),msgs['brief'],task,'x '*1025)
