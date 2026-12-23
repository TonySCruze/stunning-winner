# GENESIS-13 | Learn a routing rule and use feedback

## Goal and prediction

Continue the GENESIS-12 language-only adapter and optimizer at fixed capacity. JEPA remains shelved. Compare the continued candidate with the unchanged GENESIS-12 baseline. Predict more completed protected jobs in six turns, at least as many correct next actions, no more than one additional premature stop, and at most one lost retention credit. Fail the prediction if any condition is missed. No species promotion is authorized.

## Environment and experience

A receiving job has a parcel handling type and a current routing table. The request may provide either, both or neither. Inspect reads the type, guide reads the routing table, and place moves the parcel to a bin. A rejected placement leaves it here. Done ends the request. Either information source is valid when both are missing. Repeated requests for known information count as redundant.

Three training blocks vary items, bins and type-to-bin mappings. Eight canonical state families cover visible and missing information, inspected and guided histories, rejection and confirmation. Use six canonical examples and two verified wake examples per block. Wake runs two jobs for up to six turns. Select the first non-correct action state for correction, or the last state if all were correct. The teacher supplies a valid next action. Record the model's actual actions and feedback.

Each block has eight updates. Rehearse one uniformly sampled earlier verified example per update when available. Keep verified experience even if a candidate is rolled back. Continue the same rank-eight LoRA adapter and AdamW state from GENESIS-12 language-2, with seed 4013, learning rate inherited at 0.0001, clip 1 and three CPU threads. The frozen backbone and all historical checkpoints remain intact.

## Development and protected evaluation

Compare each candidate on eight development goal probes and six GENESIS-12-style retention probes. Continue if goal accuracy loses at most one credit from the last accepted candidate, premature stops rise by at most one from the baseline, and retention loses at most one from baseline. Otherwise restore the last accepted adapter and optimizer. Keep all candidates and costs.

After review and committed choices, test the final accepted candidate and unchanged baseline on 24 fresh state probes and nine six-turn rollouts. Report each scenario, block, useful information requests, redundant requests, mistakes, stops, completion and retention on six fresh older-style probes. Protected material stays outside training and selection. The simulator checks effects. Supplied histories are identified, and actual wake actions are logged separately.

## Resource limits

The synthetic pilot measures one backward pass and a two-item generation batch without an optimizer step. Estimate 47 training exposures at twice pilot cost, 260 individual generation calls at the pilot batch time, 600 seconds for other work and 90 seconds for the pilot. Cap cumulative wall time at 5,400 seconds and incremental disk at 1 GB, excluding shared model files. Stop on nonfinite gradients, invalid data, integrity failure or budget exhaustion. Preserve evidence. One seed and related simulated tasks limit generalization.
