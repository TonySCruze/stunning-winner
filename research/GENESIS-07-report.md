# GENESIS-07 | Lookup overuse after recovery training

The [prediction](GENESIS-07-protocol.md) failed. Retain GENESIS-06 epoch three as the stronger reference. On identical held-out tasks GENESIS-07 finished 13/16 in 35 turns versus 15/16 in 26 for its parent. Efficient pairs fell from five to three of eight. [Action sequences](GENESIS-07.json)

Blank label lookup followed by correct placement rose from two to four of four. After a described rejection first-turn searches rose from two to four, with correct immediate applications rising from one to two of four tasks. Neither branch efficiently solved both assignments for either rejection pair. GENESIS-07 made two wrong placements, repeated a specifically excluded bin once and recovered from neither mistake. The parent recovered twice in three errors and never repeated an explicitly excluded bin.

On visible labels direct placement dropped from four to zero, though all finished. For the four assisted histories the harness supplied a failed action and lookup result. Immediate correct use fell from four to three. The fourth repeated lookup four times. These histories do not measure independent search. No generated turns were truncated.

The coffee failure illustrates the distinction. The request ruled out crimson. Lookup returned plum. The descendant tried crimson then repeated lookup twice. More lookup examples alone risk reinforcing unnecessary calls. Next teach matched decisions across missing, visible and already retrieved assignments from GENESIS-06, with explicit stopping practice and equal loss weight per example. The cause of the regression is unproven. One seed and two parcel groups with wording tied to parcel limit generalization.

## Reproduction

Pinned Qwen3.5-0.8B text with verified GENESIS-06 epoch three. 752,393,024 parameters, final MLP 11,010,048 trainable, CPU float32 three threads, seed 3707. Three passes of 48 supervised lessons, 1,268 target tokens per pass, 36 updates, 264.02 seconds including caching. Lookup examples weighted twice within batch. Evaluation took 188.05 and 257.71 seconds with 11,701 and 16,300 input tokens and 693 and 929 generated tokens respectively. Local run 132,580,997 bytes excluding shared model and runner logs. Preserve all three final MLP files in runs/GENESIS-07 with [hashes](GENESIS-07-choices.json). No promotion.

214 tests passed. AutoResearch development 20261213-132809-400849, evaluation 20261213-133756-781003 and logged replay 20261213-134618-081779. Verification replayed saved actions and checked hashes without refitting.
