"""Validate the pinned model, its reconstruction receipt and dependencies."""
import hashlib
import json
from pathlib import Path
import sys

from .config import MODEL, WEIGHT_HASH


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''):
            h.update(chunk)
    return h.hexdigest()


def fingerprints():
    reference = Path('runs/smollm2-instruct-reference/verification.json')
    frozen = Path('runs/smollm2-instruct-reference/frozen-logits.safetensors')
    receipt = json.loads(reference.read_text())
    if digest(MODEL/'model.safetensors') != WEIGHT_HASH:
        raise ValueError('Reference weights changed')
    if receipt['weights_sha256'] != WEIGHT_HASH or digest(frozen) != receipt['frozen_logits_sha256']:
        raise ValueError('Reference verification changed')
    files = sorted(p for p in MODEL.iterdir() if p.is_file())
    packages = ('transformers', 'tokenizers', 'safetensors', 'huggingface_hub')
    dependencies = {}
    for package in packages:
        folder = Path('local_deps') / package
        if not folder.is_dir():
            raise ValueError(f'Missing dependency {package}')
        h = hashlib.sha256()
        for path in sorted(p for p in folder.rglob('*') if p.is_file() and p.suffix in ('.py', '.pyd', '.dll')):
            h.update(path.relative_to(folder).as_posix().encode()); h.update(bytes.fromhex(digest(path)))
        dependencies[package] = h.hexdigest()
    return {p.name: digest(p) for p in files} | {'frozen_logits': digest(frozen), 'dependencies': dependencies}


if __name__ == '__main__':
    from combined.study import write
    root = Path(sys.argv[1])
    value = fingerprints()
    write(root/'reference.json', value)
    print('Reference files verified')
