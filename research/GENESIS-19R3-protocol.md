# GENESIS-19R3 | Native 2B adapter transfer

## Question

Does the fixed GENESIS-19R2 2B adapter improve behavior when applied to the native BF16 Qwen3.5-2B backbone? The adapter was trained on a dynamically quantized backbone. The matched quantized comparison scored 0/13 probes for both arms, while native stock scored 6/13. This makes native adapter evaluation relevant to the owner's requested comparison.

## Design

Apply the already-selected final-MLP adapter from GENESIS-19R2 to the pinned native BF16 backbone. Perform inference only. Compare against the archived native stock reference from GENESIS-19R2 on the identical seven jobs and 13 probes. Use the same prompts, generation limits, scoring and seeds. No training, checkpoint selection or prompt changes are permitted.

Predict at least three of four held-out review completions and more than the native reference. Report full episodes, probes, errors, premature stops and costs even if the prediction fails.

The evaluation data were already viewed in GENESIS-19R2. This is an exploratory paired diagnostic using a checkpoint fixed before those outcomes. It is not a new protected confirmation. Keep traces out of training.

## Resources

Carry the cumulative GENESIS-19R2 ledger into the 7,200-second limit. The native reference took about 1,635 seconds. Allow 20 percent extra and 120 seconds overhead, giving an estimated cumulative 6,494 seconds. Retain the 9.5 GiB process working-set guard and 1 GB incremental study storage cap. Use three CPU threads and temporary sleep inhibition. Preserve the existing baseline and all checkpoints.
