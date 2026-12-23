"""Cumulative GENESIS-11 resource limits, including the timing pilot."""
from contextlib import contextmanager
from pathlib import Path
import time
from .budget import Budget, disk_usage

LIMIT=5400
DISK=1_000_000_000
PILOT_RESERVATION=180


class GenesisBudget(Budget):
    def __init__(self,study,logs):
        super().__init__(study,logs)
        self.state=logs.parent/"GENESIS-11-budget.json"
        self.marker=logs.parent/"GENESIS-11-budget.lock"

    @contextmanager
    def active(self):
        from .runner import read,save
        start=time.monotonic()
        with self.marker.open("x",encoding="utf8") as f:
            f.write(str(self.logs))
        try:
            prev=read(self.state) if self.state.exists() else dict(seconds=PILOT_RESERVATION,runs=[])
            runs=[*prev["runs"],self.logs.name]
            self.folders=[self.study,Path("runs/GENESIS-11-pilot"),
                          *(self.logs.parent/name for name in runs)]
            self.deadline=start+LIMIT-prev["seconds"]
            save(self.state,dict(seconds=LIMIT,runs=runs,bytes=self.bytes()))
            try:
                self.check()
                yield
                self.check(reserve=0)
            finally:
                self.record=dict(seconds=prev["seconds"]+time.monotonic()-start
                                 if self.tree_exit_confirmed else LIMIT,
                                 bytes=self.bytes(),runs=runs)
                save(self.state,self.record)
                self.ledger_saved=True
        finally:
            if self.tree_exit_confirmed and self.ledger_saved:
                self.marker.unlink()

    def bytes(self):
        return disk_usage(self.folders,[self.state,self.marker,*Path("research").glob("GENESIS-11*")])

    def check(self,reserve=32_000_000):
        if time.monotonic()>=self.deadline:
            raise TimeoutError("GENESIS-11 reached its cumulative 90-minute limit")
        if self.bytes()>=DISK-reserve:
            raise ValueError("GENESIS-11 reached its 1 GB incremental storage limit")
