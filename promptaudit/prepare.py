from interface02.prepare import roster as prior,checkpoint
from naturalstudy.config import WEIGHT_HASH


def roster():
    return dict(stock=WEIGHT_HASH,**prior())


if __name__=="__main__":
    for key,sha in prior().items():
        checkpoint(key,sha)
