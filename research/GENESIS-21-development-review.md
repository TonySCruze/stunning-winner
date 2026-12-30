# GENESIS-21 | Development review

Both native float32 multimodal Qwen3.5-0.8B arms (`852,985,920` total params, `100,592,896` frozen ViT, `2,654,208` trainable rank-8 text LoRA across 72 projections) completed 24 updates (47 exposures with uniform rehearsal). Peak working set was **5.23 GiB** (limit 10.5 GiB), strictly CPU-only (3 threads, zero CUDA). All 275 unit tests passed.

| Arm | Fit time (s) | Loss (first → last) | Final rehearsal loss | Pre-dev (`dev-1`) | Post-dev (`dev-1`) | Dev rollout | G14 text dev retention |
|---|---:|---:|---:|---:|---:|---:|---:|
| `08-fresh-trained` | 340.7 | 1.967 → 1.051 | 1.075 | 0/4 | 2/4 | 0/1 (20 steps, 0 invalid) | 2/6 |
| `08-lineage-trained` | 312.3 | 2.565 → 0.434 | 0.543 | 1/4 | 1/4 | 0/1 (20 steps, 0 invalid) | 6/6 |

Legend: **Arm** identifies the native float32 multimodal starting point. **Fit time (s)** includes training, checkpoint saving, `dev-1` probes, `dev-1` rollout and `GENESIS-14` dev text retention. **Loss (first → last)** is cross-entropy on the action tokens at updates 1 and 24. **Final rehearsal loss** is cross-entropy on the replayed frame at update 24. **Pre-dev** and **Post-dev** count exact teacher-matching actions across 4 held-out `dev-1` visual states (`move_forward`, `pick_up`, `drop`, `done`). **Dev rollout** reports full-episode completion on `dev-1` (20-step max). **G14 text dev retention** counts correct actions on 6 fresh `GENESIS-14` text probes after visual training.

## Observations

- Vision training ran cleanly and fast on CPU (~5.2–5.7 min per arm) with zero invalid action outputs on `dev-1`.
- Both arms showed strong majority-action bias toward `move_forward` on the `dev-1` rollout (20/20 `move_forward`). `08-fresh-trained` additionally predicted `done` accurately on the post-goal `dev-1` frame.
- `08-lineage-trained` retained **6/6** on `GENESIS-14` text dev retention after 47 real 1st-person vision exposures.

Both final checkpoints are locked without selection in [GENESIS-21-choices.json](GENESIS-21-choices.json). Proceed to protected evaluation across all four arms.
