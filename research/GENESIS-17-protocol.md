# GENESIS-17 | Learn reusable task-solving heuristics

## Goal and prediction

Continue GENESIS-15 candidate two at fixed capacity. Train across different task structures to recognize the requested outcome, gather missing information, act using evidence, verify success and revise after feedback. These are flexible heuristics. A task may already contain the necessary facts or be complete.

Predict that the continued candidate completes at least 4/6 jobs in an entirely held-out audit world and more than the unchanged GENESIS-15 reference. Audit success-condition recognition must not decline. Audit premature stops may rise by at most one, practice completions may fall by at most two of 18, and GENESIS-15 retention may fall by at most one of six. All conditions must hold.

## Worlds and experience

Practice in equipment lending, kit assembly and unit conversion. Lending requires availability and eligibility in either order. Assembly has ordered dependencies, available parts and a confirmation. Conversion can be answered directly when the rate is provided or after retrieving it. The simulator accepts useful actions in any valid order. The held-out audit world requires reading a row and its changing rule, recording the correct status and acknowledging confirmation. No audit examples enter training, rehearsal, development or selection.

Train on teacher-provided successful steps, explicit success-condition recognition examples, earlier GENESIS-15-style recovery probes and corrections from actual wake rollouts. Goal recognition uses a short multiple-choice question. It measures recognition of an observable outcome, not independent goal formulation. Full rollouts measure whether the model reaches that outcome from the actual initial state.

Three blocks each contain eight updates. Each block uses four guided task steps across the practice worlds, one goal example, one earlier-skill example and two wake corrections. Wake runs up to ten turns and selects the first non-correct decision or the final decision if all were correct. Rehearse one uniformly sampled earlier verified example per update when available. Preserve verified experience across rollback. The planned total is 24 updates and 47 exposures including 23 replays.

## Model and resources

Restore Qwen3.5-0.8B, the GENESIS-06 final MLP and the rank-eight multi-layer LoRA and AdamW state from runs/GENESIS-15/candidate-2.pt. Pin the baseline hash. Use alpha 16, dropout 0.05, learning rate 0.0001, clip 1, seed 4017 and three CPU threads. JEPA remains shelved. Preserve all checkpoints.

Use greedy generation with a 64-token limit, batches of four and batched independent rollouts. Plan for 1.7 times GENESIS-15's cumulative runtime plus 600 seconds, approximately 4,381 seconds. This is an estimate. Cap cumulative wall time at 5,400 seconds and incremental disk at 1 GB. Record actual time, exposure and peak working set. Stop on integrity failure, nonfinite gradients or budget exhaustion.

## Development and protected evaluation

Development uses two fresh jobs per practice world, their success-condition questions and six earlier-skill probes. After each block, accept a candidate when practice completions lose at most one from the last accepted candidate, goal recognition loses at most one from baseline, premature stops rise by at most one and retention loses at most one from baseline. Otherwise restore the last accepted adapter and optimizer. Select the last accepted candidate and preserve all candidates.

After reviewing development and committing choices, compare the selected candidate and unchanged baseline on six fresh jobs per practice world, six held-out audit jobs, goal questions and six fresh retention probes. A completed job requires the environment's confirmed outcome and Done, or the correct direct conversion answer. Record errors, feedback, premature stops, token use and costs. Hold protected traces out of training and selection.

## Interpretation

The held-out world tests bounded transfer after varied practice. It cannot establish open-ended learning or isolate the contribution of individual heuristics. The harness supplies tool feedback and guided corrections. Report those contributions separately from model-selected actions. Research baseline advancement follows the owner's standing direction when the registered prediction and costs support it. Species releases and individual identities remain separate.
