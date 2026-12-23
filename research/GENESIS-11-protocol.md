# GENESIS-11 | Learning from experience

Status: frozen prospective protocol. This study leaves GENESIS-10 and all earlier checkpoints unchanged. No checkpoint is promoted to a species release.

## Prediction and decision

Adding LLM-JEPA to multi-layer LoRA will improve acquisition on the third block of changed conditions over language-only LoRA. On protected fresh block three, JEPA must complete more jobs than language-only and at least as many as the unchanged reference. Across all protected blocks, JEPA must complete at least language-only minus one job and have at most language-only plus one premature stop. Fail if any condition is missed. Report every arm and block even on failure. One seed cannot establish generality.

## Parent and implementation

Use pinned Qwen3.5-0.8B in CPU float32 with GENESIS-06 epoch three restored into the final MLP. Freeze the inherited model. Add rank 8, alpha 16, dropout 0.05 LoRA to gate, up and down projections of all 24 text blocks. Resolve paths and shapes at runtime. No vocabulary changes. Both arms share identical initialization and continue one adapter each. AdamW at 0.0001, default weight decay, gradient clipping at 1. Use seed 4011 and three CPU threads.

Language loss is mean next-token cross entropy on the verified action and end marker. JEPA adds cosine distance with weight 1 between final-token representations of natural and structured descriptions of the same state. The predictor is the identity with zero predictor tokens. Separate causal passes prevent cross-view attention. Both views receive gradients through the shared encoder. No identifiers or future actions appear in the views. Language loss is identical in both arms. Dropout seeds for language are matched independently of JEPA passes.

Method follows Huang, LeCun and Balestriero, [LLM-JEPA](https://arxiv.org/html/2509.14252v2), section 3.1. This is a small adaptation with separate passes and a bounded simulated environment.

## Experience and controls

Three blocks contain four depot and library jobs each. Each job has pending, known or missing destination, and confirmation states as appropriate. Block three changes names, destinations and routing-slip wording. The harness checks chosen actions and applies effects. The model sees current state and feedback, chooses actions greedily, and can ask for help. Wake traces preserve actual actions, including failures. The verified teacher supplies the two canonical decisions per job for training regardless of wake performance. Thus the comparison measures learning from matched teacher-corrected experience. It does not measure autonomous curriculum selection.

Eight updates per block use one current decision and up to three earlier verified decisions. Before earlier examples exist, use zero, one and two replay slots respectively. Sample distinct earlier decisions with the fixed seed. Both arms use the same schedule and language examples. Average each example's loss within an update. Record exposure, replay, language tokens and extra view tokens. Keep all candidate and optimizer checkpoints.

## Sleep and evaluation

Use six development jobs with disjoint item names. Compare each candidate with the last accepted candidate on the same development jobs. Continue if completions fall by at most one and premature stops rise by at most one. Otherwise restore both adapter and optimizer to the last accepted state. Preserve rejected candidates. This is an internal continuation rule, with no external promotion. Log matched and mismatched cosine similarity and natural-view spread on four fixed development states. Alignment is diagnostic only.

After reviewing development and committing choices, evaluate the accepted state after each block on six fresh protected jobs per block, with cumulative retention checks. The reference is unchanged. No protected trace enters training, replay, acceptance or selection. Score at most five actions per job and twelve generated tokens per action. A job completes only after placement and Done. Count placement, premature stops, repeated rejected actions, help requests, actions per completion, calls and tokens. Distinguish fresh transfer from cumulative performance.

## Resources and stopping

The timing-only synthetic pilots used no protected cases or optimizer steps. Reserve 180 seconds for them. The first inference pilot stopped at newlines and exposed premature empty actions. The second uses end markers only. Estimate training from 90 examples per arm and three times the measured pilot cost per example, plus 1,800 seconds for loading, generation and diagnostics. Allow at most 5,400 seconds cumulative wall time and 1,000,000,000 incremental bytes, including logs, checkpoints and pilot, excluding shared model files. AutoResearch enforces the ceilings. Stop on nonfinite gradients, invalid state pairing, integrity failure or budget exhaustion. Retain failed evidence. No hyperparameter sweep or automatic promotion.

## Limits

The simulated world and teacher supply most structure. One seed and related tasks cannot establish indefinite learning or general real-world transfer. Matched updates do not match compute. Report costs alongside gains and losses, including rejected work.
