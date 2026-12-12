"""Content-pinned releases. Trust the local registry, never an incoming manifest."""
import ast
import hashlib
import io
import json
import os
from pathlib import Path
import shutil
import tempfile
import ntpath
import zipfile

from lineage.store import canonical, digest

REGISTRY = Path(__file__).with_name("releases.json")
PACKAGES = Path("organisms/releases")
FORMAT = "evomind-species-v1"


def registry():
    result = {}
    for row in json.loads(REGISTRY.read_text()):
        key = row["release"]
        if key in result:
            raise ValueError("Duplicate release ID: " + key)
        result[key] = row
    return result


def available():
    return [row for key, row in registry().items() if (PACKAGES / (key + ".zip")).is_file()]


def check_names(names):
    if len(set(n.casefold() for n in names)) != len(names):
        raise ValueError("Duplicate archive member")
    for name in names:
        if any(not p or p.endswith((".", " ")) or any(c in p for c in '\\:\x00')
               or ntpath.isreserved(p) for p in name.split("/")):
            raise ValueError("Unsafe archive member: " + name)


def verify(path, checkpoint=None):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        check_names(names)
        if "species.json" not in names:
            raise ValueError("Expected a species package. Use restore for an individual backup.")
        if z.getinfo("species.json").file_size > 2_000_000:
            raise ValueError("Oversized release manifest")
        raw = z.read("species.json")
        m = json.loads(raw)
        pin = registry().get(m["release"])
        if not pin or hashlib.sha256(raw).hexdigest() != pin["manifest_sha256"]:
            raise ValueError("Unknown release or changed release contents")
        if (m["format"] != FORMAT or m["species"] != pin["species"]
                or m["files"]["founding.pt"] != pin["checkpoint"]
                or set(names) != set(m["files"]) | {"species.json"}):
            raise ValueError("Invalid species roster or ancestry")
        for name, expected in m["files"].items():
            with z.open(name) as stream:
                if checkpoint and name == "founding.pt":
                    with checkpoint.open("xb") as out:
                        shutil.copyfileobj(stream, out)
                    actual = digest(checkpoint)
                else:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if actual != expected:
                raise ValueError("Species checksum mismatch: " + name)
        return m


def helper(source, module, name):
    # Include only the tensor hash functions, never import a study or its cases.
    code = source.read(module).decode()
    node = next(n for n in ast.parse(code).body if isinstance(n, ast.FunctionDef) and n.name == name)
    return ast.get_source_segment(code, node) + "\n"


def build(z, out, pin, receipt):
    sha = pin["checkpoint"]
    state = json.loads(z.read("organism/lineage.json"))
    founder = json.loads(z.read("organism/organism.json"))
    if (founder["identity"] != pin["founder"] or state["id"] != pin["lineage"]
            or sha not in state["generations"]):
        raise ValueError("Founding ancestry differs")
    lessons = ["Orchid", "OrchidB", "Copper", "CopperB", "Falcon", "FalconB"]
    probes = state["controls"] + [state["experiences"][k]["probe"] for k in lessons]
    files = {}

    def add(name, data):
        if isinstance(data, str):
            data = data.encode()
        files[name] = hashlib.sha256(data).hexdigest()
        out.writestr(name, data)

    add("founding.pt", z.read("organism/checkpoints/" + sha))
    for name in z.namelist():
        if name.startswith(("runtime/local_deps/", "runtime/runs/smollm2-instruct-reference/",
                            "runtime/models/SmolLM2-135M-Instruct/")) and "/.cache/" not in name:
            add(name, z.read(name))
    with zipfile.ZipFile(io.BytesIO(z.read("source.zip"))) as src:
        for name in src.namelist():
            if (name.startswith("lineage/") and name.endswith(".py")) or name == "naturalstudy/prepare.py":
                add("runtime/" + name, src.read(name))
        for module in ("naturalstudy", "sequence5"):
            add("runtime/" + module + "/__init__.py", "")
        config = src.read("naturalstudy/config.py").decode().splitlines()
        add("runtime/naturalstudy/config.py", "\n".join(line for line in config
            if line.startswith(("from pathlib", "MODEL =", "WEIGHT_HASH ="))) + "\n")
        add("runtime/naturalstudy/study.py", "import hashlib\n" + helper(src, "naturalstudy/study.py", "state_hash"))
        add("runtime/sequence5/study.py", """import hashlib, sys
from pathlib import Path
sys.path.insert(0, str(Path('local_deps').resolve()))
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
""" + helper(src, "sequence5/study.py", "rest_hash"))
    reference = json.loads(z.read("runtime/runs/smollm2-instruct-reference/verification.json"))
    manifest = dict(format=FORMAT, files=files, backend=state["backend"],
        **{k: pin[k] for k in ("species", "release", "founder", "lineage", "checkpoint")},
        source_commit=receipt["source_commit"], archive_sha256=receipt["sha256"],
        environment=receipt["environment"], model=reference["model"], revision=reference["revision"],
        parameters=134515008, trainable=3540096, scope="native final transformer block",
        learning=dict(optimizer="AdamW", steps=16, learning_rate=.00012, replay_limit=6,
                      practice_step_limit=128, failure_limit=3, minimum_new_gains=1,
                      refresh_minimum_new_gains=0, maximum_old_losses=0, maximum_control_losses=0),
        public_development=dict(source="Calendar Learner / N10 controls and festival probes",
            purpose="Retention only, no teaching examples", lessons=lessons,
            controls=[dict(question=p["question"], expected=p["expected"]) for p in probes]))
    out.writestr("species.json", canonical(manifest))


def publish(temp, destination):
    """Publish a complete file without replacing a competing writer's file."""
    if os.name == "nt":
        temp.rename(destination)
    else:
        os.link(temp, destination)


def export_release(release, destination):
    if destination.exists():
        raise FileExistsError(destination)
    pin = registry()[release]
    receipt = json.loads(Path("research/organism-preservation.json").read_text())
    source = Path(receipt["bundle"].replace("\\", "/"))
    if digest(source) != receipt["sha256"] or receipt["sha256"] != pin["archive_sha256"]:
        raise ValueError("Preservation archive differs")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        temp = Path(folder) / "release.zip"
        with zipfile.ZipFile(source) as z, zipfile.ZipFile(temp, "x", zipfile.ZIP_DEFLATED, compresslevel=1) as out:
            build(z, out, pin, receipt)
        verify(temp)
        publish(temp, destination)
    return dict(path=str(destination), sha256=digest(destination), **pin)
