# GENESIS-20 | Native 0.8B fresh vs. continued lineage

## Question and rationale

Under native float32 CPU precision (matching GENESIS-15, with zero dynamic int8 quantization), does the GENESIS-15 training history help or interfere with learning the GENESIS-19 heuristic curriculum?

GENESIS-19R2 attempted this comparison with dynamic int8 quantization, which collapsed every quantized 0.8B arm to 0/4 review jobs and 0/13 probes (even though native BF16 2B scored 6/13). This study removes the quantization confound on the faster Qwen3.5-0.8B backbone (752,393,024 text parameters) before moving to EvoRoom 3D vision experiments.

## Arms and controls

Compare four matched arms on CPU (strictly no CUDA/GPU, 3 threads, native float32 loaded from pinned BF16 checkpoint):

1. `08-stock`: official Qwen3.5-0.8B (`models/Qwen3.5-0.8B`), frozen, zero EvoMind training.
2. `08-fresh-trained`: official Qwen3.5-0.8B plus fresh rank-8 LoRA on all 24 text MLPs (72 projections), trained with fresh AdamW.
3. `08-lineage`: official Qwen3.5-0.8B with inherited `GENESIS-06` final MLP (`runs/GENESIS-06/epoch3.pt`) and frozen `GENESIS-15` candidate-two adapter (`runs/GENESIS-15/candidate-2.pt`).
4. `08-lineage-trained`: exact same starting point as `08-lineage`, optimizer reset to fresh AdamW, trained with identical examples, order, rehearsal, seed, learning rate, dropout and clipping.

## Prediction and failure criteria

Predict that at least one trained arm improves held-out `review` completions or supplied-state probes relative to its starting point (`08-fresh-trained` > `08-stock`, or `08-lineage-trained` > `08-lineage`), with valid short actions exceeding the 0/13 quantized floor from GENESIS-19R2.

Separately compare the change from starting point for fresh vs. continued training (`Δfresh` vs. `Δlineage`) on:
- Held-out `review` jobs (4 fresh episodes) and practice jobs (1 per trained world: `route`, `stock`, `convert`).
- Supplied-state next-action probes (13 total: 5 practice, 8 held-out review), tracking correct, wrong, premature, redundant, extra and invalid actions.
- Retention on six fresh `GENESIS-14` probes (`old14("test")`), checking whether new learning erodes earlier evidence-gathering behavior.

The prediction fails if neither trained arm improves over its starting point on held-out review completions or probes. Negative and tied outcomes are preserved as valid evidence. This is a single-seed study of one structured curriculum; it does not establish broad autonomy or vision capability.

## Curriculum and training

Reuse the frozen `GENESIS-19` task worlds (`route`, `stock`, `convert` practice; `review` held out), 21 supervised updates with 1 uniformly sampled earlier example per update after the first (41 total exposures), seed `4020`, rank 8, alpha 16, dropout `0.05`, AdamW `lr=1e-4`, gradient clipping `1.0`, `model.eval()` with dropout active only inside LoRA layers (matching `GENESIS-15`). Save the final checkpoint for each trained arm without selecting from test outcomes. Development also records pre-training `08-stock` and `08-lineage` probe behavior to detect formatting floors before evaluation.

## Resources and safety

- CPU only (`torch.set_num_threads(3)`). Do not use CUDA/NVIDIA GPU.
- Cumulative AutoResearch runtime cap: 3,600 seconds (60 minutes).
- Peak working-set guard: 10.5 GiB.
- Incremental study storage limit: 1 GB.
- Preserve `GENESIS-15`, `GENESIS-06`, all prior checkpoints, species releases and individual identities.
- Keep all protected test jobs and traces out of training, rehearsal and selection.
