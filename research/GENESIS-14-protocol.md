# GENESIS-14 | Acquire both sources before acting

## Goal and prediction

Continue GENESIS-13 candidate two at fixed model capacity. Teach the organism to notice when either the parcel handling type or the current routing guide is still missing, obtain the remaining evidence, place the parcel using both, and stop after confirmation. JEPA remains shelved.

Compare against the unchanged GENESIS-13 baseline. Predict more completed protected jobs, at least as many correct next actions, at most one additional premature stop, and at most one lost correct action in each earlier retention set. All conditions must hold for the prediction to pass. An unchanged baseline cannot pass.

## Parent and resources

Use Qwen3.5-0.8B, the inherited GENESIS-06 epoch-three final MLP, and the adapter and AdamW state in `runs/GENESIS-13/candidate-2.pt`. The baseline record pins the SHA-256. Continue the existing rank-eight, alpha-16, dropout-0.05 LoRA on the 72 MLP projections across 24 layers. Use seed 4014, the inherited learning rate of 0.0001, gradient clipping at 1 and three CPU threads. Preserve all ancestor checkpoints.

The initial estimate is twice the GENESIS-13 cumulative runtime plus 600 seconds for other work. Its historical ledger recorded 2,144.64 seconds, giving an estimated 4,889.29 seconds. This is a planning estimate. No GENESIS-14 pilot has been run. Cap cumulative wall time at 5,400 seconds and incremental storage at 1 GB. Allow approximately 96 MB for three checkpoints plus logs and evidence. GENESIS-13 development reached about 8.75 GB peak working set. Record actual time, disk and peak working set when authorized.

## Experience

A request can supply both facts, one fact or neither. Inspect reads the handling type, guide returns the current type-to-bin mapping, and place moves the parcel when both facts are known. A rejected placement leaves the parcel pending. A lucky guess without both sources is rejected. Done before confirmation is a premature stop. Repeated information requests are redundant. Either source may be requested first when both are missing.

Three training blocks use different items and bins and vary the mapping. Each block contains ten state families covering visible evidence, each missing source, both missing sources, supplied inspection and guide histories in both orders, rejection and confirmation. Six canonical examples emphasize the supplied partial and combined histories, rejection and confirmation. Two wake jobs per block run for up to eight turns. Use the first non-correct decision for a teacher correction, or the final decision when all were correct. The harness supplies feedback and the teacher provides a valid action. Record the model's actual actions and corrections separately.

Each block has eight updates. Rehearse one uniformly sampled earlier verified example per update when available. Keep verified experience after rollback. There are 24 primary examples and 23 replay exposures across the three blocks.

## Development and protected comparison

Use ten development goal probes and six probes each for GENESIS-13 and GENESIS-12 retention. After each block, accept a candidate for continued learning when goal accuracy loses at most one credit from the last accepted candidate, premature stops rise by at most one from the baseline, and each retention set loses at most one credit from baseline. Otherwise restore the last accepted adapter and optimizer. Keep every candidate and its evidence. Select the last accepted candidate for the locked comparison.

After development review and committed choices, compare the selected candidate and unchanged baseline on 30 protected goal probes, six GENESIS-13 retention probes, six GENESIS-12 retention probes and nine protected rollouts of up to eight turns. The rollouts include fresh starts and supplied partial histories. Record correct actions, premature stops, redundant requests, mistakes, completion, scenario results, token counts and time. Protected examples do not enter training or selection.

## Review and stopping

Use AutoResearch development, review the development evidence and commit the choices before protected evaluation. Stop on integrity failure, nonfinite gradients or budget exhaustion. Preserve partial evidence and historical checkpoints. Review actual costs and the scientific verdict before advancing a research baseline under the owner's standing direction. Species releases and individual identities remain separate.

This is a bounded study of evidence gathering in a simulated receiving world. Broad transfer and autonomous curriculum selection remain future questions.

## Setup status

Implementation and development prompt review are prepared. No GENESIS-14 training, model testing or protected evaluation has started. Wait for owner authorization before running either phase.
