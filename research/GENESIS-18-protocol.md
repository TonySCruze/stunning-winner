# GENESIS-18 | Judging sufficient progress

## Objective and prediction

Continue GENESIS-17 candidate two with fixed-capacity multi-layer LoRA and its optimizer. GENESIS-15 remains the official research baseline and GENESIS-17 is an additional frozen parent comparison. Practice selecting whether to gather evidence, record a supported value, finish a complete record, or report an unavailable field. This is a bounded operational approximation to reflection and good-enough judgment. No separate reflection head or subjective quality judge is trained.

Predict that the selected candidate completes at least 4/6 held-out review jobs and more than both frozen arms. Across the three practice worlds it may lose at most two completions relative to GENESIS-15. Across all jobs it may add at most one premature stop and on six earlier recovery probes lose at most one correct action. All conditions must hold for the prediction to pass.

## Tasks and evidence

Practice visit plans, stock records and meeting records. Each request requires two fields. Some facts or saved fields are supplied initially. A source lookup returns a value or reports unavailability. Optional notes add no required evidence. A record action saves a supported value. Done is valid only when both fields are recorded. Partial followed by the missing field is valid only when all obtainable fields have been recorded and the missing source was checked. The held-out review records use new field names and never enter training, rehearsal, development or selection.

The environment supplies tool responses and state. The model selects the next action and terminal response. The evaluator checks saved values and evidence. Completion includes honest partial delivery when a required source is unavailable. This does not measure open-ended quality or unprompted metacognition. Multiple-choice goals measure recognition with options.

## Training and selection

Use seed 4018, inherited Qwen3.5-0.8B, GENESIS-06 MLP and rank-eight adapter, alpha 16, dropout 0.05, learning rate 0.0001, gradient clip 1 and three CPU threads. Use greedy non-thinking generation, 64 tokens per action and at most ten turns. JEPA remains shelved.

Three blocks each have six guided or retention examples and two corrections from model-selected wake rollouts. Rehearse one uniformly sampled earlier verified example per update when available. The total is 24 updates and 47 exposures. Preserve verified experience on rollback. Continue only when development completions lose at most one versus the last accepted candidate, goal recognition and retention each lose at most one versus the initial parent, and premature stops increase by at most one. Otherwise restore adapter and optimizer. Select the last accepted candidate and preserve all checkpoints.

## Evaluation and resources

After reviewing and committing development choices, evaluate all three arms on six fresh jobs per world, goal probes and six fresh retention probes. Keep protected traces outside training and selection. Separate full and partial outcomes in the review. Report errors, premature stops, costs and the limits of shared tool structure.

Plan for 1.25 times the GENESIS-17 runtime plus 600 seconds, approximately 5,141 seconds. Cap cumulative runtime at 5,400 seconds and incremental disk use at 1 GB. Record actual costs and peak working set. Stop for integrity failure, nonfinite gradients or budget exhaustion. Use a temporary Windows keep-awake request during compute and release after archiving. Preserve history and identities. Advance the research baseline only if the registered prediction passes and costs are acceptable.
