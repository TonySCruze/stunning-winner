# GENESIS-20 | Development review

Both native float32 Qwen3.5-0.8B training arms completed 21 updates (41 exposures with uniform rehearsal, 72 rank-8 LoRA projections, 2,654,208 trainable parameters). Zero CUDA/GPU was used; peak working set was **4.85 GiB** (limit 10.5 GiB). The 268-test suite passed.

| Arm | Fit time (s) | Loss (first → last) | Final rehearsal loss | Pre-dev | Post-dev | G14 dev retention |
|---|---:|---:|---:|---:|---:|---:|
| `08-fresh-trained` | 196.0 | 8.033 → 0.119 | 0.023 | 2/6 | 4/6 | 2/6 |
| `08-lineage-trained` | 169.8 | 7.617 → 0.009 | 0.001 | 2/6 | 4/6 | 5/6 |

Legend: **Arm** identifies the native float32 starting point (`official Qwen3.5-0.8B` vs. `GENESIS-06` MLP + `GENESIS-15` LoRA). **Fit time (s)** is wall-clock seconds for training, checkpoint saving, dev probes and dev retention. **Loss (first → last)** is cross-entropy on the new example of update 1 and update 21. **Final rehearsal loss** is cross-entropy on the replayed example at update 21. **Pre-dev** and **Post-dev** count exact correct first actions across the 6 `GENESIS-19` dev jobs before and after training. **G14 dev retention** counts correct actions on 6 `GENESIS-14` dev probes after training.

## Observations

- Removing dynamic `int8` quantization and restoring full 72-projection LoRA eliminated the `GENESIS-19R2` floor (`0/6` invalid/wrong → `4/6` correct, `0` invalid, `0` wrong for both arms).
- Before training, `08-lineage` emitted `<tool_call>` spillover on 3/6 dev prompts from its prior tool-use training, whereas `08-stock` emitted `Answer:` templates on 4/6 non-conversion prompts.
- After 21 matched updates, both arms reached identical `4/6` dev behavior, with `redundant` `read route` / `read threshold` calls on the two jobs where those facts were already supplied.
- On `GENESIS-14` dev retention, `08-lineage-trained` kept `5/6` correct versus `2/6` for `08-fresh-trained`.

Both final checkpoints are pinned in [GENESIS-20-choices.json](GENESIS-20-choices.json) without test-set selection. Proceed to locked protected evaluation across all four arms.
