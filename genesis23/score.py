"""Score the frozen GENESIS-21 spatial baseline and write its compact report."""
from pathlib import Path
import sys

from autoresearch.runner import read, save
from .engine import ARM
from .rooms import PROTECTED_ROLLOUT_SEEDS, protected_probes
from genesis22.rooms import visibility_class


def score_all(root: Path) -> dict:
    raw = read(root / "test.json")
    if set(raw) != {"spatial-parent"}:
        raise ValueError("GENESIS-23 baseline arm roster mismatch")
    result = raw["spatial-parent"]
    if result["arm"] != ARM or result["split"] != "protected":
        raise ValueError("GENESIS-23 result arm or split mismatch")
    episodes = result["episodes"]
    if [row["seed"] for row in episodes] != list(PROTECTED_ROLLOUT_SEEDS):
        raise ValueError("GENESIS-23 protected rollout roster mismatch")
    expected = protected_probes()
    probes = result["probes"]
    if [row["seed"] for row in probes] != [row["seed"] for row in expected]:
        raise ValueError("GENESIS-23 protected probe roster mismatch")
    for answer, actual in zip(expected, probes, strict=True):
        if (
            actual["split"] != "protected"
            or actual["expected_action"] != answer["answer"]
            or actual["expected_visibility"]
            != visibility_class(answer["ep"], answer["prior_states"])
        ):
            raise ValueError("GENESIS-23 protected probe identity mismatch")

    visual_frames = sum(probe["image_count"] for probe in probes) + sum(
        row["image_count"] for episode in episodes for row in episode["rows"]
    )
    correct_reports = sum(row["report_correct"] for row in probes)
    completed = sum(row["completed"] for row in episodes)
    passed = completed >= 1 and correct_reports >= 3
    runtime = result["runtime"]
    return {
        "parent_sha256": result["parent_sha256"],
        "arm": ARM,
        "device": runtime["device"],
        "precision": runtime["precision"],
        "accelerator": runtime["accelerator"],
        "accelerator_memory_bytes": runtime["accelerator_memory_bytes"],
        "peak_device_allocated_bytes": runtime["peak_device_allocated_bytes"],
        "peak_device_reserved_bytes": runtime["peak_device_reserved_bytes"],
        "completed": completed,
        "total": len(episodes),
        "invalid_responses": sum(row["invalid_responses"] for row in episodes),
        "repeated_rejected_actions": sum(
            row["repeated_rejected_actions"] for row in episodes
        ),
        "probe_actions_correct": sum(row["action_correct"] for row in probes),
        "probe_reports_correct": correct_reports,
        "probe_total": len(probes),
        "visual_frames": visual_frames,
        "visual_tokens": visual_frames * 49,
        "input_tokens": sum(probe["input_tokens"] for probe in probes) + sum(
            row["input_tokens"] for episode in episodes for row in episode["rows"]
        ),
        "output_tokens": sum(probe["output_tokens"] for probe in probes) + sum(
            row["output_tokens"] for episode in episodes for row in episode["rows"]
        ),
        "seconds": result["seconds"],
        "peak_bytes": result["peak_bytes"],
        "model_size": result["size"],
        "episodes": episodes,
        "probes": probes,
        "passed": passed,
    }


def summary(data: dict, choices: dict) -> tuple[dict, str]:
    row = data
    study = choices["study"]
    lines = [
        f"# {study} | 3D spatial baseline",
        "",
        "| Parent | Device / precision | Accelerator | Accelerator peak reserved (GiB) | Protected tasks completed | Probe actions | Grounded reports | Invalid responses | Repeated rejected actions | Visual frames | Input tokens | Output tokens | Peak host working set (GiB) | Inference seconds |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| GENESIS-21 08-lineage-trained | {row['device']} / {row['precision']} | "
        f"{row['accelerator'] or 'none'} | "
        f"{row['peak_device_reserved_bytes'] / 1024 ** 3:.2f} | "
        f"{row['completed']}/{row['total']} | "
        f"{row['probe_actions_correct']}/{row['probe_total']} | "
        f"{row['probe_reports_correct']}/{row['probe_total']} | "
        f"{row['invalid_responses']} | {row['repeated_rejected_actions']} | "
        f"{row['visual_frames']} | {row['input_tokens']} | {row['output_tokens']} | "
        f"{row['peak_bytes'] / 1024 ** 3:.2f} | {row['seconds']:.1f} |",
        "",
        f"Legend: **Parent** is the exact GENESIS-21 lineage-trained visual checkpoint with the GENESIS-22 structured response and three-frame input; no {study} weights were trained. **Device / precision** records CPU or CUDA and the model's float32 precision. **Accelerator** is the GPU model, or none on CPU. **Accelerator peak reserved (GiB)** is the maximum CUDA allocator-reserved VRAM in gibibytes (zero on CPU). **Protected tasks completed** counts successful fresh EvoRoom block-in-bin episodes out of four (24-action cap). **Probe actions** counts teacher-matching actions on four supplied-state probes (two search and two earlier-view memory). **Grounded reports** counts correct not-yet/earlier-view classifications on those same probes. **Invalid responses** counts rollout outputs that fail the required Observation/Next/Action parser. **Repeated rejected actions** counts immediate repeats rejected by the simulator. **Visual frames** sums all current and permitted prior frames processed during protected tests. **Input tokens** and **output tokens** are the model-reported token counts for all protected probe and rollout turns. **Peak host working set (GiB)** is process peak resident working memory in gibibytes. **Inference seconds** is wall time for protected rollouts and probes.",
        "",
        "| Protected rollout seed | Completed | Steps | Invalid responses | Repeated rejected actions |",
        "|---:|---:|---:|---:|---:|",
    ]
    for episode in row["episodes"]:
        lines.append(
            f"| {episode['seed']} | {'yes' if episode['completed'] else 'no'} | "
            f"{episode['steps']} | {episode['invalid_responses']} | "
            f"{episode['repeated_rejected_actions']} |"
        )
    lines.extend([
        "",
        "Legend: **Protected rollout seed** identifies one frozen fresh room. **Completed** indicates that the simulator accepted the terminal action after the block reached its bin. **Steps** counts model actions, capped at 24. **Invalid responses** counts malformed/non-legal outputs. **Repeated rejected actions** counts immediately repeated rejected actions within that episode.",
        "",
        "| Probe seed | Expected visibility | Reported visibility | Action correct | Report correct |",
        "|---:|---|---|---:|---:|",
    ])
    for probe in row["probes"]:
        lines.append(
            f"| {probe['seed']} | {probe['expected_visibility']} | "
            f"{probe['reported_visibility']} | "
            f"{'yes' if probe['action_correct'] else 'no'} | "
            f"{'yes' if probe['report_correct'] else 'no'} |"
        )
    lines.extend([
        "",
        "Legend: **Probe seed** identifies a frozen supplied-state observation. **Expected visibility** is renderer-verified not-yet-seen or seen-earlier. **Reported visibility** is the model's parsed self-report category. **Action correct** compares the model action with the procedural teacher action. **Report correct** compares the parsed category with expected visibility.",
        "",
        f"Baseline prediction: {'passed' if row['passed'] else 'failed'} (at least 1/4 completed tasks and at least 3/4 grounded reports). This records a 3D behavioral reference only; the general research baseline and species identities remain unchanged.",
        "",
        f"Parent checkpoint SHA-256: `{choices['parent']}`. GENESIS-15 ancestor SHA-256: `{choices['genesis15_ancestor']}`. GENESIS-06 MLP SHA-256: `{choices['genesis06_mlp']}`.",
    ])
    return (
        {
            "passed": row["passed"],
            "brief": (
                f"GENESIS-21 visual parent completed {row['completed']}/"
                f"{row['total']} fresh spatial tasks and correctly reported "
                f"{row['probe_reports_correct']}/{row['probe_total']} probes."
            ),
        },
        "\n".join(lines),
    )


if __name__ == "__main__":
    save(Path(sys.argv[2]), score_all(Path(sys.argv[1])))
