from .config import *
import sys
def summary(d,lock):
    labels=d["test_review"]; runs=d["test"]["runs"]
    wins=[]; regressions=[]; losses=[]
    for k in ("T0","T1","T2","T3","F0","F1","F2","U0","U1","U2"):
        a,b=labels[k+"-current"],labels[k+"-guided"]
        if a["content"] and not b["content"]: losses.append(k)
        if k.startswith("T"):
            if b["presentation"]>a["presentation"] and b["content"]: wins.append(k)
            if b["presentation"]<a["presentation"]: regressions.append(k)
    passed=len(wins)>=2 and not regressions and not losses
    brief=f"Presentation wins {wins}; presentation regressions {regressions}; content losses {losses}; pass {passed}"
    return dict(passed=passed,brief=brief,wins=wins,regressions=regressions,losses=losses),brief+"\n"
if __name__=="__main__":
    root=Path(sys.argv[1]);save(sys.argv[2],dict(dev=read(root/"dev.json"),dev_review=read(root/"dev-review.json"),test=read(root/"test.json"),test_review=read(root/"test-review.json"),reviewer="Codex rubric review, target visible; no independent second rater"))
