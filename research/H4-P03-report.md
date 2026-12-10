# H4-P03 | Sculpt-1 protected old skills more reliably than it learned new rules

December 10, 2026 · [Frozen protocol](H4-P03-protocol.md) · [Locked decisions](H4-P03-choices.json) · [All scores and world-level contrasts](H4-P03.json) · [Replay](H4-P03-replay.md)

**The selector passed the joint prediction, with a narrow explanation.** On previously unseen combinations it solved 382 of 960 changed cases and 932 of 960 original cases on return. Updating the channel every time solved 370 and 849 respectively. The advantage came from usually leaving the model alone when input codes and action dynamics changed together with the full channel available. On combinations involving channel loss, the selector had no average score advantage.

## Primary results

Each world contributes four equally weighted combinations, each with 24 withheld predictions per environment. Utility gives changed accuracy 75% weight and original accuracy 25%, then subtracts two percentage points for an update. This penalty represents a chosen preference for fewer updates. It does not measure runtime.

| Strategy | Changed accuracy | On return | Utility |
|---|---:|---:|---:|
| Learned selector | 39.79% | 97.08% | 52.56% |
| Agreement threshold | 38.54% | 88.44% | 49.02% |
| Channel | 38.54% | 88.44% | 49.02% |
| Freeze | 35.94% | 98.33% | 51.54% |
| Location embedding | 36.04% | 98.33% | 49.61% |
| Action embedding | 35.83% | 98.33% | 49.46% |
| Shared block | 39.48% | 75.94% | 46.59% |
| Full network | 22.50% | 30.42% | 22.48% |
| Highest utility among six arms with hindsight | 41.15% | 96.98% | 54.10% |

**Legend.** **Strategy** identifies which weights could change or how that choice was made. **Changed accuracy** is the percentage of correct predictions after the chosen action under disruption. **On return** is accuracy after restoring the original environment while keeping the resulting weights. **Utility** is 0.75 times changed accuracy plus 0.25 times return accuracy, minus 2 percentage points per episode with an update. Entries average four combinations across ten worlds, with 24 held-out cases per episode. Hindsight picks the highest measured utility after seeing all six outcomes.

The learned policy beat channel-only in utility in all ten worlds. Its mean advantage was **3.55 percentage points** (paired 95% t interval 2.59 to 4.51). Changed accuracy improved by 1.25 points (0.10 to 2.40) and return accuracy by 8.65 (6.82 to 10.47). The threshold chose the channel on all 40 combined episodes, so the two prespecified comparisons provide identical evidence. The utility gain includes 0.45 points from skipping nine updates.

Relative to freezing, changed accuracy rose 3.85 points (1.75 to 5.96), passing the remaining accuracy gate. The utility difference of 1.03 points (−0.59 to 2.64) leaves an advantage over freezing uncertain. Intervals use ten paired world means, nine degrees of freedom. The 960 predictions reuse worlds and inputs.

## Where the selector helped

I swaps four observed start IDs in pairs. D swaps the destinations of six states in pairs for each of actions 1 and 2. C leaves six of sixteen channel coordinates. Output names stay fixed. Each line includes ten worlds. The last four lines alone determine success.

| Change | Choices | Frozen | Selector | Channel | Selector on return | Channel on return |
|---|---|---:|---:|---:|---:|---:|
| Clean | 7 freeze, 1 each block, channel, action | 98.33% | 97.92% | 98.33% | 97.92% | 98.33% |
| I | 9 freeze, 1 location | 65.42% | 65.42% | 62.08% | 98.33% | 82.08% |
| D | 8 freeze, 2 location | 49.17% | 49.17% | 45.83% | 98.33% | 72.92% |
| C | 8 channel, 2 block | 66.67% | 91.25% | 92.08% | 97.08% | 98.33% |
| I + D | 9 freeze, 1 action | 34.17% | 34.17% | 29.58% | 98.33% | 60.83% |
| I + C | 9 channel, 1 block | 45.83% | 54.17% | 54.17% | 96.67% | 97.92% |
| D + C | 9 channel, 1 block | 36.67% | 42.08% | 41.67% | 95.83% | 97.50% |
| I + D + C | 10 channel | 27.08% | 28.75% | 28.75% | 97.50% | 97.50% |

**Legend.** **Change** identifies the disruption using the codes above. **Choices** counts how often the selector chose each action across ten worlds. **Frozen**, **Selector** and **Channel** give accuracy under that condition with no updates, the learned choice and channel-only updates respectively. **Selector on return** and **Channel on return** give original-environment accuracy with each strategy's resulting weights. Each accuracy covers 240 held-out predictions per row.

All four mean return scores cleared 90%. Individual worlds could still fail. In world 502 the two block updates retained only 20/24 and 19/24. On clean episodes the selector made three unnecessary updates while the threshold made none.

**Post hoc checks.** With I + D omitted, utility averaged 53.42% for the selector and 53.56% for channel-only. On I + D alone, freezing matched the selector's changed and original accuracy and saved one update. In that condition 156 of 240 identical observed inputs required different answers across environments. With the same weights, full channel and no context cue, one prediction cannot satisfy both targets. Thus the sum of the two accuracies is at most 135%, and 90% retention allows at most 45% changed accuracy. This bound does not apply when the channel itself changes between evaluations. The audit counts conflicts by matching observed triples.

## Design and provenance

Protocol 7ea88a5 preceded fitting. A new 326-parameter selector learned from clean and single-change episodes on P02 parents 401–410. It used P02's 13 measurements of binary feedback, activations and gradients. Software provided features, candidate masks, optimizer and trial schedule. Exact aggregate scores on 120 pretraining-seen examples per development episode supplied offline supervision. The neural selector predicted six utilities without condition labels. The rule froze at 95% binary agreement or higher. Commit 5d2968d locked both policies before test adaptation.

Fresh parents 501–510 each received 480 pretraining steps of 128 trials. Each episode restarted from its parent. The diagnostic reused the first four batches without updating. Active arms then received 40 identical batches of 64 binary-feedback trials per condition, limited to seen pairs beginning with actions 1–4. No teacher or retrieval was connected. The independent matrix scorer used pairs (5,2) and (6,1) at every start, absent from training and diagnostics. On return it restored the environment while leaving weights untouched. This measures immediate access to two original compositions. Long-term retention, autonomous mask discovery and independent replication remain open.

| Seed | Changed | On return | Utility | Channel utility |
|---|---:|---:|---:|---:|
| 501 | 36.46 | 100.00 | 50.84 | 48.00 |
| 502 | 38.54 | 88.54 | 49.54 | 46.70 |
| 503 | 29.17 | 95.83 | 44.33 | 40.71 |
| 504 | 46.88 | 100.00 | 58.66 | 55.81 |
| 505 | 40.62 | 95.83 | 52.93 | 48.52 |
| 506 | 42.71 | 100.00 | 55.53 | 54.25 |
| 507 | 42.71 | 100.00 | 55.03 | 52.43 |
| 508 | 34.38 | 94.79 | 47.98 | 43.57 |
| 509 | 35.42 | 100.00 | 50.06 | 45.40 |
| 510 | 51.04 | 95.83 | 60.74 | 54.77 |

**Legend.** **Seed** identifies a test world. **Changed** and **On return** give selector accuracy under disruption and after restoring the original environment with the updated weights. Each covers 96 held-out predictions across four combinations. **Utility** and **Channel utility** give the selector and channel-only scores respectively. Each episode scores 75% changed accuracy plus 25% return accuracy minus 2 percentage points if weights were updated. The four episodes receive equal weight. All measures except seed are percentages.

World entries are percentages. Each candidate used 1,083,148 model scalars plus 326 selector parameters and 26 normalization values, totaling **1,083,500**. Two CPU workers used two threads each. Summed times were 113.1 seconds for new parent training, 89.8 for development arms, 0.45 for selector fitting and 173.9 for all test arms including 14.4 for selected actions. Recorded diagnostic passes added 2.2 and 4.0 seconds respectively. Arm times include reconstruction and hashing. These sums exclude scoring, separate choice generation, replay and file I/O overhead outside timed sections.

All 27 tests passed. All 80 selected runs reproduced scores and tensor hashes. Refit reproduced the complete lock. The archive matched 40 development and 80 test records (326,168 local bytes) and all 20 parent hashes (257,728,000 checkpoint bytes). No adapted child is deployed. The checkpoints are local, outside Git.
