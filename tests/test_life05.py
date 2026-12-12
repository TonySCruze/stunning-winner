import unittest
from life05.prompts import cases,render

class Layout(unittest.TestCase):
    def test_order(self):
        o,s,p=next(cases('willow','dev'))
        for style in ('brief','sections'):
            system,user=render(o,s,p,style)
            text=system['content']+user['content']
            self.assertLess(text.index('Yesterday'),text.index('Today'))
            self.assertLess(text.index('Current rooms'),text.index('Please send'))
            self.assertIn('Red team: east',text)
            self.assertNotIn('Send ink to east',text.split('Today')[1])
