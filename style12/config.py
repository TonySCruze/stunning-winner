from style11.config import PARENT,SOURCE,GUIDANCE,digest,read,save
from pathlib import Path
CONFIGS=[dict(steps=48,learning_rate=.00012),dict(steps=80,learning_rate=.00012)]

def prompted(question):
    return question+"\n\nResponse guidance: "+GUIDANCE
