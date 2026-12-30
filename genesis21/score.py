from pathlib import Path
import sys
from autoresearch.runner import read, save
from genesis15.retention import old14
from genesis14.interaction import probe_score as score14
from .model import ARMS
from .rooms import EVAL_ROOMS, PROTECTED_ROOMS, probe_states


def score_all(root):
    raw = read(root / "test.json")
    assert set(raw) == set(ARMS)
    expected_states = probe_states(EVAL_ROOMS)
    rjs = old14("test")
    out = {}
    for arm in ARMS:
        d = raw[arm]
        eps = d["episodes"]
        assert len(eps) == len(EVAL_ROOMS)
        prac_done = sum(1 for e in eps if e["split"] == "practice" and e["completed"])
        prot_done = sum(1 for e in eps if e["split"] == "protected" and e["completed"])
        ps = d["probes"]
        assert len(ps) == len(expected_states)
        for exp, got in zip(expected_states, ps, strict=True):
            assert got["room_id"] == exp["room_id"] and got["expected"] == exp["answer"]
            assert got["correct"] == (got["predicted"] == got["expected"])
        prot_ps = [p for p in ps if p["split"] == "protected"]
        ret = score14(rjs, d["retention14"])
        assert ret == d["retention14"]["summary"]
        out[arm] = dict(
            practice_completed=prac_done,
            practice_total=sum(1 for e in eps if e["split"] == "practice"),
            protected_completed=prot_done,
            protected_total=len(PROTECTED_ROOMS),
            all_probes_correct=sum(p["correct"] for p in ps),
            all_probes_total=len(ps),
            protected_probes_correct=sum(p["correct"] for p in prot_ps),
            protected_probes_total=len(prot_ps),
            invalid_episode_actions=sum(e["invalid_actions"] for e in eps),
            retention14=ret,
            size=d["size"],
            seconds=d["seconds"],
            peak_bytes=d["peak_bytes"],
        )
    return out


def summary(data, choices):
    fresh_gain = data["08-fresh-trained"]["protected_probes_correct"] - data["08-fresh-stock"]["protected_probes_correct"]
    lineage_gain = data["08-lineage-trained"]["protected_probes_correct"] - data["08-lineage-base"]["protected_probes_correct"]
    any_done = (
        data["08-fresh-trained"]["practice_completed"] + data["08-fresh-trained"]["protected_completed"]
        + data["08-lineage-trained"]["practice_completed"] + data["08-lineage-trained"]["protected_completed"]
    ) > 0
    passed = (fresh_gain > 0 or lineage_gain > 0) and any_done
    lines = [
        "# GENESIS-21 | Embodied 1st-person 3D vision in EvoRoom",
        "",
        "| Arm | Practice rooms | Protected rooms | All visual probes | Protected probes | G14 text retention | Seconds |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for arm, d in data.items():
        lines.append(
            f'| {arm} | {d["practice_completed"]}/{d["practice_total"]} | '
            f'{d["protected_completed"]}/{d["protected_total"]} | '
            f'{d["all_probes_correct"]}/{d["all_probes_total"]} | '
            f'{d["protected_probes_correct"]}/{d["protected_probes_total"]} | '
            f'{d["retention14"]["correct"]}/6 | {d["seconds"]:.1f} |'
        )
    lines.extend([
        "",
        "Legend: Arm identifies the multimodal Qwen3.5-0.8B initialization (852,985,920 total params, frozen ViT, 72 text LoRA projections). "
        "Practice rooms count completed episodes in practice-1 and practice-2 (20-step max). "
        "Protected rooms count completed episodes in held-out protected-1 and protected-2. "
        "All visual probes count exact teacher-matching actions across 16 first-person 224x224 frames (4 per room). "
        "Protected probes count the 8 held-out protected frames. "
        "G14 text retention counts correct actions on 6 fresh GENESIS-14 text probes. "
        "Seconds reports wall-clock evaluation time excluding training.",
        "",
        f"Fresh protected probe delta: {fresh_gain:+d}. Lineage protected probe delta: {lineage_gain:+d}.",
    ])
    brief = (
        f"Fresh: {data['08-fresh-trained']['protected_probes_correct']}/8 prot probes "
        f"(vs {data['08-fresh-stock']['protected_probes_correct']}/8), "
        f"{data['08-fresh-trained']['practice_completed']}/2 prac, {data['08-fresh-trained']['protected_completed']}/2 prot jobs. "
        f"Lineage: {data['08-lineage-trained']['protected_probes_correct']}/8 prot probes "
        f"(vs {data['08-lineage-base']['protected_probes_correct']}/8), "
        f"{data['08-lineage-trained']['practice_completed']}/2 prac, {data['08-lineage-trained']['protected_completed']}/2 prot jobs. "
        f"Prediction {'passed' if passed else 'failed'}."
    )
    return dict(passed=passed, brief=brief), "\n".join(lines)


if __name__ == "__main__":
    save(Path(sys.argv[2]), score_all(Path(sys.argv[1])))
