from contextlib import contextmanager
from pathlib import Path
import time
from .budget import Budget, disk_usage


class Genesis18R1Budget(Budget):
    def __init__(self,study,logs):
        super().__init__(study,logs)
        self.state=logs.parent/"GENESIS-18R1-budget.json"
        self.marker=logs.parent/"GENESIS-18R1-budget.lock"

    @contextmanager
    def active(self):
        from .runner import read,save
        start=time.monotonic()
        with self.marker.open("x",encoding="utf8") as f:
            f.write(str(self.logs))
        try:
            prev=read(self.state) if self.state.exists() else dict(
                seconds=read(self.logs.parent/"GENESIS-18-budget.json")["seconds"],runs=[])
            runs=[*prev["runs"],self.logs.name]
            old=read(self.logs.parent/"GENESIS-18-budget.json")
            self.folders=[self.study,Path("runs/GENESIS-18"),
                          *(self.logs.parent/n for n in old["runs"]),*(self.logs.parent/n for n in runs)]
            self.deadline=start+5400-prev["seconds"]
            save(self.state,dict(seconds=5400,runs=runs,bytes=self.bytes()))
            try:
                self.check()
                yield
                self.check(reserve=0)
            finally:
                self.record=dict(seconds=prev["seconds"]+time.monotonic()-start
                    if self.tree_exit_confirmed else 5400,bytes=self.bytes(),runs=runs)
                save(self.state,self.record)
                self.ledger_saved=True
        finally:
            if self.tree_exit_confirmed and self.ledger_saved:
                self.marker.unlink()

    def bytes(self):
        return disk_usage(self.folders,[self.state,self.marker,*Path("research").glob("GENESIS-18*")])

    def check(self,reserve=32_000_000):
        if time.monotonic()>=self.deadline:
            raise TimeoutError("GENESIS-18R1 reached the cumulative 90-minute limit")
        if self.bytes()>=1_000_000_000-reserve:
            raise ValueError("GENESIS-18R1 reached the 1 GB storage limit")
