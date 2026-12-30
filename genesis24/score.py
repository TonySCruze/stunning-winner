"""Frozen GENESIS-24 protected scoring and concise report."""
from pathlib import Path
import sys

from autoresearch.runner import read, save
from .engine import ARMS
from .rooms import PROTECTED_SEEDS, protected_probes, visibility_class


def score_all(root: Path) -> dict:
    raw = read(root / "test.json")
    if set(raw) != set(ARMS):
        raise ValueError("GENESIS-24 evaluation arm roster mismatch")
    expected_probes = protected_probes()
    output = {}
    for arm in ARMS:
        result = raw[arm]
        episodes = result["episodes"]
        if [row["seed"] for row in episodes] != list(PROTECTED_SEEDS):
            raise ValueError(f"Protected episode roster mismatch for {arm}")
        probes = result["probes"]
        if len(probes) != len(expected_probes):
            raise ValueError(f"Protected probe count mismatch for {arm}")
        for expected, actual in zip(expected_probes, probes, strict=True):
            expected_visibility = visibility_class(expected["ep"], expected["prior_states"])
            if (
                actual["seed"] != expected["seed"]
                or actual["split"] != "protected"
                or actual["expected_action"] != expected["answer"]
                or actual["expected_visibility"] != expected_visibility
            ):
                raise ValueError(f"Protected probe identity mismatch for {arm}")
        retention = result["retention14"]["summary"]
        output[arm] = {
            "completed": sum(row["completed"] for row in episodes),
            "total": len(episodes),
            "invalid_responses": sum(row["invalid_responses"] for row in episodes),
            "repeated_rejected_actions": sum(
                row["repeated_rejected_actions"] for row in episodes
            ),
            "recovery_successes": sum(row["recovery_successes"] for row in episodes),
            "steps_to_goal": [
                row["steps_to_goal"] for row in episodes if row["steps_to_goal"] is not None
            ],
            "search_scan_actions": sum(row["scan_action"] for row in probes[:4]),
            "probe_actions_correct": sum(row["action_correct"] for row in probes),
            "probe_reports_correct": sum(row["report_correct"] for row in probes),
            "probe_total": len(probes),
            "retention14_correct": retention["correct"],
            "retention14_total": 6,
            "seconds": result["seconds"],
            "host_peak_bytes": result["memory"]["host_peak_bytes"],
            "cuda_peak_reserved_bytes": result["memory"]["cuda_peak_reserved_bytes"],
            "size": result["size"],
        }
    baseline = output["research-baseline"]
    parent = output["genesis21-parent"]
    candidate = output["search-trained"]
    passed = (
        candidate["completed"] >= 4
        and candidate["completed"] >= baseline["completed"] + 2
        and candidate["completed"] >= parent["completed"] + 2
        and candidate["search_scan_actions"] >= 6
        and candidate["repeated_rejected_actions"] < parent["repeated_rejected_actions"]
        and candidate["probe_reports_correct"] >= 6
    )
    return {"arms": output, "passed": passed}


def _gib(value: int) -> str:
    return f"{value / 1024 ** 3:.2f}"


def summary(data: dict, choices: dict) -> tuple[dict, str]:
    arms = data["arms"]
    lines = [
        "# GENESIS-24 | Search before action",
        "",
        "| Arm | Protected rooms | Search turns | Grounded reports | Repeated rejected actions | Invalid responses | GENESIS-14 retention | Wall time (s) | Host peak (GiB) | CUDA peak reserved (GiB) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in ("research-baseline", "genesis21-parent", "search-trained"):
        row = arms[arm]
        lines.append(
            f"| {arm} | {row['completed']}/{row['total']} | "
            f"{row['search_scan_actions']}/4 | "
            f"{row['probe_reports_correct']}/{row['probe_total']} | "
            f"{row['repeated_rejected_actions']} | {row['invalid_responses']} | "
            f"{row['retention14_correct']}/{row['retention14_total']} | "
            f"{row['seconds']:.1f} | {_gib(row['host_peak_bytes'])} | "
            f"{_gib(row['cuda_peak_reserved_bytes'])} |"
        )
    lines.extend([
        "",
        "Legend: **Arm** is the unchanged GENESIS-21 trained spatial checkpoint or its continuing GENESIS-24 LoRA. **Protected rooms** counts completed fresh block-to-bin episodes out of eight (24 actions maximum). **Search turns** counts the four target-not-current probes on which the agent selected either turn action; direction is not hard-coded. **Grounded reports** counts correct visibility classifications across eight protected search and prior-view probes. **Repeated rejected actions** counts immediate repeats of simulator-rejected actions. **Invalid responses** counts malformed outputs or illegal actions across the protected rollouts. **GENESIS-14 retention** counts correct answers on six established text probes and is a diagnostic, not a spatial veto. **Wall time (s)** is protected inference time, including probes, rollouts and retention. **Host peak (GiB)** is maximum process working set; **CUDA peak reserved (GiB)** is the maximum T4 memory reserved by PyTorch.",
        "",
        "| Decision | Result |",
        "|---|---|",
        f"| Development-locked candidate | {choices['selected_arm']} |",
        f"| Completion difference vs official baseline | {arms['search-trained']['completed'] - arms['research-baseline']['completed']:+d} rooms |",
        f"| Completion difference vs GENESIS-21 parent | {arms['search-trained']['completed'] - arms['genesis21-parent']['completed']:+d} rooms |",
        f"| Prospective prediction | {'passed' if data['passed'] else 'failed'} |",
        "",
        "Legend: **Decision** identifies the locked development candidate or a prospective comparison. **Result** gives the selected arm, completion difference relative to GENESIS-21, or whether all prespecified requirements passed.",
        "",
        f"The research baseline completed {arms['research-baseline']['completed']}/8 and the "
        f"GENESIS-21 parent completed {arms['genesis21-parent']['completed']}/8 protected rooms. "
        "A positive study result is evidence for this specific trained descendant; it does not change species releases or individual identities.",
    ])
    brief = (
        f"Search-trained completed {arms['search-trained']['completed']}/8 rooms "
        f"versus official baseline {arms['research-baseline']['completed']}/8 and "
        f"GENESIS-21 parent {arms['genesis21-parent']['completed']}/8; "
        f"search turns {arms['search-trained']['search_scan_actions']}/4; "
        f"prediction {'passed' if data['passed'] else 'failed'}."
    )
    return {"passed": data["passed"], "brief": brief}, "\n".join(lines)


if __name__ == "__main__":
    save(Path(sys.argv[2]), score_all(Path(sys.argv[1])))
