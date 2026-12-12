import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import zipfile

from test_lineage import experience
from test_practice_gallery import Backend
from lineage.engine import Lineage
from lineage.practice import Practice
from lineage.store import Store, digest
from organism_gallery import species
from organism_gallery.core import Gallery
from organism_gallery.server import Application


class SpeciesTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(TemporaryDirectory()))
        self.gallery = Gallery(self.root / "gallery")
        self.backend = Backend()
        self.package = self.root / "v1.zip"
        self.weights = b'{"ask control":"yes"}'
        sha = hashlib.sha256(self.weights).hexdigest()
        self.pin = dict(species="test", release="v1", checkpoint=sha, founder="parent",
                        lineage="parent-line", archive_sha256="fixture")
        self.manifest = dict(self.pin, format=species.FORMAT, files={"founding.pt": sha},
            backend=self.backend.signature, learning={}, environment={}, source_commit="fixture",
            public_development=dict(controls=[dict(question="ask control", expected=["yes"])]))
        self.pin["manifest_sha256"] = hashlib.sha256(json.dumps(self.manifest).encode()).hexdigest()
        self.registry = self.root / "registry.json"
        self.registry.write_text(json.dumps([self.pin]))
        self.enterContext(patch.object(species, "REGISTRY", self.registry))
        self.enterContext(patch.object(species, "PACKAGES", self.root))
        self.pack()

    def pack(self):
        with zipfile.ZipFile(self.package, "w") as out:
            out.writestr("species.json", json.dumps(self.manifest))
            out.writestr("founding.pt", self.weights)

    def test_birth_independence_and_restore(self):
        g = self.gallery
        before = digest(self.package)
        app = Application(g, lambda: self.backend)
        app.backend = self.backend
        a, b = [app.call("create", dict(id=k, name=k, release="v1")) for k in ("a", "b")]
        self.assertEqual(a["active"], b["active"])
        for field in ("identity", "lineage_identity"):
            self.assertNotEqual(a[field], b[field])
        self.assertFalse(g.checkpoint("a")[0].samefile(g.checkpoint("b")[0]))
        pristine = Store(g.path("b")).read()
        self.assertIn("control-0", pristine["capability_references"])
        self.assertFalse(pristine["accepted_experiences"])
        line = Lineage(g.path("a"), self.backend)
        line.remember(experience("new"))
        g.chat("a", self.backend, "Hello")
        Practice(g.path("a")).run(line, "practice", steps=2)
        self.assertNotEqual(g.detail("a")["active"], b["active"])
        self.assertTrue(line.store.read()["candidates"])
        self.assertEqual(Store(g.path("b")).read(), pristine)
        self.assertFalse(g.history("b")["sessions"])
        self.assertEqual(digest(self.package), before)
        with self.assertRaises(FileExistsError):
            g.create(self.package, "b", "overwrite", self.backend)
        backup = self.root / "backup.zip"
        g.export("a", backup, False)
        copy = g.restore(backup, "copy", "Renamed")
        for field in ("identity", "lineage_identity", "born", "release"):
            self.assertEqual(copy[field], a[field])
        self.assertEqual(g.history("a"), g.history("copy"))
        self.assertEqual(line.store.read(), Store(g.path("copy")).read())
        with self.assertRaisesRegex(ValueError, "restore"):
            g.create(backup, "bad", "bad", self.backend)
        with self.assertRaisesRegex(ValueError, "create"):
            g.restore(self.package, "bad")
        self.assertFalse(g.path("bad").exists())

    def test_reject_changes_and_duplicates(self):
        self.weights = b"changed"
        self.pack()
        with self.assertRaisesRegex(ValueError, "checksum"):
            self.gallery.create(self.package, "bad", "bad", self.backend)
        self.assertFalse(self.gallery.path("bad").exists())
        self.manifest["learning"]["steps"] = 5
        self.pack()
        with self.assertRaisesRegex(ValueError, "changed release"):
            species.verify(self.package)
        with zipfile.ZipFile(self.package, "a") as z:
            z.writestr("../escape", "bad")
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            species.verify(self.package)
        self.registry.write_text(json.dumps([self.pin, self.pin]))
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            species.registry()


class PublishedRelease(unittest.TestCase):
    @unittest.skipUnless((species.PACKAGES / "evo-001-v1.zip").exists(), "local artifact absent")
    def test_published_roster(self):
        # The actual payload is hashed separately by verify-species.
        with zipfile.ZipFile(species.PACKAGES / "evo-001-v1.zip") as z:
            m = json.loads(z.read("species.json"))
            self.assertEqual(set(z.namelist()), set(m["files"]) | {"species.json"})
            self.assertEqual(m["files"]["founding.pt"], species.registry()["evo-001-v1"]["checkpoint"])
            for path in m["files"]:
                self.assertTrue(path == "founding.pt" or path.startswith((
                    "runtime/models/SmolLM2-135M-Instruct/", "runtime/local_deps/",
                    "runtime/runs/smollm2-instruct-reference/", "runtime/lineage/",
                    "runtime/naturalstudy/", "runtime/sequence5/")), path)
            self.assertEqual(len(m["public_development"]["controls"]), 12)
            for row in m["public_development"]["controls"]:
                self.assertEqual(set(row), {"question", "expected"})
            self.assertFalse(set(m) & {"experiences", "sessions", "candidates", "reviews", "practice"})
