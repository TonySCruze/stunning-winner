# GENESIS-19 | Model size and training history

## Question

Does a short heuristic curriculum improve the official Qwen3.5-2B checkpoint on fresh tasks? Does the existing 0.8B training history change its response to the same curriculum?

Compare six arms. The 2B stock and trained arms share the official post-trained Qwen3.5-2B. The 0.8B stock and freshly trained arms start from the official Qwen3.5-0.8B. The 0.8B lineage and continued arms start from GENESIS-15 candidate two, including the inherited GENESIS-06 MLP. Reset the optimizer for each trained arm. Preserve all original checkpoints and identities.

## Prediction

The trained 2B will complete at least three of four held-out review jobs and more than stock 2B. Report all six arms regardless of the prediction. For the 0.8B comparison, report the change from each starting point and compare those changes. This is a small single-seed study of the chosen curriculum and task interface.

## Curriculum

Teach the [refined heuristics](task-judgment-heuristics.md) through routing, stock checking and direct conversion. The model selects one short action at a time. It can request evidence, record a supported result, finish after confirmation, or identify an unavailable source. Supplied examples include known facts, missing facts, confirmed outcomes, failed actions and partial delivery. The held-out review world is excluded from training and development.

Use 21 supervised updates with one uniformly sampled earlier example per update after the first. This gives 41 exposures. Use seed 4019, rank-eight LoRA on all text MLP projections, alpha 16, dropout 0.05, AdamW at 0.0001 and gradient clipping at 1. Train the same examples in the same order for all three trained arms. Keep the final checkpoint without selecting from test outcomes.

Use a BF16 frozen backbone and float32 adapters on CPU with three threads. Enable gradient checkpointing during fitting. Previous GENESIS-15 studies used float32, so the lineage is re-evaluated under this study's precision. Equal LoRA rank does not equalize parameter count across model sizes. Record actual counts, time and memory.

## Evaluation

Use one fresh job in each practice world and four in the held-out review world. Allow seven turns per job and 16 generated tokens per action. Evaluate full episodes and supplied-state next-action probes separately. Count supported full results and honest partial results after checking an unavailable source. Record errors, premature stops, completion and costs. Keep protected traces out of training and selection.

This study measures structured decisions. It does not establish free-form reflection or broad autonomous learning. Differences between 2B and 0.8B include pretraining and architecture. Differences between the 0.8B fresh and lineage arms include all prior training history. The matched curriculum helps assess how each responds to further training.

## Resources

Pin the official [Qwen3.5-2B](https://huggingface.co/Qwen/Qwen3.5-2B) revision in the model manifest and verify its hashes. The downloaded files total 4,571,274,023 bytes. Keep them under models/Qwen3.5-2B. Allow up to 7,200 seconds cumulative AutoResearch runtime, 1 GB incremental study storage and 8 GiB peak process working set. Stop for integrity errors, nonfinite gradients, memory or runtime exhaustion. Use a temporary Windows keep-awake request during the study and release after archiving. No automatic baseline or species change.
