# GENESIS-19R2 | CPU-efficient matched heuristic study

## Question and prediction

Test the official Qwen3.5-2B before and after a short heuristic curriculum. Compare fresh and continued 0.8B learning under the same curriculum. Predict that trained 2B completes at least three of four held-out review jobs and more than the matched stock 2B.

The GENESIS-19R1 attempt stopped during loading and packing at a measured 8.79 GiB peak, above its 8 GiB guard. No training or protected evaluation ran. The revised guard is 9.5 GiB, with 9.18 GiB available system memory measured after the attempt. The original GENESIS-19 attempt stopped during the first full-layer update after more than 13 minutes. No checkpoint or protected result was produced. This revision keeps the same tasks and evaluation design while reducing training cost. Its resource ledger carries both earlier attempts forward.

## Arms and controls

Compare stock 2B and trained 2B with identical dynamically quantized CPU backbones. Compare stock 0.8B, freshly trained 0.8B, frozen GENESIS-15 and GENESIS-15 continued with the same curriculum. The inherited lineage includes the GENESIS-06 MLP and GENESIS-15 multi-layer adapter. Reset the optimizer for each new training run. A seventh arm evaluates native BF16 2B without any EvoMind training or quantization.

Pack frozen linear layers with PyTorch dynamic int8 on oneDNN. Keep the final MLP and tied output embedding in float32. Train rank-eight LoRA on the final text MLP only. In the continued arm, retain and freeze earlier LoRA layers. All matched arms use the same quantization scheme. The native 2B reference estimates the practical effect of the CPU approximation.

## Experience and evaluation

Use the GENESIS-19 routing, stock and conversion curriculum. It includes available facts, missing evidence, rejected actions, confirmed results and honest partial reports. The review world is held out. Train 21 updates and 41 exposures with uniform rehearsal, seed 4019, learning rate 0.0001, alpha 16, dropout 0.05 and clipping at 1. Keep the final checkpoint for each trained arm.

Evaluate one fresh job in each practice world and four held-out review jobs, plus supplied-state action probes. Limit episodes to seven turns and 16 generated tokens per action. Count complete records and supported partial results, errors, premature stops and costs. Keep protected traces out of training and selection.

The 0.8B comparison measures each starting point before and after the same new curriculum. Different prior histories remain bundled together. Model size comparisons also include differences in pretraining and architecture. The native 2B arm is a reference for quantization effects. This small single-seed study cannot establish general transfer.

## Resources

Use the pinned official checkpoint in the [model manifest](GENESIS-19-model.json). The downloaded files occupy 4,571,274,023 bytes. Allow 7,200 cumulative AutoResearch seconds, including the original attempt, 1 GB incremental study storage and 9.5 GiB peak process working set. Use three CPU threads and temporary sleep inhibition. Stop on integrity failure, nonfinite gradients, memory or budget exhaustion. Preserve all checkpoints and keep the official research baseline unchanged for this comparison.
