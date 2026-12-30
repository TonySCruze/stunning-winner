from pathlib import Path
import hashlib
import sys
from autoresearch.runner import read, save, digest
from genesis19.world import training, jobs
from .model import MODEL_DIR, BASE, MLP, SHA, SEED

SMALL = Path("research/GENESIS-04-candidate.json")
PROMPTS = Path("research/GENESIS-20-prompts.json")


def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify_models():
    manifest = read(SMALL)["sha256"]
    for name, expected in manifest.items():
        assert file_sha(MODEL_DIR / name) == expected, name
    assert file_sha(BASE) == SHA
    assert file_sha(MLP) == read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]


def meta():
    manifest = read(SMALL)["sha256"]
    for name in manifest:
        assert (MODEL_DIR / name).is_file(), name
    assert file_sha(BASE) == SHA
    assert file_sha(MLP) == read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    orig = read(Path("research/GENESIS-19-prompts.json"))["families"]
    curr = read(PROMPTS)["families"]
    assert orig == curr
    return dict(
        small_manifest=digest(SMALL),
        parent=SHA,
        mlp=file_sha(MLP),
        seed=SEED,
        training_rows=len(training()),
        test_jobs=len(jobs("test")),
        review=digest(PROMPTS),
        precision="native float32 CPU (loaded from BF16)",
        device="CPU only (3 threads, no CUDA)",
    )


if __name__ == "__main__":
    verify_models()
    save(Path(sys.argv[1]) / "meta.json", meta())
