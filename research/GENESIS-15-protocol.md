# GENESIS-15 | Recover from failed tool calls

## Goal and prediction

Continue GENESIS-14 candidate two at fixed capacity. Teach the organism to use rejection feedback and the original request to correct tool arguments, obtain any remaining evidence, place the parcel and stop after confirmation. Keep JEPA shelved.

Predict more completed protected recovery jobs than the unchanged GENESIS-14 reference, at least as many correct next actions, at most one additional premature stop, and at most one lost correct action in each retention set. All conditions must hold. An unchanged candidate cannot pass.

## Parent and resources

Restore Qwen3.5-0.8B, the inherited GENESIS-06 epoch-three final MLP, and the rank-eight multi-layer LoRA and AdamW state from `runs/GENESIS-14/candidate-2.pt`. Pin the parent hash from the GENESIS-14 choices and baseline record. Continue at alpha 16, dropout 0.05, inherited learning rate 0.0001, gradient clipping 1, seed 4015 and three CPU threads. Preserve all ancestors.

Plan for 1.5 times the historical GENESIS-14 cumulative runtime plus 600 seconds of overhead, about 4,624 seconds. This estimate includes room for the development batching comparison. It is unmeasured for GENESIS-15. Cap cumulative runtime at 5,400 seconds and incremental storage at 1 GB. Allow roughly 96 MB for three checkpoints plus evidence. Record actual time, peak working set and storage. Stop on integrity failure, nonfinite gradients, batch parity failure or budget exhaustion.

## Experience

A parcel needs its handling type and the current routing table before placement. Inspect obtains the type, guide obtains the table, and place moves the parcel. Done ends the request after confirmation. Wrong names, topics and bins produce feedback and leave the job pending. A placement without both facts is rejected even if the guess happens to be right.

Ten state families cover incorrect inspection names, repeated incorrect names, an incorrect guide topic, rejected placement, premature placement, failed inspection after a guide, failed guide after inspection, an unknown bin, a clean request and a confirmation. Histories are generated from the simulator and identified as supplied. Feedback does not provide the correct missing argument. The model can read the original request and earlier tool results.

Three training blocks vary items, bins and routing mappings. Each block has six canonical corrections and two wake examples from actual model rollouts of up to eight turns. Select the first non-correct decision for teacher correction, or the final decision if all were correct. Rehearse one uniformly sampled earlier verified example per update when available. Retain verified experience after rollback. The plan has 24 updates and 47 exposures including 23 replays.

## Inference efficiency

Use left-padded greedy inference in batches of four for goal and retention probes. Batch active rollout jobs together at each turn, keeping independent histories, feedback, termination and original job order. Use the same settings for both arms.

Before development training, compare batch two with batch four on eight development states and serial with batched rollouts on two development jobs. Record timings and exact generated responses, outcomes, token counts and prompts. Stop for review if they differ. The comparison measures local throughput; a speed gain is not assumed. Review its timings with the development results before protected evaluation.

## Development and protected comparison

Use ten development goal probes and six probes each for GENESIS-14-style and GENESIS-12-style retention. After each block, continue if goal accuracy loses at most one credit from the last accepted candidate, premature stops rise by at most one from baseline, and each retention set loses at most one credit from baseline. Otherwise restore the last accepted adapter and optimizer. Select the last accepted candidate and preserve all checkpoints.

After development review and committed choices, compare the selected candidate with the unchanged baseline on 30 protected goal states, six fresh probes for each retention interface, and nine rollouts of up to eight turns starting after supplied failures. Count completed recovery jobs, next actions, premature stops, redundant requests, actual repeated errors and costs. Separate supplied failures from mistakes the model makes during a rollout. Keep protected material out of training, rehearsal and selection.

Review the locked results and costs before advancing a research baseline under the owner's standing direction. Species releases and individual identities remain separate. This study measures recovery in the receiving environment. Broad transfer and autonomous curriculum selection remain open.

## Setup status

Implementation and development prompt review are prepared. No GENESIS-15 training, model benchmark or protected evaluation has started. Wait for owner authorization before running either phase.
