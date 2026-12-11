from naturalstudy.config import MODEL, WEIGHT_HASH
ID='LM-N05'
ARMS=('frozen','combined','continued')
LESSONS=4
FACTS=8
CONTROLS=4
STEPS=32
LR=3e-4
MAX_TOKENS=64
TOTAL=134515008
TRAINABLE=3540096
WORLDS={'dev':(0,), 'test':(0,1,2)}
def seed(phase,world,i): return (3780 if phase=='dev' else 3980)+100*world+i
