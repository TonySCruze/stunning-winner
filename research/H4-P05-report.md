# H4-P05 | The adapted route struggled even on practiced inputs

December 10, 2026 · [Protocol](H4-P05-protocol.md) · [Rate lock](H4-P05-choices.json) · [Per-world evidence](H4-P05.json)

**The joint prediction failed.** On inputs where the two rules required different answers, the adapted route answered only 6.63% of the practice pool correctly under the new rule. The target was 50%. Adaptation gained 6.49 percentage points over freezing there, but the estimated advantage of that gain over the novel-pair gain was only 2.41 points, with a 95% interval from −0.83 to 5.65. Only the positive practice-gain criterion passed.

The problem appeared during practice itself. Every practice input except one received binary feedback. On the 1,436 practice conflicts, adaptation produced 95 correct answers versus two with frozen weights. On the other 964 inputs, it produced 753 versus 942. The net loss was 96 correct answers out of 2,400. Overall changed accuracy also fell on both transfer sets.

## Changed and original answers

| Set | Adapted conflicts | Frozen conflicts | Adapted overall | Frozen overall | Return |
|---|---:|---:|---:|---:|---:|
| Acquisition | 6.63% | 0.13% | 35.33% | 39.33% | 97.29% |
| Familiar | 6.10% | 0.00% | 28.75% | 30.83% | 97.08% |
| Novel | 4.09% | 0.00% | 26.25% | 35.42% | 96.25% |

**Legend.** Acquisition covers the 240 practice-pool inputs per world. Familiar covers 24 inputs eligible only during pretraining. Novel covers 24 withheld throughout training. Adapted and Frozen give changed-rule accuracy after 40 updates and with the untouched parent, respectively. Conflicts includes only inputs whose correct destination changed. Overall includes all inputs in the set. Return gives original-rule accuracy after switching back. Percentages average ten worlds equally without penalty.

| Comparison | Mean gain or difference | 95% interval |
|---|---:|---:|
| Acquisition | +6.49 | +4.62 to +8.37 |
| Familiar | +6.10 | +2.01 to +10.19 |
| Novel | +4.09 | +0.06 to +8.12 |
| Acquisition minus novel | +2.41 | −0.83 to +5.65 |
| Acquisition minus familiar | +0.39 | −3.12 to +3.90 |
| Familiar minus novel | +2.02 | −0.28 to +4.31 |

**Legend.** Comparison names one set or the first set minus the second. Gain is adapted minus frozen changed-rule conflict accuracy immediately after adaptation. The mean weights each test world equally. Intervals use paired world values and a two-sided Student t distribution with nine degrees of freedom. All values are unpenalized percentage points.

The novel gain comes from six correct answers across four worlds. Its interval barely excludes zero and is descriptive. The familiar and novel pairs had the same action frequencies. Their gain difference remains uncertain. Acquisition also varied the first actions and exposure to feedback. These results cannot isolate a causal effect of withholding compositions or establish that transfer is absent.

## World-level checks

| Seed | Acquisition | Familiar | Novel | Practice overall | Frozen practice |
|---|---:|---:|---:|---:|---:|
| 701 | 13/148 | 2/16 | 2/14 | 87 | 89 |
| 702 | 9/137 | 0/18 | 0/16 | 89 | 98 |
| 703 | 12/152 | 2/19 | 1/13 | 75 | 82 |
| 704 | 8/144 | 0/16 | 0/15 | 91 | 96 |
| 705 | 12/144 | 0/16 | 0/15 | 75 | 95 |
| 706 | 6/144 | 1/15 | 0/17 | 80 | 95 |
| 707 | 13/151 | 2/17 | 2/17 | 82 | 89 |
| 708 | 4/147 | 1/16 | 0/16 | 73 | 91 |
| 709 | 4/139 | 0/16 | 0/16 | 94 | 101 |
| 710 | 14/130 | 2/15 | 1/14 | 102 | 108 |

**Legend.** Seed identifies the test world. Acquisition, Familiar and Novel give correct changed answers after adaptation divided by conflicts in the practice pool, pretraining-only pairs and withheld pairs, respectively. Practice overall and Frozen practice count correct changed answers across all 240 practice inputs after adaptation and with the original weights. No penalties apply.

World 709 sampled 239 distinct practice inputs. Both arms missed the remaining conflict, which stayed in the denominator as planned. All other test worlds sampled 240. The two correct frozen practice conflicts occurred in worlds 701 and 707, where original-rule errors happened to match new destinations. An external switch restored every original prediction, including errors. This checks the routing mechanism. It cannot establish autonomous context recognition or durable learning.

## Execution and scientific review

Commit 79cfd3e froze the design. On development worlds 601–610, rate 0.001 scored 897/2,400 versus 602/2,400 for 0.01. GPT-6.2 Astra High reviewed the decision before commit 6d469a0 locked it. AutoResearch v0.1 passed 43 unit tests, refit the choice, audited direct labels and replayed the fits. Independent recomputation from predictions confirmed all six intervals. Astra approved the negative archive. No checkpoint was promoted.

Two CPU workers used two threads each. Each of ten fresh fixed-channel parents trained for 480 batches of 128. Each of 20 development fits and ten test fits used 40 batches of 64. The adapted model stored 1,099,032 neural scalars including 15,884 trainable copies. The frozen comparator stored 1,083,148 with none trainable. Software supplied the route and binary feedback. No retrieval or teacher served predictions.

New checkpoints totaled 128,864,000 bytes. The P05 folder occupied 129,245,690 bytes, excluding the separate runner logs and reused P04 parents. Parent training took 66.26 seconds wall time, development 13.44, evaluation 12.03 and replay 16.10. The evidence records per-seed fit times and hashes.
