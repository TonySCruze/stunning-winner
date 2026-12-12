import unittest
from organism_gallery.server import Application
from organism_gallery.core import Gallery


class LifeGallery(unittest.TestCase):
    def test_archive_and_isolation(self):
        app = Application(Gallery())
        for arm in "ABCD":
            args = dict(id="willow",arm=arm,split="test")
            self.assertEqual(len(app.call("life",args)["days"]),4)
            with self.assertRaises(ValueError):
                app.call("life",dict(args,step=True))
            with self.assertRaises(ValueError):
                app.call("life",dict(args,id="../willow",split="live"))
        self.assertIsNone(app.backend)
