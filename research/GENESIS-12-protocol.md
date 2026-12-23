# GENESIS-12 | Select the next action from task evidence

## Question and prediction

Can multi-layer LoRA with LLM-JEPA improve action selection from the actual tool state? Compare language-only LoRA, language plus JEPA, and unchanged GENESIS-06 epoch three. Start from 06 because 09 improved prompted acknowledgements while completing only 8/16 sorting jobs and producing 21 premature Done responses. GENESIS-10 was configured and never run. Preserve all branches and promote nothing.

Predict that JEPA gets more protected next actions correct than language-only, at least as many as the reference, no more premature stops than language-only, and at least as many completed rollout jobs. Fail if any condition is missed.

## State and action

Use native Qwen tool calls for depot and library requests. Match visible labels, missing labels, rejected placements, retrieved destinations, confirmed placements and an earlier confirmation for another item. Tool histories are executed by the harness and marked as supplied. The model chooses the next action independently. A lookup confirms a destination without placing the item. Only a confirmed placement of the requested item warrants Done. No status field is supplied.

Each development and protected item appears in all six conditions. Protected names, destination combinations and dispatch wording are held out. Score exact valid tool name and argument or Done. Report premature Done and extra actions after confirmation separately. Six protected rollouts, one per setting and block, allow four turns of 64 tokens. The harness applies tool effects and never executes extra actions after confirmation.

## Training

Use the pinned Qwen3.5-0.8B and verified GENESIS-06 epoch-three MLP. Freeze the backbone. Add rank 8, alpha 16, dropout 0.05 LoRA to gate, up and down projections of all 24 text blocks. Both arms share initial weights, seed 4012, language examples, replay order and language dropout seeds. CPU float32, three threads, AdamW 0.0001 and gradient clip 1.

Three blocks of six updates use matched state examples, alternating which setting supplies the completion group. Each update uses one current state and one earlier verified state when available. The first update has no replay. The teacher supplies canonical actions even when the independent wake choice differs. Preserve the wake choices and feedback. Each arm continues one adapter and optimizer.

Language loss is mean cross entropy on the native answer and end marker. JEPA adds weight-one cosine distance between independently encoded natural and structured descriptions of the observed state. Use the last token, identity predictor and gradients on both views. Views contain no next-action label. Compare matched and mismatched cosine and spread on six fixed development states. Geometry is diagnostic only.

## Continuation and evaluation

Evaluate each candidate on 12 development probes. Continue if correct actions fall by at most one and premature or extra actions each rise by at most one versus the last accepted candidate. Otherwise restore both adapter and optimizer. Keep all checkpoints and costs. Review development and commit choices before protected evaluation. No tuning on protected data.

Evaluate the final accepted states on 36 protected probes and six rollouts per arm. Report results by state, setting and block as well as totals. Keep protected traces out of training, replay and selection. One seed and simulated tasks limit inference.

## Budget

The synthetic timing pilot used no optimizer steps or protected cases. Estimate 35 examples per arm at twice measured training cost, plus 2,700 seconds for loading, generation and diagnostics and 90 seconds for the pilot. Cap cumulative CPU wall time at 5,400 seconds and incremental storage at 1 GB excluding shared model files. Stop on nonfinite gradients, invalid pairing, integrity failure or budget exhaustion. Preserve evidence.
