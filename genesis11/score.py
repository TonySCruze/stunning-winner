"""Protected results, reported by fresh block and cumulative retention."""
from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import jobs
from .interaction import score
from .engine import ARMS


def score_all(root):
    raw=read(root/"test.json")
    result={}
    for arm in ("reference",*ARMS):
        result[arm]=[]
        for b,r in enumerate(raw[arm]):
            states=[s for k in range(b+1) for s in jobs("test",k)]
            total=score(states,r["trace"])
            assert total==r["metrics"]
            n=len(list(jobs("test",b)))
            fresh=score(states[-n:],dict(traces=r["trace"]["traces"][-n:],seconds=0))
            result[arm].append(dict(fresh=fresh,cumulative=total))
        assert len(result[arm])==3
    return result


def summary(data,choices):
    j=data["jepa"][-1]
    l=data["language"][-1]
    ref=data["reference"][-1]
    passed=(j["fresh"]["completed"]>l["fresh"]["completed"] and
            j["fresh"]["completed"]>=ref["fresh"]["completed"] and
            j["cumulative"]["completed"]>=l["cumulative"]["completed"]-1 and
            j["cumulative"]["premature"]<=l["cumulative"]["premature"]+1)
    lines=["# GENESIS-11 protected results","",
           "| Arm | Block | Fresh complete | All complete | Placed | Premature | Repeats | Help | Actions/job | Calls | Tokens |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for arm,rows in data.items():
        for b,r in enumerate(rows,1):
            f,c=r["fresh"],r["cumulative"]
            ratio="—" if c["actions_per_completion"] is None else f'{c["actions_per_completion"]:.2f}'
            lines.append(f'| {arm} | {b} | {f["completed"]} | {c["completed"]} | {c["placed"]} | {c["premature"]} | {c["repeated"]} | {c["help"]} | {ratio} | {c["calls"]} | {c["tokens"]} |')
    lines.extend(["","Legend: Block is the successive experience block. Fresh complete counts confirmed jobs ended with Done in that block. All complete, placed, premature, repeats, help, actions/job, calls and generated tokens cover all blocks through that point. Actions/job divides calls by completed jobs. Each block has six protected jobs. Fresh timing is not measured separately.","",
                  "Prediction passed." if passed else "Prediction failed."])
    brief=f'Prediction {"passed" if passed else "failed"}; final fresh completions JEPA {j["fresh"]["completed"]}/6, language {l["fresh"]["completed"]}/6, reference {ref["fresh"]["completed"]}/6.'
    return dict(passed=passed,brief=brief),"\n".join(lines)


if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
