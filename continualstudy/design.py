"""Fixed learning dose and paired external assistance for LM-N04."""
from matchedstudy.design import ARMS, memory_for
STEPS=32
LR=3e-4
MAX_TOKENS=64

def schedule(arm,stage):
    if arm=='frozen' or stage==0: return []
    return [index for pair in range(STEPS//2) for index in (2*(stage-1)+pair%2, pair%2 if stage==2 and arm=='combined' else 2*(stage-1)+pair%2)]
