"""Fresh EvoRoom seeds for the GENESIS-23 spatial baseline."""
from genesis22.rooms import _sample, probe_states, trajectory

TRAIN_SEEDS = tuple(range(2501, 2509))
DEV_ROLLOUT_SEEDS = (2301, 2302)
DEV_SEARCH_SEEDS = (2311, 2312)
DEV_MEMORY_SEEDS = (2313, 2314)
PROTECTED_ROLLOUT_SEEDS = (2401, 2402, 2403, 2404)
PROTECTED_SEARCH_SEEDS = (2411, 2412)
PROTECTED_MEMORY_SEEDS = (2413, 2414)

ALL_SEEDS = (
    *TRAIN_SEEDS,
    *DEV_ROLLOUT_SEEDS,
    *DEV_SEARCH_SEEDS,
    *DEV_MEMORY_SEEDS,
    *PROTECTED_ROLLOUT_SEEDS,
    *PROTECTED_SEARCH_SEEDS,
    *PROTECTED_MEMORY_SEEDS,
)


def training_examples() -> list[dict]:
    rows = [
        row
        for seed in TRAIN_SEEDS
        for row in trajectory(seed, "practice")
    ]
    examples = _sample(rows, 24)
    if len(examples) != 24 or sum(row["recovery"] for row in examples) < 4:
        raise AssertionError("GENESIS-23 practice curriculum is incomplete")
    return examples


def development_probes() -> list[dict]:
    return probe_states(DEV_SEARCH_SEEDS, DEV_MEMORY_SEEDS, "dev")


def protected_probes() -> list[dict]:
    return probe_states(PROTECTED_SEARCH_SEEDS, PROTECTED_MEMORY_SEEDS, "protected")
