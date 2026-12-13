# GENESIS-02 | Instruction training

The [prediction](GENESIS-02-protocol.md) failed. Keep the experimental branch separate. The owner authorized this stage on a fresh branch. The day-zero reference and LIFE training hold remain unchanged.

## Teaching

The [development examples and targets](GENESIS-02-prompts.json) include 32 training prompts per skill, each in 16 matched pairs. The same 160 examples appeared twice. Teacher forcing supervised the one-word answer and end of message. No intermediate demonstration, varied training phrasing within each skill, independent retry or step-by-step feedback. Dated text was an untaught retention check. No protected responses entered training or selection. [Selection record](GENESIS-02-choices.json) identifies both receipts and the second epoch used for evaluation.

## Outcome

Across the five trained skills, the parent and branch respectively achieved 25 and 23 semantic successes, 17 and 36 strict single-word outputs, and 11 and 21 joint successes out of 40. Semantic pairs declined from 7 to 6 out of 20. Joint pairs increased from 1 to 6. Format rejects punctuation. Meaning uses a bounded regex for short affirmative answers, which can miss valid prose. No claim of full semantic understanding.

On familiar wording semantic answers improved from 12 to 14 of 20. With unseen phrasing they declined from 13 to 9 of 20. Each subset also used different nouns, so this does not isolate wording. Semantic pairs per skill out of four went from 1 to 1 for first/last instruction, 4 to 4 for current color, 1 to 0 for relevance, 1 to 1 for unknown detection, and 0 to 0 for mapping. Dated pairs improved from 0 to 2 of 4. The trained branch answered bread on both sides of a cake/bread rule reversal. A stronger curriculum should vary templates and label order independently, include worked demonstrations and test intermediate steps. Preserve ordinary records separately from protected evaluations.

## Verification

CPU SmolLM2-360M-Instruct, 361,821,120 total parameters, 9,832,320 in the final block trained. Seed 3202. Two passes, 20 AdamW updates per pass, batch eight. 17,502 unpadded training tokens including 748 supervised answer and EOS positions. Training took 51.63 and 50.17 seconds. Development generation 2,249 tokens. Protected parent and branch generation processed 2,655 and 2,617 tokens respectively. Local runs/GENESIS-02 files 78,870,064 bytes excluding runner logs and archive. Restore the immutable founder then load the selected state into model.model.layers[-1] only after verifying the SHA in the selection record. Both checkpoints remain local.

202 tests passed. Development 20261213-062020-468564, evaluation 20261213-062333-991457, archive verification 20261213-062511-395692. [Evidence](GENESIS-02.json) includes raw outputs and training losses. Verification replays scoring and decoding, without a second fit.
