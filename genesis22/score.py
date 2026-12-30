"""Frozen GENESIS-22 protected scoring and compact study report."""
from pathlib import Path
import sys

from autoresearch.runner import read, save
from .model import ARMS
from .rooms import PROTECTED_SEEDS, protected_probes, visibility_class


def score_all(root: Path) -> dict:
    raw = read(root / "test.json")
    if set(raw) != set(ARMS):
        raise ValueError("GENESIS-22 evaluation arm roster mismatch")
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
            if (
                actual["seed"] != expected["seed"]
                or actual["split"] != "protected"
                or actual["expected_action"] != expected["answer"]
                or actual["expected_visibility"] != visibility_class(
                    expected["ep"], expected["prior_states"]
                )
            ):
                raise ValueError(f"Protected probe identity mismatch for {arm}")
        retention = result["retention14"]["summary"]
        output[arm] = {
            "completed": sum(row["completed"] for row in episodes),
            "total": len(episodes),
            "invalid_responses": sum(row["invalid_responses"] for row in episodes),
            "repeated_rejected_actions": sum(row["repeated_rejected_actions"] for row in episodes),
            "recovery_successes": sum(row["recovery_successes"] for row in episodes),
            "steps_to_goal": [
                row["steps_to_goal"] for row in episodes if row["steps_to_goal"] is not None
            ],
            "probe_actions_correct": sum(row["action_correct"] for row in probes),
            "probe_reports_correct": sum(row["report_correct"] for row in probes),
            "probe_total": len(probes),
            "retention14_correct": retention["correct"],
            "retention14_total": 6,
            "seconds": result["seconds"],
            "peak_bytes": result["peak_bytes"],
            "size": result["size"],
        }
    temporal = output["spatial-three-frame"]
    single = output["spatial-single-frame"]
    passed = (
        temporal["completed"] >= 4
        and temporal["completed"] >= single["completed"] + 2
        and temporal["repeated_rejected_actions"] < single["repeated_rejected_actions"]
        and temporal["probe_reports_correct"] >= 7
    )
    return {"arms": output, "passed": passed}


def summary(data: dict, choices: dict) -> tuple[dict, str]:
    arms = data["arms"]
    lines = [
        "# GENESIS-22 | Spatial search and temporal visual context",
        "",
        "| Arm | Protected tasks | Search/memory actions | Grounded reports | Invalid responses | Repeated rejected actions | G14 retention | Seconds |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for arm in ("lineage-base", "spatial-single-frame", "spatial-three-frame"):
        row = arms[arm]
        lines.append(
            f"| {arm} | {row['completed']}/{row['total']} | "
            f"{row['probe_actions_correct']}/{row['probe_total']} | "
            f"{row['probe_reports_correct']}/{row['probe_total']} | "
            f"{row['invalid_responses']} | {row['repeated_rejected_actions']} | "
            f"{row['retention14_correct']}/{row['retention14_total']} | {row['seconds']:.1f} |"
        )
    lines.extend([
        "",
        "Legend: **Arm** is the pinned GENESIS-15 plus GENESIS-06 MLP lineage before training, or its matched single-frame/three-frame GENESIS-22 continuation. **Protected tasks** counts completed fresh procedural block-to-bin episodes out of eight (24 actions maximum). **Search/memory actions** counts exact teacher-matching actions on eight frozen supplied-state probes (four target-not-yet-seen and four target-seen-in-an-earlier-view). **Grounded reports** counts short observation reports correctly classifying the target as not yet seen or seen only in an earlier view on those same eight probes. **Invalid responses** counts roll-out outputs that fail the required Observation/Next/Action format or legal-action parser. **Repeated rejected actions** counts immediate repeats of an action rejected by the simulator. **G14 retention** counts correct answers on six established GENESIS-14 text probes; this is diagnostic, not a spatial-promotion veto. **Seconds** is protected evaluation wall time, including rollout, probe, and retention inference.",
        "",
        "| Decision item | Result |",
        "|---|---|",
        f"| Development-selected arm | {choices['selected_arm']} |",
        f"| Three-frame completion gain over single-frame | {arms['spatial-three-frame']['completed'] - arms['spatial-single-frame']['completed']:+d} episodes |",
        f"| Prospective GENESIS-22 prediction | {'passed' if data['passed'] else 'failed'} |",
        "",
        "Legend: **Decision item** names the development lock or a prospective comparison. **Result** reports the locked arm, difference in completed protected episodes, or whether all prespecified prediction criteria passed.",
        "",
        f"Lineage base completed {arms['lineage-base']['completed']}/8 protected tasks. The selected candidate is not automatically promoted; baseline advancement requires the prespecified useful-behavior result and separate review of losses and costs.",
    ])
    brief = (
        f"Three-frame completed {arms['spatial-three-frame']['completed']}/8, "
        f"single-frame {arms['spatial-single-frame']['completed']}/8, "
        f"lineage base {arms['lineage-base']['completed']}/8; "
        f"three-frame reports {arms['spatial-three-frame']['probe_reports_correct']}/8; "
        f"prediction {'passed' if data['passed'] else 'failed'}."
    )
    return dict(passed=data["passed"], brief=brief), "\n".join(lines)


if __name__ == "__main__":
    save(Path(sys.argv[2]), score_all(Path(sys.argv[1])))
