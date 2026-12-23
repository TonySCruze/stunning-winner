from pathlib import Path
import sys
from autoresearch.runner import read,save
from genesis19r2.engine import probe_states,probe_outcome
from .prepare import meta

def score_all(root):
    m=meta()
    r=read(root/"test.json")
    states=probe_states()
    assert len(r["rows"])==len(m["indices"])
    for i,p in zip(m["indices"],r["rows"],strict=True):
        assert p["index"]==i and 0<p["tokens"]<=16
        assert probe_outcome(states[i],p)==p["outcome"]
    from collections import Counter
    return dict(correct=sum(p["outcome"]=="correct" for p in r["rows"]),count=len(r["rows"]),
                outcomes=dict(Counter(p["outcome"] for p in r["rows"])),seconds=r["seconds"],
                peak_bytes=r["peak_bytes"],size=r["size"])

def summary(data,choices):
    a,b=data["correct"],choices["reference_correct"]
    return dict(passed=a>=5 and a>b,brief=f"Native trained {a}/8 vs stock {b}/8 held-out actions."),(
        f"# GENESIS-19R4 | Native held-out action diagnostic\n\n"
        f"Native trained adapter: {a}/8 correct. Native stock: {b}/8 correct.\n\n"
        "The eight supplied states were previously evaluated in GENESIS-19R2. This is exploratory inference with a fixed adapter. "
        "The adapter was trained on a quantized backbone. No full-episode result is measured here.")
if __name__=="__main__":
    save(Path(sys.argv[2]),score_all(Path(sys.argv[1])))
