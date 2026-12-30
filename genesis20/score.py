from pathlib import Path
from collections import Counter
import sys
from autoresearch.runner import read, save
from genesis19.world import jobs, begin, advance
from genesis15.retention import old14
from genesis14.interaction import probe_score as score14
from .model import ARMS
from .engine import probe_states, probe_outcome


def score_all(root):
    raw = read(root / "test.json")
    assert set(raw) == set(ARMS)
    out = {}
    js = jobs("test")
    states = probe_states()
    rjs = old14("test")
    for arm in ARMS:
        d = raw[arm]
        worlds = {}
        for j, e in zip(js, d["episodes"], strict=True):
            s, c = begin(j)
            assert 1 <= len(e["rows"]) <= 7
            for r in e["rows"]:
                assert not s.ended
                assert advance(s, c, r["text"], r["ended"]) == r["outcome"]
                assert 0 < r["tokens"] <= 16
            assert e["completed"] == (s.ended and s.confirmed)
            assert e["premature"] == (e["rows"][-1]["outcome"] == "premature")
            assert s.ended or len(e["rows"]) == 7
            w = worlds.setdefault(j.world, dict(jobs=0, completed=0, premature=0, errors=0))
            w["jobs"] += 1
            w["completed"] += e["completed"]
            w["premature"] += e["premature"]
            w["errors"] += sum(r["outcome"] in ("wrong", "invalid", "redundant", "extra") for r in e["rows"])
        ps = d["probes"]
        assert len(ps) == len(states)
        for row, r in zip(states, ps, strict=True):
            assert r["world"] == row["job"].world and r["step"] == row["step"]
            assert probe_outcome(row, r) == r["outcome"] and 0 < r["tokens"] <= 16
        outcomes = dict(Counter(r["outcome"] for r in ps))
        ret_raw = d["retention14"]
        ret_check = score14(rjs, ret_raw)
        assert ret_check == ret_raw["summary"]
        review_probes = [r for r in ps if r["world"] == "review"]
        out[arm] = dict(
            worlds=worlds,
            probe_correct=sum(r["outcome"] == "correct" for r in ps),
            probe_count=len(ps),
            review_probe_correct=sum(r["outcome"] == "correct" for r in review_probes),
            review_probe_count=len(review_probes),
            probe_outcomes=outcomes,
            retention14=ret_check,
            size=d["size"],
            seconds=d["seconds"],
            peak_bytes=d["peak_bytes"],
        )
    return out


def summary(data, choices):
    def rev_comp(a):
        return data[a]["worlds"]["review"]["completed"]

    def rev_probe(a):
        return data[a]["review_probe_correct"]

    def prac_comp(a):
        return sum(v["completed"] for k, v in data[a]["worlds"].items() if k != "review")

    fresh_improved = (rev_comp("08-fresh-trained") > rev_comp("08-stock")) or (
        rev_probe("08-fresh-trained") > rev_probe("08-stock")
    )
    lineage_improved = (rev_comp("08-lineage-trained") > rev_comp("08-lineage")) or (
        rev_probe("08-lineage-trained") > rev_probe("08-lineage")
    )
    passed = fresh_improved or lineage_improved

    lines = [
        "# GENESIS-20 | Native 0.8B fresh vs. continued lineage",
        "",
        "| Arm | Review jobs | Practice jobs | All probes | Review probes | G14 retention | Seconds |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, d in data.items():
        ret = d["retention14"]
        ret_str = f'{ret["correct"]}/{len(old14("test"))}'
        lines.append(
            f'| {arm} | {rev_comp(arm)}/4 | {prac_comp(arm)}/3 | '
            f'{d["probe_correct"]}/{d["probe_count"]} | '
            f'{d["review_probe_correct"]}/{d["review_probe_count"]} | '
            f'{ret_str} | {d["seconds"]:.1f} |'
        )
    lines.extend([
        "",
        "Legend: Arm identifies the native float32 Qwen3.5-0.8B starting point and whether it received the 21-update heuristic curriculum. "
        "Review jobs count completed episodes out of four held-out review tasks (7-turn max, 16 tokens/action). "
        "Practice jobs count completed episodes out of three trained-world tasks (route, stock, convert). "
        "All probes count exact valid correct next actions across 13 supplied states (5 practice + 8 held-out review). "
        "Review probes count the 8 held-out review subset. "
        "G14 retention counts correct actions on 6 fresh GENESIS-14 probes. "
        "Seconds reports wall-clock evaluation time for that arm excluding training.",
        "",
        f"Fresh delta: review jobs {rev_comp('08-fresh-trained') - rev_comp('08-stock'):+d}, "
        f"review probes {rev_probe('08-fresh-trained') - rev_probe('08-stock'):+d}, "
        f"all probes {data['08-fresh-trained']['probe_correct'] - data['08-stock']['probe_correct']:+d}.",
        f"Lineage delta: review jobs {rev_comp('08-lineage-trained') - rev_comp('08-lineage'):+d}, "
        f"review probes {rev_probe('08-lineage-trained') - rev_probe('08-lineage'):+d}, "
        f"all probes {data['08-lineage-trained']['probe_correct'] - data['08-lineage']['probe_correct']:+d}.",
    ])
    brief = (
        f"Fresh: {rev_comp('08-fresh-trained')}/4 rev ({rev_probe('08-fresh-trained')}/8 probes) "
        f"vs stock {rev_comp('08-stock')}/4 ({rev_probe('08-stock')}/8). "
        f"Lineage: {rev_comp('08-lineage-trained')}/4 rev ({rev_probe('08-lineage-trained')}/8 probes) "
        f"vs base {rev_comp('08-lineage')}/4 ({rev_probe('08-lineage')}/8). "
        f"Prediction {'passed' if passed else 'failed'}."
    )
    return dict(passed=passed, brief=brief), "\n".join(lines)


if __name__ == "__main__":
    save(Path(sys.argv[2]), score_all(Path(sys.argv[1])))
