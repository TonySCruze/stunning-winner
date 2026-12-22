# GENESIS-11 | Learning from experience with multi-layer LoRA and LLM-JEPA

Status: proposed study plan. Implementation, development and protected evaluation have not started. GENESIS-10 remains a separate study with its own locked protocol and uncommitted work. Preserve its files and results when available.

## Goal

Test whether adding representation prediction to language training helps one fixed-capacity organism learn successive experiences and transfer useful behavior to unfamiliar work. The organism must act in a changing environment, use feedback and recover from mistakes. Selective forgetting is acceptable when it does not prevent useful development. The developers control the initial simulated world, so transfer to new conditions is a first check, not evidence of readiness for arbitrary real environments.

## Short path

Start from the pinned Qwen3.5-0.8B text model with GENESIS-06 epoch three's final MLP restored and verified against [GENESIS-06 choices](GENESIS-06-choices.json). Keep that inherited state frozen. Retain it as the unchanged reference. Preserve GENESIS-10 independently and do not adopt its descendant automatically. Continue the same LoRA adapter across cycles for each trained arm. Do not create an adapter per cycle.

Use LoRA on the existing MLP gate, up and down projections in all 24 text blocks. Resolve and record actual module paths and shapes from the pinned runtime before training. Start at rank 8, alpha 16, dropout 0.05 as proposed settings. Count the actual trainable and total parameters, including any vocabulary changes. This gives updates throughout the network while keeping the first implementation small. Attention and linear attention projections remain frozen in this first study. Broaden targets only in a later study if results justify it. No full fine-tuning is planned on this development machine.

## Comparisons

Use two trained arms and the unchanged reference. Both trained arms start from the same inherited checkpoint and identical LoRA initialization.

1. Multi-layer LoRA with language loss.
2. The same LoRA with language loss plus LLM-JEPA loss.
3. Unchanged reference, evaluated on the same tasks without training.

Match the experience roster, language examples, replay selection, update count, ordering and seed across trained arms. Keep the language loss identical. Record extra JEPA forward passes, tokens, elapsed time and peak memory. This comparison estimates the effect of adding the objective at matched updates. Report cost per gain and avoid claiming compute efficiency without a compute-matched comparison. No full fine-tuning or separate world model arm is required.

## Training signal

Use the [LLM-JEPA paper](https://arxiv.org/html/2509.14252v2) as the starting method. Combine next-token cross entropy on verified responses with a weighted distance between a predicted representation of one view and the encoded other view. Reuse the LLM as encoder and predictor. Start with the last token representation and cosine distance, using the paper's zero-token predictor option. Start with weight 1 as a proposed development setting. Record gradient flow and the target-gradient convention used. Keep views independent during encoding through separate passes or a verified attention mask. Avoid custom attention masking in the first implementation if separate passes fit the budget.

Pair views of the same verified situation. For example, a natural description of a pending parcel and a structured record of that same pending state can form a pair. A completed parcel must remain distinct. Include different entities, wording and outcomes, with matched pending and confirmed cases. Record source, time and action. Do not pair a prediction with an actual future outcome as equivalent views. Transition prediction would require a separate objective.

Check that embeddings distinguish different states and that alignment is not achieved by collapse or by copying shared identifiers. Inspect a small fixed development sample and compare mismatched pairs. Alignment alone does not establish learning. Language output and task completion remain the primary evidence.

## Cycles

1. Wake collects observations, chosen actions, tool results, feedback and outcomes. Preserve failures and distinguish supplied history from actions chosen by the organism.
2. Dream selects verified experiences and a bounded sample of useful earlier experience. Train the continuing adapter on language responses and, in the JEPA arm, paired views. Use the same replay schedule in both arms.
3. Sleep evaluates the candidate on development checks, records gains and losses, and saves a recoverable checkpoint. Continue from the accepted candidate under the same rule in both arms. Keep rejected candidates and their costs. A candidate that fails the agreed useful-behavior limits is not promoted.
4. Wake again with the accepted adapter. Introduce new work and changed conditions. Keep protected evaluation separate from ordinary experience, replay and selection.

## Scope and evaluation

Begin with three successive blocks using the existing depot and library mechanics. Include pending, rejected and confirmed cases and a later block with changed names, destinations or rules. Teach through ordinary experience and feedback. Hold out combinations and a new wording or workflow for protected evaluation. The harness checks actions and applies effects. Track which decisions the model made independently and which were supplied.

Measure completed jobs, premature stops, repeated rejected actions, help requests and actions per completed job. Report each block and setting separately. Track useful earlier skills, losses and recovery after changed rules. Include fresh combinations to test transfer. Count training exposures, runtime, storage and inference calls. Do not veto gains for losses of unrelated pretrained trivia.

Use one seed for the first comparison. Start with eight updates per block, one current example and up to three verified earlier examples per update. Record how replay slots are filled before earlier examples exist. Start with AdamW at 1e-4 for LoRA and gradient clipping at 1. These are proposed settings for development, not validated settings. Use a short timed pilot to estimate the complete run. Cap the first study at 90 minutes of CPU wall time and 1 GB of incremental study disk, excluding shared model files. Include both arms, evaluation and pilot in the cap. If the estimate exceeds it, reduce the roster and updates equally before freezing the study. Avoid a hyperparameter sweep.

Before development, freeze exact rosters, seed, update schedule, replay allocation, acceptance limits, resource ceiling and stopping rule. Use development cases to verify formatting, paired views, gradient flow and scoring. Stop on nonfinite training, invalid pairing or budget exhaustion and preserve the evidence. Freeze choices before protected evaluation. Protected traces cannot guide retries or training.

The main question is whether the JEPA arm improves later acquisition or transfer while retaining enough useful behavior to continue. Report partial gains and regressions even if the prediction fails. If the result is promising, replicate with fresh worlds and seeds before expanding responsibility or claiming long-term benefit. If it is inconclusive, inspect task outcomes and cost before deciding whether to continue. Avoid a broad architecture search.

## Boundaries

This is a proposed plan, not a frozen AutoResearch protocol or an authorization to run training. Implement and register the study only when proceeding with execution. Preserve historical studies, checkpoints and original verdicts. The experiment cannot establish indefinite learning, freed neural capacity or autonomous curriculum selection.
