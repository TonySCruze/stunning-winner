"""Local phase runner. One log directory per invocation, one receipt per live study."""
import hashlib
import json
import codecs
from pathlib import Path
import platform
import re
import subprocess
import sys
import threading
import time
from contextlib import nullcontext
from datetime import datetime, timezone
from importlib.metadata import version

from check_lab import stage
from . import __version__
from .budget import Budget
from .lm_budget import LanguageBudget


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], text=True, stderr=subprocess.STDOUT).strip()


def committed(path):
    if not path.is_file() or git("status", "--porcelain", "--", path.as_posix()):
        raise ValueError(f"Commit and review {path} before continuing")
    return git("rev-parse", "HEAD:" + path.as_posix())


def sources():
    # Include imported helpers, tests and the runner, even in separate packages.
    names = git("ls-files", "--", "*.py", "configs/*", "requirements.txt").splitlines()
    if git("status", "--porcelain", "--untracked-files=all", "--", "*.py", "configs/*", "requirements.txt"):
        raise ValueError("Commit code and configuration before a study phase")
    return {name: digest(Path(name)) for name in names}


def save(path, data):
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf8")
    temp.replace(path)


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def report_progress(event, **details):
    payload = json.dumps({"event": event, **details}, sort_keys=True)
    print(f"[progress] {payload}", flush=True)


def receipt_path(study):
    name = 'autoresearch-development.json' if study.name == 'GENESIS-11' else 'development.json'
    return study.folder / name


def preflight(study, phase):
    if phase in ("develop","evaluate") and study.name.startswith("LIFE-") and not study.archived:
        from campus.hold import allow_training
        allow_training()
    if phase not in ("develop", "evaluate", "verify"):
        raise ValueError("Unknown phase")
    if study.archived != (phase == "verify"):
        raise ValueError("Archived studies support verification only. Live studies use develop/evaluate.")
    stamp = dict(study=study.name, protocol=committed(study.protocol), sources=sources(),
                 python=platform.python_version(), torch=version("torch"))
    receipt = receipt_path(study)
    if phase == "verify":
        return dict(**stamp, choices=committed(study.choices), archive=committed(study.archive))
    from .prompt_review import gate
    stamp["prompt_review"]=gate(study,read,committed)
    if study.archive.exists():
        raise ValueError("Results already exist. Preserve them and use a new study ID.")
    if phase == "develop":
        if study.choices.exists() or receipt.exists():
            raise ValueError("Decisions already exist. Inspect the development record.")
        marker = study.folder / "start.json"
        if study.folder.exists() and (not marker.exists() or read(marker) != stamp):
            raise ValueError("Use a fresh study folder or resume unchanged code and protocol")
    else:
        committed(study.choices)
        if read(receipt) != dict(**stamp, decisions=digest(study.choices)):
            raise ValueError("Development receipt mismatch")
    return stamp


class Run:
    def __init__(self, phase, study=None, replay=False, checks=False):
        self.folder = Path("runs/autoresearch") / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        self.folder.mkdir(parents=True)
        self.phase, self.study = phase, study
        self.replay, self.checks = replay, checks
        self.budget = (Budget(study.folder, self.folder) if study and study.name == 'H4-P06'
                       else LanguageBudget(study.folder, self.folder, study.name) if study and study.name in ('LM-P01', 'LM-P02', 'LM-I01', 'LM-N01', 'LM-N02', 'LM-N03', 'LM-N04', 'LM-N05', 'LM-N06', 'LM-N07', 'LM-N08', 'LM-N09', 'LM-N10', 'LM-N11', 'LM-N12')
                       else None)
        if study and study.name == 'GENESIS-11':
            from .genesis_budget import GenesisBudget
            self.budget = GenesisBudget(study.folder, self.folder)
        if study and study.name == 'GENESIS-12':
            from .genesis12_budget import Genesis12Budget
            self.budget = Genesis12Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-13':
            from .genesis13_budget import Genesis13Budget
            self.budget = Genesis13Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-14':
            from .genesis14_budget import Genesis14Budget
            self.budget = Genesis14Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-15':
            from .genesis15_budget import Genesis15Budget
            self.budget = Genesis15Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-16R1':
            from .genesis16r1_budget import Genesis16R1Budget
            self.budget = Genesis16R1Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-17':
            from .genesis17_budget import Genesis17Budget
            self.budget = Genesis17Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-18':
            from .genesis18_budget import Genesis18Budget
            self.budget = Genesis18Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-18R1':
            from .genesis18r1_budget import Genesis18R1Budget
            self.budget = Genesis18R1Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-19':
            from .genesis19_budget import Genesis19Budget
            self.budget = Genesis19Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-19R1':
            from .genesis19r1_budget import Genesis19R1Budget
            self.budget = Genesis19R1Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-19R2':
            from .genesis19r2_budget import Genesis19R2Budget
            self.budget = Genesis19R2Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-19R3':
            from .genesis19r3_budget import Genesis19R3Budget
            self.budget = Genesis19R3Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-19R4':
            from .genesis19r4_budget import Genesis19R4Budget
            self.budget = Genesis19R4Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-20':
            from .genesis20_budget import Genesis20Budget
            self.budget = Genesis20Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-21':
            from .genesis21_budget import Genesis21Budget
            self.budget = Genesis21Budget(study.folder, self.folder)
        if study and study.name == 'GENESIS-22':
            from .genesis22_budget import Genesis22Budget
            self.budget = Genesis22Budget(study.folder, self.folder)
        if study and study.name in ('GENESIS-23', 'GENESIS-23R1'):
            from .genesis23_budget import Genesis23Budget
            self.budget = Genesis23Budget(study.folder, self.folder, study.name)
        if study and study.name == 'GENESIS-24':
            from .genesis24_budget import Genesis24Budget
            self.budget = Genesis24Budget(study.folder, self.folder)
        self.record = dict(version=__version__, phase=phase, study=study.name if study else None,
                           started=datetime.now(timezone.utc).isoformat(), stages=[], status="running")
        self._manifest_lock = threading.RLock()
        self.flush()

    def flush(self):
        with self._manifest_lock:
            save(self.folder / "manifest.json", self.record)

    def _follow_stage_log(self, name, info, started, done):
        path = self.folder / (name + ".log")
        offset = 0
        decoder = codecs.getincrementaldecoder("utf8")("replace")
        pending = ""
        last_heartbeat = started
        last_flush = started

        def emit(line):
            nonlocal last_flush
            if not line.strip():
                return
            print(line, flush=True)
            info["last_output"] = line[-500:]
            info["last_output_at"] = datetime.now(timezone.utc).isoformat()
            now = time.monotonic()
            if now - last_flush >= 1.0:
                self.flush()
                last_flush = now

        while True:
            if path.exists():
                with path.open("rb") as output:
                    output.seek(offset)
                    chunk = output.read()
                    offset = output.tell()
                if chunk:
                    pending += decoder.decode(chunk).replace("\r", "\n")
                    lines = pending.split("\n")
                    pending = lines.pop()
                    for line in lines:
                        emit(line)
            if done.wait(0.25):
                break
            now = time.monotonic()
            if now - last_heartbeat >= 30:
                elapsed = int(now - started)
                last_output = info.get("last_output", "no output yet")
                print(
                    f"[AutoResearch] {name} still running ({elapsed}s elapsed; "
                    f"last output: {last_output})",
                    flush=True,
                )
                info["heartbeat_at"] = datetime.now(timezone.utc).isoformat()
                self.flush()
                last_heartbeat = now

        if path.exists():
            with path.open("rb") as output:
                output.seek(offset)
                pending += decoder.decode(output.read(), final=True).replace("\r", "\n")
        if pending:
            emit(pending.rstrip("\n"))
        self.flush()

    def step(self, name, *args):
        info = dict(
            name=name,
            command=[sys.executable, "-m", *map(str, args)],
            status="running",
            started_at=datetime.now(timezone.utc).isoformat(),
        )
        self.record["stages"].append(info)
        self.flush()
        start = time.monotonic()
        print(f"[AutoResearch] {name} started", flush=True)
        done = threading.Event()
        monitor = threading.Thread(
            target=self._follow_stage_log,
            args=(name, info, start, done),
            daemon=True,
        )
        monitor.start()
        try:
            if self.budget:
                out = self.budget.stage(name, *map(str, args))
            else:
                out = stage(self.folder, name, *map(str, args))
            info["status"] = "ok"
            return out
        except KeyboardInterrupt:
            info["status"] = "cancelled"
            raise
        except BaseException:
            info["status"] = "failed"
            raise
        finally:
            done.set()
            monitor.join()
            info["seconds"] = time.monotonic()-start
            info["finished_at"] = datetime.now(timezone.utc).isoformat()
            self.flush()
            print(
                f"[AutoResearch] {name} {info['status']} "
                f"({info['seconds']:.1f}s)",
                flush=True,
            )

    def execute(self):
        try:
            with self.budget.active() if self.budget else nullcontext():
                self.pipeline()
            self.record["status"] = ("verified" if self.replay else "audited") if self.phase in ("verify", "evaluate") else "complete"
        except KeyboardInterrupt:
            self.record.update(status="cancelled", error="Interrupted by owner")
            raise
        except BaseException as exc:
            self.record.update(status="failed", error=str(exc)[-1500:])
            raise
        finally:
            if self.budget and hasattr(self.budget, 'record'):
                self.record['budget'] = self.budget.record
            self.record["finished"] = datetime.now(timezone.utc).isoformat()
            self.flush()

    def pipeline(self):
        s, phase = self.study, self.phase
        if s:
            self.record.update(commit=git("rev-parse", "HEAD"), inputs=preflight(s, phase))
        if phase in ('check', 'develop') or self.checks:
            output = self.step("tests", "unittest", "discover", "-s", "tests", "-v")
            match = re.search(r"Ran ([1-9][0-9]*) tests? in ", output)
            if not match:
                raise ValueError("No unit tests detected")
            self.record["tests"] = int(match[1])
            print(f"Unit suite OK ({match[1]} tests)")
        if phase == "check":
            return
        root, pkg = s.folder, s.package
        stamp = self.record["inputs"]
        if phase == "develop":
            root.mkdir(parents=True, exist_ok=True)
            save(root/"start.json", stamp)
            self.step("parents", pkg+".prepare", root)
            self.step("development", pkg+".study", root, "dev")
            candidate = self.folder/"choices.json"
            self.step("choose", pkg+".choose", root, candidate)
            read(candidate)
            if preflight(s, phase) != stamp:
                raise ValueError("Inputs changed during development")
            if self.budget:
                self.budget.check()
            with s.choices.open("xb") as f:
                f.write(candidate.read_bytes())
            save(receipt_path(s), dict(**stamp, decisions=digest(s.choices)))
            print(f"STOP for scientific review. Commit {s.choices} before evaluation.")
            return
        if phase == "evaluate":
            # Refit on development data only before the first held-out update.
            refit = self.folder/"refit.json"
            self.step("refit", pkg+".choose", root, refit)
            if read(refit) != read(s.choices) or preflight(s, phase) != stamp:
                raise ValueError("Pre-evaluation decision check failed")
            self.step("evaluation", pkg+".study", root, "test")
        result = self.folder/"results.json"
        self.step("score", pkg+".score", root, result)
        data = read(result)
        if phase == "verify" and data != read(s.archive):
            raise ValueError("Recomputed archive differs from published evidence")
        self.step("audit", pkg+".audit", root, result)
        if self.replay:
            self.step("replay", pkg+".study", root, "verify")
        if preflight(s, phase) != stamp:
            raise ValueError("Inputs changed during verification")
        summary, report = s.summary(data, read(s.choices))
        save(self.folder/"summary.json", summary)
        (self.folder/"report.md").write_text(report, encoding="utf8")
        self.record.update(scientific_pass=summary["passed"], results_sha256=digest(result))
        print(summary["brief"])
        print("Scored and audited. See report.md and summary.json for review.")
