"""Enforce the P06 cumulative runtime and study storage ceilings."""
from contextlib import contextmanager
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


TIME_LIMIT = 30*60
DISK_LIMIT = 1_000_000_000
# Leave room for two in-progress I01 checkpoint writes and final receipts.
WRITE_RESERVE = 32_000_000
RUN_MARKER = 'EVOMIND_P06_BUDGET_LOCK'


def require_managed_run():
    marker = os.environ.get(RUN_MARKER)
    if not marker or not Path(marker).is_file():
        raise ValueError('Run H4-P06 phases through AutoResearch so the resource ceilings apply')


def disk_usage(folders, evidence=()):
    count = 0
    for folder in folders:
        for top, _, files in os.walk(folder):
            for file in files:
                try:
                    count += (Path(top)/file).stat().st_size
                except FileNotFoundError:
                    # A checkpoint can be atomically renamed during this walk.
                    continue
    for path in evidence:
        if path.is_file():
            count += path.stat().st_size
    return count


class Budget:
    def __init__(self, study, logs):
        self.study, self.logs = study, logs
        self.state = logs.parent/'H4-P06-budget.json'
        self.marker = logs.parent/'H4-P06-budget.lock'
        self.tree_exit_confirmed = True
        self.ledger_saved = False

    @contextmanager
    def active(self):
        from .runner import read, save

        started = time.monotonic()
        with self.marker.open('x', encoding='utf8') as lock:
            lock.write(str(self.logs))
        try:
            previous = read(self.state) if self.state.exists() else dict(seconds=0, runs=[])
            runs = [*previous['runs'], self.logs.name]
            self.folders = [self.study, *(self.logs.parent/name for name in runs)]
            self.deadline = started + TIME_LIMIT - previous['seconds']
            # Reserve the remaining runtime before any subprocess can start. An
            # interrupted runner leaves this reservation and its log path in place.
            save(self.state, dict(seconds=max(TIME_LIMIT, previous['seconds']), bytes=self.bytes(), runs=runs))
            try:
                self.check()
                yield
                self.check(reserve=0)
            finally:
                seconds = (previous['seconds']+time.monotonic()-started if self.tree_exit_confirmed
                           else TIME_LIMIT)
                self.record = dict(seconds=seconds, bytes=self.bytes(), runs=runs)
                save(self.state, self.record)
                self.ledger_saved = True
        finally:
            if self.tree_exit_confirmed and self.ledger_saved:
                self.marker.unlink()

    def bytes(self):
        evidence = [self.state, self.state.with_suffix('.tmp'), self.marker, *Path('research').glob('H4-P06*')]
        return disk_usage(self.folders, evidence)

    def check(self, reserve=WRITE_RESERVE):
        if time.monotonic() >= self.deadline:
            raise TimeoutError('H4-P06 reached the cumulative 30-minute wall-time cap')
        if self.bytes() >= DISK_LIMIT-reserve:
            raise ValueError('H4-P06 reached its 1 GB storage cap with the reserved write allowance')

    def stage(self, name, *args):
        log = self.logs/f'{name}.log'
        env = dict(os.environ, OMP_NUM_THREADS='2', MKL_NUM_THREADS='2',
                   **{RUN_MARKER: str(self.marker.resolve())})
        with log.open('wb') as out:
            self.check()
            child = subprocess.Popen([sys.executable, '-m', *args], stdout=out, stderr=subprocess.STDOUT,
                                     env=env, start_new_session=os.name != 'nt')
            self.tree_exit_confirmed = False
            try:
                while child.poll() is None:
                    self.check()
                    try:
                        child.wait(timeout=min(.25, max(.001, self.deadline-time.monotonic())))
                    except subprocess.TimeoutExpired:
                        continue
                # A failing stage can leave orphaned workers after its parent
                # exits. Retain the reservation and lock in that case.
                self.tree_exit_confirmed = child.returncode == 0
                self.check()
            except BaseException:
                if not self.tree_exit_confirmed:
                    self.tree_exit_confirmed = stop_tree(child)
                    if not self.tree_exit_confirmed:
                        raise RuntimeError('H4-P06 process tree exit could not be confirmed. Budget remains locked.')
                raise
        output = log.read_text(errors='replace')
        if child.returncode:
            raise SystemExit(f'FAILED {name} (see {log})\n{output[-1200:]}')
        return output


def stop_tree(child):
    try:
        if os.name == 'nt':
            result = subprocess.run(['taskkill', '/T', '/F', '/PID', str(child.pid)], check=False,
                                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            if result.returncode:
                return False
        else:
            os.killpg(child.pid, signal.SIGKILL)
        child.wait(timeout=5)
        return True
    except ProcessLookupError:
        try:
            child.wait(timeout=5)
            return True
        except subprocess.TimeoutExpired:
            return False
    except (OSError, subprocess.TimeoutExpired):
        return False
