from .common import *
import sys

def summary(d,lock):
    v=verdict(d["parent_test_review"],d["candidate_test_review"],list(d["parent_test_review"]))
    passed=lock["accepted"] and v["accepted"]
    brief=f"Development accepted {lock['accepted']}; protected presentation gains {v['gains']}; content losses {v['losses']}; presentation regressions {v['regressions']}; pass {passed}"
    return dict(passed=passed,brief=brief,protected=v),brief+"\n"
if __name__=="__main__":
    root=Path(sys.argv[1]);lock=read("research/LM-N12-choices.json")
    names=["parent-dev","parent-dev-review","parent-test","parent-test-review","candidate-test","candidate-test-review"]
    for r in lock["roster"]:names.extend(r["name"]+suffix for suffix in ("","-review","-decision"))
    d={n.replace("-","_"):read(root/(n+".json")) for n in names}
    d.update(choices=lock,reviewer="Codex rubric review, arm and target visible; no independent second rater")
    save(sys.argv[2],d)
