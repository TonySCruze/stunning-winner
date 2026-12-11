from pathlib import Path


DEV = range(701, 711)
TEST = range(801, 811)
RATES = (.001, .01)
LOCK = Path('research/H4-P06-choices.json')
ARMS = ('combined', 'adaptor-only', 'hindsight-only', 'neither', 'binary-combined')
ADAPTOR = ('combined', 'adaptor-only', 'binary-combined')
REPLAY = ('combined', 'hindsight-only', 'binary-combined')
STEPS = 40
BATCH = 64
PARENT_SCALARS = 1_083_148
ADAPTOR_SCALARS = 8192
READOUT_SCALARS = 6156
TOTAL_SCALARS = PARENT_SCALARS + ADAPTOR_SCALARS + READOUT_SCALARS
DEV_STRATA = ('familiar',)
TEST_STRATA = ('acquisition', 'familiar', 'novel')
