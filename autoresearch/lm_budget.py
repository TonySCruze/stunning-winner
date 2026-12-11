"""LM-P01 limits; retain the shared runner's interruption safeguards."""
import time
from pathlib import Path
from .budget import Budget, disk_usage


class LanguageBudget(Budget):
    def __init__(self, study, logs):
        super().__init__(study, logs)
        self.state = logs.parent/'LM-P01-budget.json'
        self.marker = logs.parent/'LM-P01-budget.lock'

    def bytes(self):
        return disk_usage(self.folders, [self.state, self.marker, *Path('research').glob('LM-P01*')])

    def check(self, reserve=64_000_000):
        if time.monotonic() >= self.deadline:
            raise TimeoutError('LM-P01 reached its cumulative 30-minute limit')
        if self.bytes() >= 4_000_000_000 - reserve:
            raise ValueError('LM-P01 reached its 4 GB storage limit')
