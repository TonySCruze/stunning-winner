"""Atomic lineage records with a process-scoped writer lock."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile


def digest(path):
    checksum = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(block)
    return checksum.hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, allow_nan=False)


class Store:
    def __init__(self, root):
        self.root = Path(root)
        self.manifest = self.root / "lineage.json"

    @contextmanager
    def writer(self):
        self.root.mkdir(parents=True, exist_ok=True)
        with (self.root / "writer.lock").open("a+b") as lock:
            lock.seek(0)
            if not lock.read(1):
                lock.write(b"0")
                lock.flush()
            lock.seek(0)
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            try:
                yield
            finally:
                lock.seek(0)
                if os.name == "nt":
                    msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_UN)

    def read(self):
        return json.loads(self.manifest.read_text(encoding="utf8"))

    def write(self, state):
        encoded = canonical(state).encode("utf8")
        descriptor, name = tempfile.mkstemp(dir=self.root, suffix=".tmp")
        try:
            with os.fdopen(descriptor, "wb") as stream:
                stream.write(encoded)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(name, self.manifest)
        finally:
            Path(name).unlink(missing_ok=True)

    def keep_checkpoint(self, source):
        checkpoint_hash = digest(source)
        folder = self.root / "checkpoints"
        folder.mkdir(exist_ok=True)
        target = folder / checkpoint_hash
        if target.exists():
            if digest(target) != checkpoint_hash:
                raise ValueError("Stored checkpoint is corrupt")
        else:
            descriptor, name = tempfile.mkstemp(dir=folder, suffix=".tmp")
            try:
                with os.fdopen(descriptor, "wb") as output, Path(source).open("rb") as incoming:
                    shutil.copyfileobj(incoming, output)
                    output.flush()
                    os.fsync(output.fileno())
                if digest(name) != checkpoint_hash:
                    raise ValueError("Checkpoint changed while copying")
                os.replace(name, target)
            finally:
                Path(name).unlink(missing_ok=True)
        return checkpoint_hash

    def checkpoint(self, checkpoint_hash):
        if len(checkpoint_hash) != 64 or any(c not in "0123456789abcdef" for c in checkpoint_hash):
            raise ValueError("Invalid checkpoint fingerprint")
        path = self.root / "checkpoints" / checkpoint_hash
        if digest(path) != checkpoint_hash:
            raise ValueError("Checkpoint fingerprint mismatch")
        return path
