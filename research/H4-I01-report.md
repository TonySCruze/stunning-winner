# Sculpt-1 learns to use a narrow channel

**H4-I01 and exploratory H4-I02 · December 10, 2026**

Sculpt-1 isolated a useful signal for the intermediate location when forced to communicate through 16 numbers. It did so without receiving intermediate locations or a label-derived filter. The strongest evidence favors learning in the network around the channel. Training the channel's own weights showed no clear advantage over leaving them fixed.

[Main protocol](H4-I01-protocol.md) · [Measurements](H4-I01.json) · [Supplementary controls](H4-I01-control.md) · [Control data](H4-I01-control.json) · [Replacement design](H4-I02-protocol.md) · [Replacement data](H4-I02.json)

## What the learner could see

For each trial the network predicted a distribution over twelve endpoints from a start and two actions. The environment answered one question about the outcome. Did it fall in a randomly selected group of six? Training rewarded probability on the compatible half. Only the loss received the group and bit. No identity action, single-move trial, intermediate or final destination ID, external memory, teacher, or evaluation probe was passed to the learner. The simulator knew the transitions. The evaluation used exact labels only after training.

This was **indirect endpoint supervision**. Intersecting the compatible sets offline uniquely identified 3,513 of 3,600 trained endpoints by step 30 and all of them by step 120. This information audit used a table unavailable to the learner. The trial does not demonstrate learning without feedback. The 16-value constraint and action timing were also engineered.

## Behavioral result

Ten new worlds, 201–210, each had 360 trained inputs and 72 withheld inputs covering six unseen ordered pairs. All four arms saw identical starts, actions, questions and feedback within a world. The two narrow arms projected 512 values to 16 and back with no bypass. Their initial matrices were identical. All arms except unchanged staged normalized the transmitted vector to the same length.

| Arm | Trainable / total parameters | Seen | Unseen | Mean fit |
|---|---:|---:|---:|---:|
| Staged | 1,066,764 / 1,066,764 | 87.0% | 418/720 · 58.1% | 12.01 s |
| Normalize only | 1,066,764 / 1,066,764 | 93.1% | 601/720 · 83.5% | 12.24 s |
| Fixed random filter | 1,066,764 / 1,083,148 | 97.6% | 695/720 · 96.5% | 12.20 s |
| Trainable filter | 1,083,148 / 1,083,148 | 96.0% | 680/720 · 94.4% | 12.53 s |

The learned arm gained 36.4 percentage points over staged (paired 95% interval 26.3 to 46.5) and 11.0 over normalization alone (7.0 to 14.9). Against fixed projection the estimate was −2.1 points (−5.2 to +1.1). Neither superiority nor equivalence was established. Intervals use ten paired worlds, not 720 independent observations. Staged also struggled on seen cases, so its deficit includes acquisition. Single-move accuracy was only 15.6% in the learned arm. Identity continuations were never trained. Training duration, feedback and worlds changed from R01, so use concurrent controls for comparisons.

## What passed through the filter?

Each probe derived destination patterns from five first actions and decoded the sixth. The action probe instead held out one destination. Both operated on frozen activations and could not affect normal predictions.

| Learned arm diagnostic | Before filter | After filter |
|---|---:|---:|
| Intermediate location decoded | 97.5% | 98.3% |
| First action decoded | 94.9% | 21.8% |
| Variance explained by destination groups | 57.3% | 88.2% |

The signal became more concentrated. The first action became harder for this probe to recover (chance 16.7%). That does not establish erasure. The destination decoding gain was only 0.83 points (−0.23 to +1.90), consistent with a ceiling. The variance share rose 30.9 points (29.0 to 32.7). The fixed arm also concentrated the signal, from 46.2% to 89.8%.

After training, destination decoding reached 98.3% versus 7.8% at initialization. Editing the transmitted state toward another destination redirected 92.9% of predictions to the corresponding endpoint. A coordinate-shifted edit did so 0.88% of the time. Editing toward the wrong alternative within the same space gave 0.65%. The initial network showed essentially no targeted advantage over wrong alternatives. The edit uses external labels to test causality and contributes nothing to the unaided accuracy.

**Decision under the frozen rules.** All three composite claims failed. The learned-filter utility rule required a loss when its weights were reset. The refinement rule additionally required a reliable gain in destination decoding. The superiority rule required beating every control. The evidence supports a shared internal code while leaving those stronger claims unresolved.

## H4-I02 · Does the particular channel matter?

Both learned matrices changed in all ten worlds. Their mean changes relative to initial matrix magnitude were 30.8% and 26.0%. Restoring just those matrices changed 12 predictions, moving accuracy from 680 to 681 correct. The trained minus reset difference was −0.14 points (−0.45 to +0.18).

Replacing them with a different random projection changed 557 predictions and left only 143 correct (19.9%). Replacing the fixed arm's projection left 167 correct (23.2%). This exploratory test supports adaptation to a particular channel. It cannot distinguish how much adaptation occurred upstream or downstream. A new projection changes both sides of the interface.

## Per-world correct answers out of 72

| World | Staged | Norm | Fixed | Learned | Learned reset |
|---|---:|---:|---:|---:|---:|
| 201 | 47 | 63 | 71 | 70 | 71 |
| 202 | 44 | 59 | 71 | 69 | 69 |
| 203 | 24 | 56 | 66 | 62 | 62 |
| 204 | 44 | 61 | 68 | 68 | 68 |
| 205 | 39 | 59 | 69 | 72 | 72 |
| 206 | 57 | 67 | 70 | 68 | 68 |
| 207 | 50 | 59 | 71 | 64 | 64 |
| 208 | 32 | 56 | 70 | 71 | 71 |
| 209 | 47 | 58 | 70 | 65 | 65 |
| 210 | 34 | 63 | 69 | 71 | 71 |

## Reproduction

The design and training code were committed at 15d8fb1. Scoring and supplementary controls were frozen before opening results at 0d28779 and d97a2d. The exploratory replacement test followed the main results. Run from the project root with the existing PyTorch environment.

~~~powershell
python -m unittest discover -s tests -v
python -m internal.fit runs/repeat-I01
python -m internal.score runs/repeat-I01
python -m internal.control runs/repeat-I01
python -m internal.replace runs/repeat-I01
~~~

Each fit used 480 AdamW steps, 128 trials per step, two CPU threads and a 1.1M ceiling. Two fits ran concurrently. The 40 checkpoint files in runs/I01 total about 515 MB including optimizers. Training times sum to about 490 seconds across workers, excluding saves. Raw data include individual timings, hashes, counts and diagnostics. Repeating main scoring reproduced all non-timing fields. All 16 tests passed.

**Next discriminating test.** Use fresh worlds and freeze the encoder or decoder separately while adapting to a changed channel. Compare against a full network and filter-only training, and withhold some first actions from adaptation. This would test where the reusable code lives and whether it survives a change in how the two blocks communicate.
