# GENESIS-21 | Embodied 1st-person 3D vision in EvoRoom

## Question and rationale

Can native float32 multimodal **Qwen3.5-0.8B** (`Qwen3_5ForConditionalGeneration`, **852,985,920 total params**: `752,393,024` text + `100,592,896` frozen ViT vision encoder) learn to act inside **EvoRoom v0** from real `224×224` first-person RGB frames (49 visual tokens per turn)? And under matched CPU conditions, how do a **fresh stock** initialization and the **`GENESIS-15` continued lineage** compare on held-out rooms and prior text-tool retention?

GENESIS-20 confirmed that native float32 + 72-projection text LoRA eliminated the `GENESIS-19R2` floor and that prior EvoMind training does not block learning new interfaces. EvoRoom v0 confirmed live 1st-person CPU sight at ~2.1 s/frame. This study connects EvoMind directly to embodied visual decision-making.

## Arms and controls

Compare four matched arms on CPU (strictly no CUDA/NVIDIA GPU, 3 threads, native float32 loaded from BF16, **frozen ViT**, rank-8 LoRA on all 24 text MLPs = 72 projections / `2,654,208` trainable parameters):

1. `08-fresh-stock`: official multimodal Qwen3.5-0.8B, frozen (0 trainable).
2. `08-fresh-trained`: official Qwen3.5-0.8B + fresh 72-proj text LoRA, fresh AdamW.
3. `08-lineage-base`: `GENESIS-06` final MLP + frozen `GENESIS-15` candidate-two text LoRA mapped onto `model.language_model.layers`.
4. `08-lineage-trained`: exact same starting point as `08-lineage-base`, optimizer reset to fresh AdamW, identical frames, action order, rehearsal, seed (`4021`), learning rate (`1e-4`), dropout (`0.05`) and gradient clip (`1.0`).

## Prediction and failure criteria

Predict that at least one trained arm improves **protected 1st-person visual action probes** (out of 8) over its own untrained starting point **and** completes at least one full EvoRoom episode (practice or protected, 20-step max).

The prediction fails if neither trained arm improves on protected visual probes or if neither completes any EvoRoom episode. Report practice rooms (`practice-1`, `practice-2`), held-out protected rooms (`protected-1`, `protected-2`), all 16 visual probes, 8 protected probes, and 6 fresh `GENESIS-14` text retention probes (`old14("test")`) regardless of outcome.

This is a single-seed study using deterministic rendered `224×224` EvoRoom frames matching the live browser viewer (`evoroom/render.py`). It tests embodied control on simple rooms; it does not establish open-world robotics generalization or claim superiority across seeds.

## Curriculum and strict split isolation

- **Training (`practice-1..4` only):** 24 frames balanced across every action phase (`turn_left`, `turn_right`, `move_forward`, `pick_up`, `drop`, `press`, `done`) with uniform rehearsal (1 prior frame per update after update 1 = 47 total exposures).
- **Development (`dev-1`):** yellow block → red bin (never trained). Pre- and post-training dev probes + 1 dev rollout recorded before locking checkpoints.
- **Protected evaluation (`protected-1`, `protected-2`):** blue block → yellow bin and shifted green-button room with distractors. Protected frames and replays are never saved into `runs/evoroom-replays/` or used in training/selection.
- **Observer replays:** `practice-1`, `practice-2` and `dev-1` rollouts from trained arms are saved to `runs/evoroom-replays/` so the user can watch them live in `http://127.0.0.1:8765/`.

## Resources and safety

- CPU only (`torch.set_num_threads(3)`). Do not use CUDA/NVIDIA GPU.
- Cumulative AutoResearch runtime cap: 3,600 seconds (60 minutes).
- Peak working-set guard: 10.5 GiB.
- Incremental study storage limit: 1 GB.
- Preserve `GENESIS-15`, `GENESIS-06`, all historical checkpoints, species releases and individual identities.
