import unittest
from life02.world import schedule,run,replay,closing,apply,metrics


class Consequences(unittest.TestCase):
    def test_matched(self):
        days = schedule("willow","practice")[:1]
        logs = []
        for arm in "ABCD":
            calls = iter(["Send paper to west","Ship paper to east"])
            log = run(days,{},arm,lambda _:dict(text=next(calls),capped=False))
            replay(days,{},arm,log)
            self.assertEqual(closing(log),{"paper":0})
            self.assertEqual(metrics(log)["recovered"],1)
            logs.append(log[0]["attempts"][0]["event"])
        self.assertEqual(logs[0],logs[3])
        self.assertTrue(logs[2].startswith(logs[1]) and logs[1].startswith(logs[0]))
        self.assertEqual(len(set(logs)),3)

    def test_invalid(self):
        o = schedule("alder","practice")[0]
        for text,cap in [("Send paper to east",True),("Hello",False),("Send ink to west",False)]:
            stock = {"paper":2}
            done,event = apply(o,stock,dict(text=text,capped=cap),"A")
            self.assertFalse(done)
            self.assertIn("still open",event)
            self.assertEqual(stock,{"paper":2})
