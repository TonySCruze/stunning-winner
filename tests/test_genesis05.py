import unittest
from genesis05.world import cases,parse,initial,execute


def call(name,arg,value):
    return f'Before acting. <tool_call>\n<function={name}><parameter={arg}>\n{value}\n</parameter></function></tool_call>'


class SorterTests(unittest.TestCase):
    def test_swaps(self):
        a,b = list(cases('dev'))[:2]
        self.assertEqual(initial(a,'trained'),initial(b,'trained'))
        ask = call('lookup','parcel','wax')
        self.assertNotEqual(execute(a,ask,True),execute(b,ask,True))
        for c in (a,b):
            self.assertEqual(execute(c,call('place','bin',c['target']),True)[0],'placed')

    def test_rejection(self):
        c = next(cases('dev'))
        attempt = call('place','bin','rose')
        self.assertEqual(execute(c,attempt,True)[0],'wrong')
        self.assertEqual(execute(c,attempt,False)[0],'invalid')
        self.assertIsNone(parse(attempt+attempt))
        self.assertIsNone(parse(call('place','parcel','lime')))
        self.assertIsNone(parse(call('delete','bin','lime')))
        self.assertEqual(execute(c,call('lookup','parcel','rice'),True)[0],'bad_name')
