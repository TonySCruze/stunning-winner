# GENESIS-20 | Native 0.8B fresh vs. continued lineage

The registered prediction passed. Removing dynamic `int8` quantization and restoring full 72-projection rank-8 LoRA eliminated the `GENESIS-19R2` score floor: both trained arms reached **12/13 supplied-state probes (7/8 held-out review)**, up from **0/8** for `08-stock` and **3/8** for `08-lineage`. Neither arm completed the four held-out `review` rollouts (`0/4`), so `GENESIS-15` remains the research baseline.

| Arm | Review jobs | Practice jobs | All probes | Review probes | G14 retention | Eval time (s) |
|---|---:|---:|---:|---:|---:|---:|
| `08-stock` | 0/4 | 1/3 | 1/13 | 0/8 | 2/6 | 201.8 |
| `08-fresh-trained` | 0/4 | 2/3 | 12/13 | 7/8 | 3/6 | 70.8 |
| `08-lineage` | 0/4 | 1/3 | 5/13 | 3/8 | 6/6 | 215.2 |
| `08-lineage-trained` | 0/4 | 3/3 | 12/13 | 7/8 | 5/6 | 69.5 |

Legend: **Arm** identifies the native float32 Qwen3.5-0.8B starting point (`official stock` vs. `GENESIS-06` MLP + `GENESIS-15` LoRA) and whether it received the 21-update heuristic curriculum. **Review jobs** counts completed episodes out of four fresh held-out `review` tasks (7-turn max, 16 tokens/action). **Practice jobs** counts completed episodes out of three trained-world tasks (`route`, `stock`, `convert`). **All probes** counts exact valid correct next actions across 13 supplied states (5 practice + 8 held-out review). **Review probes** counts the 8 held-out review subset. **G14 retention** counts correct actions on 6 fresh `GENESIS-14` probes. **Eval time (s)** reports wall-clock seconds for that arm's evaluation excluding training.

## Deltas and answer to the interference question

- **Fresh delta (`08-fresh-trained − 08-stock`):** review jobs `+0`, practice jobs `+1`, all probes `+11`, review probes `+7`, G14 retention `+1`.
- **Lineage delta (`08-lineage-trained − 08-lineage`):** review jobs `+0`, practice jobs `+2`, all probes `+7`, review probes `+4`, G14 retention `-1`.

Prior EvoMind training **did not interfere with learning** the new curriculum. Before training, `08-lineage` exhibited `<tool_call>` spillover on 6/13 probes from its earlier tool-use training, lowering its zero-shot score on the new format. After 21 matched updates, `08-lineage-trained` matched `08-fresh-trained` on supplied-state probes (`12/13`, `7/8` review), beat it on practice rollouts (`3/3` with `0` errors vs. `2/3`), and retained **`5/6`** on `GENESIS-14` (vs. `3/6` for fresh).

## Why review jobs stayed 0/4 despite 7/8 review probes

Inspecting the protected traces explains the gap cleanly:
- On `review[0]`, both trained arms emitted `Done` immediately (premature — the single missed review probe).
- On `review[1]` and `review[2]`, both arms correctly ran `read limit`, then stumbled on the **decision/write step**: `08-fresh-trained` emitted bare `accept` (invalid) then `Done`; `08-lineage-trained` emitted `Answer: Yes` / `set limit` then `Partial ...`.
- On `review[3]`, both arms correctly ran `read limit`, got `"limit is unavailable"`, and issued `Partial limit` before checking the missing `value` field.

This reflects curriculum coverage rather than quantization collapse or lineage interference: the `GENESIS-19` training slice mainly sampled step 0 and the terminal step, under-sampling intermediate `set VALUE` decisions and checking all remaining fields before `Partial`.

## Resources and decision

- **Device:** CPU only (3 threads, zero CUDA/NVIDIA GPU).
- **Development:** 436 s (7m16s), peak working set **4.85 GiB**, 268 tests passed. `08-fresh-trained` fit 196.0 s; `08-lineage-trained` fit 169.8 s.
- **Evaluation:** 600 s (10m0s), peak working set **5.37 GiB** (`5,760,778,240` bytes).
- **Total wall-clock:** ~17m16s across both AutoResearch runs (`20261230-024606-036884`, `20261230-025335-393530`), well inside the 60-minute cap and 10.5 GiB guard.

**Decision:** Keep `GENESIS-15` as the official research baseline (held-out review jobs remain `0/4`). Carry the `GENESIS-15` lineage forward with confidence — interference is not the blocker. Proceed to **EvoRoom v0** (dual-camera Three.js 3D playroom + 1-frame CPU vision smoke test on stock `Qwen3.5-0.8B` `ForConditionalGeneration`).

[Protocol](GENESIS-20-protocol.md) · [Development review](GENESIS-20-development-review.md) · [Choices](GENESIS-20-choices.json) · [Scores](GENESIS-20.json)
