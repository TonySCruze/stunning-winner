"""Enforce the GENESIS-23 revision-family runtime, storage and CPU limits."""
from contextlib import contextmanager
from pathlib import Path
import os
import subprocess
import sys
import time

from .budget import Budget, disk_usage, stop_tree


class Genesis23Budget(Budget):
    def __init__(self, study, logs, study_name="GENESIS-23"):
        super().__init__(study, logs)
        self.study_name = study_name
        self.state = logs.parent / "GENESIS-23-budget.json"
        self.marker = logs.parent / "GENESIS-23-budget.lock"

    @contextmanager
    def active(self):
        from .runner import read, save

        start = time.monotonic()
        with self.marker.open("x", encoding="utf8") as lock:
            lock.write(str(self.logs))
        try:
            previous = read(self.state) if self.state.exists() else dict(seconds=0, runs=[])
            runs = [*previous["runs"], self.logs.name]
            self.folders = list(
                dict.fromkeys([
                    Path("runs/GENESIS-23"),
                    self.study,
                    *(self.logs.parent / name for name in runs),
                ])
            )
            self.deadline = start + 3600 - previous["seconds"]
            save(self.state, dict(seconds=3600, runs=runs, bytes=self.bytes()))
            try:
                self.check()
                yield
                self.check(reserve=0)
            finally:
                self.record = dict(
                    seconds=previous["seconds"] + time.monotonic() - start
                    if self.tree_exit_confirmed else 3600,
                    bytes=self.bytes(),
                    runs=runs,
                )
                save(self.state, self.record)
                self.ledger_saved = True
        finally:
            if self.tree_exit_confirmed and self.ledger_saved:
                self.marker.unlink()

    def bytes(self):
        evidence = [
            self.state,
            self.marker,
            *Path("research").glob("GENESIS-23*"),
        ]
        return disk_usage(self.folders, evidence)

    def check(self, reserve=32_000_000):
        if time.monotonic() >= self.deadline:
            raise TimeoutError("GENESIS-23 reached the cumulative 60-minute limit")
        if self.bytes() >= 1_000_000_000 - reserve:
            raise ValueError("GENESIS-23 reached its 1 GB storage limit")

    def stage(self, name, *args):
        log = self.logs / f"{name}.log"
        env = dict(
            os.environ,
            OMP_NUM_THREADS="3",
            MKL_NUM_THREADS="3",
            EVOMIND_P06_BUDGET_LOCK=str(self.marker.resolve()),
            EVOMIND_STUDY_ID=self.study_name,
        )
        with log.open("wb") as output:
            self.check()
            child = subprocess.Popen(
                [sys.executable, "-m", *args],
                stdout=output,
                stderr=subprocess.STDOUT,
                env=env,
            )
            self.tree_exit_confirmed = False
            try:
                while child.poll() is None:
                    self.check()
                    try:
                        child.wait(
                            timeout=min(
                                0.5,
                                max(0.001, self.deadline - time.monotonic()),
                            )
                        )
                    except subprocess.TimeoutExpired:
                        continue
                self.tree_exit_confirmed = child.returncode == 0
                self.check()
            except BaseException:
                if not self.tree_exit_confirmed:
                    self.tree_exit_confirmed = stop_tree(child)
                    if not self.tree_exit_confirmed:
                        raise RuntimeError(
                            "GENESIS-23 process tree exit could not be confirmed"
                        )
                raise
        text = log.read_text(errors="replace")
        if child.returncode:
            raise SystemExit(f"FAILED {name} (see {log})\n{text[-1200:]}")
        return text
