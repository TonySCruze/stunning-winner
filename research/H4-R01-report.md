# Sculpt-1 uses a shared representation of the intermediate destination

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

**H4-R01 · December 10, 2026** | [Frozen protocol](H4-R01-protocol.md) · [All measurements](H4-R01.json)

The staged network learned a common signal for *where the first move ended*, even when different moves led there. The second block used that signal to predict the next destination. This is evidence of neural reuse within the two-move task. Each network learned a single world from scratch. Transfer across worlds, longer plans and spontaneous discovery of the two-stage structure remain untested.

## Replication

The staged network solved 419 of 720 withheld cases versus 171 for joint input. It won in every world. The paired advantage was **34.4 percentage points** (95% t interval 25.6–43.2, exact two-sided sign-flip p = 0.00195). The pilot estimate was 33.3 points. The ten worlds, not the individual cases, determine uncertainty.

| Model | Parameters | Singles | Seen pairs | Withheld pairs | Mean fit |
|---|---:|---:|---:|---:|---:|
| Staged, shared block | 1,066,764 | 97.9% | 97.1% | 58.2% | 3.55 s |
| Joint, shared block | 1,066,764 | 98.3% | 96.4% | 23.8% | 3.45 s |
| Joint, untied blocks | 1,066,250 | 98.3% | 97.0% | 23.9% | 2.76 s |
| Exact lookup, zero fallback | 0 | 100% | 100% | 8.3% | <1 ms including scoring |

The same lab ran the replication. It retained the pilot network, world distribution and optimizer settings, changed the held-out pairs and sampling order, and used new seeds. A separate scorer built labels by matrix multiplication and audited training rows. The design was committed at 56c6e18 and scorer at 2d5263c before scoring. Rescoring all 30 saved networks reproduced every non-timing field. There was no teacher, retrieval or update during neural scoring.

## Does the network use the signal?

For each first action, the diagnostic learned what each destination looked like from the five other actions. It examined the 512 values between the two block calls, before the network received the second action. Each test used a first action excluded from the diagnostic's reference examples.

| Check | Trained | Control | Paired difference in percentage points, 95% interval |
|---|---:|---:|---:|
| Read the destination across actions | 97.5% | 10.4% at initialization | +87.1 [81.5, 92.7] |
| Redirect the answer to a chosen alternative | 85.4% | 4.1% with an equal-length shifted edit | +81.2 [74.3, 88.1] |
| Remove the 11 destination directions | 5.3% | 58.8% after removing shifted directions | −53.5 [−64.2, −42.7] |

**Reading** shows that the signal generalizes across actions. **Redirection** changes the state by the difference between two average destination patterns. The same second action then tends to produce the answer appropriate to the new destination. Without an edit, only 3.8% matched the alternative. The targeted advantage exceeded its initialization counterpart by 80.6 points [73.9, 87.3]. **Removal** shows that ordinary prediction depends on these directions. All predeclared checks passed.

Swapping in a complete state from another action ending at the same location preserved 97.1% accuracy. With a different destination, 97.1% followed the donor and 0.26% retained the original answer. These swaps reconstruct seen pairs, so they add no independent evidence. A shifted basis controls rank but may remove less activation energy. The edits can also create unfamiliar states. The evidence supports a useful shared signal without isolating a unique code or a distinct procedure.

## Exploratory follow-up · H4-X01

[Design](H4-X01-protocol.md) · [Results](H4-X01.json)

What if the second block received only the estimated destination component plus its reference mean? Keeping those 11 directions raised accuracy from 419 to **554 of 720 (76.9%)**, versus 71 of 720 (9.9%) with shifted directions. Every world improved. The intervention corrected 154 predictions and broke 19. It used donor labels to estimate the directions, with no recipient label needed to project a state. This is an externally assisted diagnostic designed after the replication. It changes activation magnitude as well as content. It does not establish that the other 501 directions are expendable.

| World | Joint | Untied | Staged | Projected, assisted |
|---|---:|---:|---:|---:|
| 101 | 20 | 18 | 42 | 61 |
| 102 | 22 | 24 | 46 | 60 |
| 103 | 14 | 14 | 22 | 33 |
| 104 | 17 | 16 | 58 | 65 |
| 105 | 22 | 15 | 42 | 59 |
| 106 | 25 | 26 | 52 | 65 |
| 107 | 13 | 16 | 44 | 54 |
| 108 | 18 | 19 | 49 | 57 |
| 109 | 11 | 13 | 29 | 43 |
| 110 | 9 | 11 | 35 | 57 |

Each entry counts correct predictions out of 72. World 103 illustrates the limit. The diagnostic read 86.1% of destinations, yet the unassisted network solved only 22 of 72 continuations.

## Historical follow-up

On fresh worlds, compare a learned bottleneck within the same parameter ceiling against the unchanged staged model, a norm-matched control and a fixed random bottleneck. Withhold destination labels from the new mechanism. Test whether it improves unseen continuations while preserving single moves and trained pairs. This separates better use of neural state from an advantage supplied by the diagnostic.

## Reproduction and resources

From the repository root with the pilot environment, use a fresh run directory.

~~~powershell
python -m unittest discover -s tests -v
python -m replication.fit runs/repeat
python -m replication.score runs/repeat
python -m replication.project runs/repeat
~~~

The original checkpoints are in runs/R01, excluded from Git. CPU training used two threads and 220 updates per model, about 97.7 seconds summed across fits excluding checkpoint I/O. Scoring averaged 14 ms per shared network and 11 ms per untied network. The trained and random mechanism diagnostics together took 1.10 seconds across ten worlds. Checkpoints including optimizer state total about 385 MB. Lookup stores 432 tuples, 1,728 bytes at four unsigned bytes each before Python container overhead. Per-run timings, sizes, checkpoint hashes and source fingerprints are in the raw results. No auxiliary diagnostic parameters participate in unaided predictions.
