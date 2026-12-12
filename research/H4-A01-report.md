# Where Sculpt-1 adapts after a channel change

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

**H4-A01 · December 10, 2026** | [Design](H4-A01-protocol.md) · [All measurements](H4-A01.json) · [Rollback design](H4-A01-rollback.md) · [Rollback measurements](H4-A01-rollback.json)

The strongest recovery came from **updating both ends of the 16-value channel while freezing the rest of the network**. That restored 229 of 240 difficult predictions, versus 235 before disruption, 53 immediately after disruption and 192 after unrestricted adaptation. Only the two-matrix update crossed the prespecified threshold of 90% of intact accuracy.

The result answers two separate questions. The output side learned more effectively in isolation. When everything learned together, the final network relied on changes at both ends. No single component explains adaptation across all conditions.

## What changed

Ten fresh networks learned the fixed-channel task in ten new worlds, seeds 301–310. We then replaced the channel's input and output matrices with a new matched random pair of the same dimensions. This changed the directions used to communicate, while preserving the 16-value width and normalization. Each condition began from the identical disruption within its world.

Every update used 80 steps with 96 trials per step and the same one-bit outcome feedback as I01. There were no single-move trials, destination IDs, teachers or retrieval during training. Feedback still provides indirect endpoint supervision. Every arm saw the same adaptation examples and questions within a world. First actions 5 and 6 never appeared in that role during adaptation. They could still appear second.

The primary test covered 24 cases per world. Each began with one of the two excluded actions and used a pair never presented during pretraining or adaptation. The other 48 withheld cases per world began with an action represented in adaptation. The 240 primary cases are grouped in ten paired worlds. All intervals below use the worlds as the independent units.

## Which components can recover?

Each row names the only weights allowed to change. The last column measures the primary test again after reinserting the intact channel into the adapted model. This removes any channel updates by construction. For the added adjustment layers, the adjustments stay in place.

| Updated component | Trainable | Primary correct | Primary | All 720 unseen | Original channel reinserted |
|---|---:|---:|---:|---:|---:|
| Intact reference | 0 | 235 | 97.9% | 96.9% | 97.9% |
| Changed, no updates | 0 | 53 | 22.1% | 23.9% | 97.9% |
| Location embedding | 6,144 | 54 | 22.5% | 24.4% | 97.9% |
| Shared action embedding | 3,584 | 61 | 25.4% | 26.9% | 97.9% |
| Second-action projection | 262,144 | 77 | 32.1% | 28.6% | 85.0% |
| Shared residual block | 788,736 | 183 | 76.3% | 89.2% | 96.3% |
| Final readout | 6,156 | 112 | 46.7% | 44.4% | 97.1% |
| Channel input, 512 → 16 | 8,192 | 84 | 35.0% | 36.0% | 97.9% |
| Channel output, 16 → 512 | 8,192 | 149 | 62.1% | 75.3% | 97.9% |
| **Both channel matrices** | **16,384** | **229** | **95.4%** | **96.1%** | **97.9%** |
| All weights outside channel | 1,066,764 | 164 | 68.3% | 82.4% | 87.5% |
| All native weights | 1,083,148 | 192 | 80.0% | 89.0% | 89.6% |
| Adjustment before channel | 8,192 | 76 | 31.7% | 32.5% | 97.9% |
| Adjustment after expansion | 8,192 | 134 | 55.8% | 62.2% | 97.9% |
| Both adjustments | 16,384 | 203 | 84.6% | 89.0% | 97.9% |

**Primary comparison.** Updating the output matrix beat updating the input matrix in all ten worlds. The paired difference was +27.1 percentage points (95% interval +20.2 to +34.0). With every native tensor frozen, a rank-eight residual adjustment after expansion also beat an equal-sized adjustment before compression by +24.2 points (+16.5 to +31.8). Both output-side interventions beat zero adaptation. These adjustments isolate the sides of the interface without duplicating the block shared by both stages.

**Selective updates.** The two channel matrices used 1.51% of the native parameters and beat unrestricted adaptation in all ten worlds by a mean 15.4 points (descriptive interval +10.7 to +20.1). The gap to intact performance was −2.5 points (−5.4 to +0.4). This does not establish equivalence. If the replacement channel must stay fixed, both added adjustments gave the highest primary score, 84.6%. Among native weights with an immutable channel, the shared block alone led at 76.3%.

**What the state contained.** The held-out-action centroid probe could decode the intermediate destination from 99.0% of transmitted states after input-only adaptation, yet the network solved only 35.0% of the primary cases. Output-only adaptation made the destination readable to the probe in 79.9% of states and achieved 62.1% primary accuracy. Updating both ends reached 99.3% decoding and 95.4% primary accuracy. A probe can recover information even when the downstream network cannot use it. Probe scores here cover all six actions and use labels only during evaluation.

## Which changes does the unrestricted solution depend on?

We restored one component at a time to its value immediately after disruption. All other updates stayed in place. The uninterrupted all-weights score was 80.0%. The two call-specific tests substitute old weights for just one use of the shared block during offline evaluation. They do not require a second block in the trained model.

| Restored component | Correct / 240 | Change from adapted score |
|---|---:|---:|
| Channel input | 154 | −15.8 points |
| Channel output | 169 | −9.6 points |
| Shared block at both calls | 182 | −4.2 points |
| First block call only | 212 | **+8.3 points** |
| Second block call only | 169 | −9.6 points |
| Final readout | 185 | −2.9 points |
| Second-action projection | 186 | −2.5 points |
| Location embedding | 193 | +0.4 points |
| Action embedding | 193 | +0.4 points |

The input matrix mattered most to this jointly trained solution even though it learned poorly in isolation. These conditional effects can interact and cannot be added. Restoring the first use of the shared block helped (+3.9 to +12.8 points), while restoring the second hurt (−13.3 to −5.9). That pattern suggests competing demands on the shared weights. A rollback can reveal dependence but cannot establish that freezing the first call throughout training would have the same effect.

## Scope and historical follow-up

The disturbance was a replaceable linear channel. Updating it directly is unusually well matched to this problem. Optimizer settings and trial counts were fixed, while compute and trainable sizes differed. The evidence concerns short-term recovery in permutation worlds. It does not establish the best policy for long-term learning or other disruptions.

Next, hold channel width and trial count fixed and compare a protected first block call against shared updates on new worlds. Use a budgeted second-call adjustment. Include a width reduction where simply relearning the original interface is impossible, and evaluate retention after switching back.

## Reproduction

Protocol commit 9bf55ff, adaptation implementation 288dee2 and scoring commit bc06e33. From the repository root run

~~~powershell
python -m unittest discover -s tests -v
python -m adaptation.prepare runs/repeat-A01
python -m adaptation.fit runs/repeat-A01
python -m adaptation.score runs/repeat-A01
python -m adaptation.rollback runs/repeat-A01
~~~

Pretraining used the I01 fitter with explicit new seeds. Its inherited configuration retains the old batch roster, while each checkpoint's explicit seed and the A01 manifest identify the actual worlds. Two CPU workers used two threads each. Summed fit times were 117.7 seconds for pretraining and 112.2 seconds for adaptation, excluding checkpoint writes. Each native model contained 1,083,148 parameters. Both added adjustments together brought the maximum to 1,099,532 including frozen tensors, below 1.1 million.

The 10 parents and 130 child checkpoints in runs/A01 use 260.6 MB locally. Child files store only updated tensors and reference the parent hash. Each fit checked frozen weights for exact equality. The raw results include every split, pre/post decoding, per-group weight changes, file hashes, sizes and timings. All 19 tests passed. Rescoring reproduced every non-timing field in both analyses.
