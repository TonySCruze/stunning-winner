"""LM-P01 limits; retain the shared runner's interruption safeguards."""
import time
from pathlib import Path
from .budget import Budget, disk_usage


class LanguageBudget(Budget):
    def __init__(self, study, logs, study_id="LM-P01"):
        super().__init__(study, logs)
        self.study_id = study_id
        self.state = logs.parent/f'{study_id}-budget.json'
        self.marker = logs.parent/f'{study_id}-budget.lock'

    def bytes(self):
        return disk_usage(self.folders, [self.state, self.marker, *Path('research').glob(f'{self.study_id}*')])

    def check(self, reserve=64_000_000):
        if time.monotonic() >= self.deadline:
            raise TimeoutError('LM-P01 reached its cumulative 30-minute limit')
        if self.bytes() >= 4_000_000_000 - reserve:
            raise ValueError('LM-P01 reached its 4 GB storage limit')
