# H4-P05 | Does the adapted route learn the changed answers it practices?

December 10, 2026 · Prospective AutoResearch v0.1 protocol · Scientific lead GPT-6.2 Astra High

[H4-P04](H4-P04-report.md) found few correct changes on withheld compositions. That score alone cannot distinguish weak learning during practice from poor transfer. **Prediction:** after the same short adaptation, the route answers at least half of conflicting practice cases correctly, improves on freezing there and gains more there than on withheld compositions. This tests a gap in performance. Success on practice cases alone can reflect memorization.

## Fixed task and arms

Use only the full-channel ID change from [P04](H4-P04-protocol.md). Draw changes with the unchanged P03 generator. Swap two pairs of observed start names and exchange the outputs for three pairs of inputs to each of actions 1 and 2. Keep destination names fixed. The software simulator supplies binary feedback, and an external cue selects the route. No exact destination, teacher, retrieval or test feedback enters optimization.

Start each fit from an immutable I01 fixed-channel parent. The **adapted** route updates only copies of the location embedding, shared action embedding and biased readout, totaling 15,884 trainable scalars and 1,099,032 resident neural scalars. The **freeze** comparator is the same unmodified parent with 1,083,148 scalars and no updates. The ceiling is 1,100,000 per model. Return the adapted model to its original route without retraining or reloading. Require exact agreement with frozen predictions on every row and unchanged original weights. This is an integrity check on engineering, not evidence of independent neural retention.

## Three evaluation sets

Use all twelve observed starts for every listed pair. Pretraining draws only ordered pairs whose two actions do not sum to seven. Use the same changed fit for all three sets in each test world.

- **Acquisition** covers the 240 pretraining-eligible triples with first action 1–4 and action sum different from seven. This is the full adaptation pool, including any unsampled rows. Count distinct triples actually drawn. These scores diagnose in-sample fit and cannot certify acquisition of a general rule.
- **Familiar** covers the 24 triples for (5,1) and (6,2). The original parent could practice them. Adaptation never sees either pair.
- **Novel** covers the 24 triples for (5,2) and (6,1). Neither pretraining nor adaptation sees either pair.

The latter sets match the marginal counts of both actions and the observed starts. Their difference probes additional difficulty on withheld combinations. Acquisition also differs in action mix and exposure to feedback. A gap from acquisition to novel alone cannot identify a causal effect of withholding a pair.

## Development and lock

Reuse saved P04 parents 601–610 for development only. Check them against archived hashes. Train fresh test parents 701–710 using the unchanged I01 fixed recipe of 480 steps of 128. Preparing test parents before the lock is allowed. No test adaptation, outcome review or conflict inspection before the lock.

Use the unchanged P03 ID trial stream seeded with 190000 plus the world number. Draw 40 batches of 64 with replacement from the acquisition pool. Each answer indicates membership in a random six-destination group. Use P04 AdamW with gradient norm clipping at one. On development worlds fit learning rates 0.001 and 0.01 independently on identical trials. Score only acquisition and select the higher equal-world mean changed accuracy on all 240 rows, breaking ties toward 0.001. Review and commit the choice and refit the decision before test. Fit one chosen rate per test world.

## Scoring and rejection rule

Align the original and changed answers by identical **observed** start and action pair, inverting the start permutation to compute the changed destination. A conflict occurs when the correct destinations differ. Use an independent matrix oracle and check against direct simulation. For each set and world record conflict counts, changed accuracy on conflicts, changed accuracy on all rows and original accuracy on return. Compute conflict gain as adapted minus frozen changed accuracy on conflicts. Use no penalty. Weight worlds equally regardless of conflict count.

Require all three conditions for success.

1. Mean adapted changed accuracy on acquisition conflicts is at least 50%, a practical threshold carried forward from the prior study's scale.
2. The lower endpoint of the paired two-sided 95% Student t interval for acquisition conflict gain exceeds zero.
3. The lower endpoint of the same interval for acquisition conflict gain minus novel conflict gain exceeds zero.

Use ten world values and nine degrees of freedom for each interval, with the sample standard deviation divided by the square root of ten as standard error. Report familiar and novel gains and the acquisition minus familiar and familiar minus novel gain intervals as descriptive diagnostics. They cannot rescue a failed prediction. A small or uncertain gain does not establish zero transfer. Check overall accuracy for costs on unchanged cases.

## Stopping and record

Use runs/P05, CPU only, at most two workers with two threads each. Stop at the fixed roster. If any test set in any world has zero conflicts, stop as inconclusive without replacement. Stop on integrity failure and retain failures. Audit splits, parent hashes, counts and predictions, and replay the fits. Record every seed, capacity, timings and external storage. Keep source checkpoints and logs. Reject the joint prediction if any scientific gate fails. No promotion, additional fitting or post-test tuning. Scientific revisions require a new ID.
