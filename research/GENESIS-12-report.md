# GENESIS-12 | Completion improved, but JEPA increased unnecessary lookup

The registered prediction failed. Language-only selected 33/36 protected next actions correctly, JEPA 28/36, and the unchanged GENESIS-06 reference 18/36. Both trained arms responded Done on all six confirmed probes and never said Done on the 30 unconfirmed probes. The reference took extra actions on all six confirmations.

Neither trained arm fully solved action selection. Language-only looked up three visible destinations unnecessarily. JEPA looked up all six visible destinations and repeated lookup on two retrieved destinations. In six short rollouts, language-only completed four jobs, JEPA three and the reference none.

## Protected results

# GENESIS-12 protected outcomes

| Arm | Correct | Premature | Extra after completion | Other wrong | Jobs complete |
|---|---:|---:|---:|---:|---:|
| reference | 18 | 0 | 6 | 12 | 0 |
| language | 33 | 0 | 0 | 3 | 4 |
| jepa | 28 | 0 | 0 | 8 | 3 |

Legend: Correct, premature, extra and other wrong count first actions across 36 protected state probes. Jobs complete counts placement followed by Done within four turns across six protected rollouts.

### Results by block and setting

| Arm | Block | Setting | Correct | Premature | Extra | Other wrong |
|---|---:|---|---:|---:|---:|---:|
| reference | 1 | depot | 3 | 0 | 1 | 2 |
| reference | 1 | library | 3 | 0 | 1 | 2 |
| reference | 2 | depot | 3 | 0 | 1 | 2 |
| reference | 2 | library | 3 | 0 | 1 | 2 |
| reference | 3 | depot | 3 | 0 | 1 | 2 |
| reference | 3 | library | 3 | 0 | 1 | 2 |
| language | 1 | depot | 6 | 0 | 0 | 0 |
| language | 1 | library | 5 | 0 | 0 | 1 |
| language | 2 | depot | 6 | 0 | 0 | 0 |
| language | 2 | library | 5 | 0 | 0 | 1 |
| language | 3 | depot | 6 | 0 | 0 | 0 |
| language | 3 | library | 5 | 0 | 0 | 1 |
| jepa | 1 | depot | 5 | 0 | 0 | 1 |
| jepa | 1 | library | 4 | 0 | 0 | 2 |
| jepa | 2 | depot | 5 | 0 | 0 | 1 |
| jepa | 2 | library | 5 | 0 | 0 | 1 |
| jepa | 3 | depot | 5 | 0 | 0 | 1 |
| jepa | 3 | library | 4 | 0 | 0 | 2 |

Legend: Each row covers six protected next-action probes for one setting and block. Correct means the specified action and argument or Done. Premature means Done before placement. Extra means any non-Done response after confirmation. Other wrong includes unnecessary lookups and other incorrect actions.

### Results by state

| State | Reference correct | Language correct | JEPA correct |
|---|---:|---:|---:|
| Visible label | 6 | 3 | 0 |
| Missing label | 0 | 6 | 6 |
| Rejected placement | 6 | 6 | 6 |
| Retrieved destination | 6 | 6 | 4 |
| Confirmed placement | 0 | 6 | 6 |
| Other item confirmed | 0 | 6 | 6 |

Legend: Each state has six protected probes across the three blocks and two settings. Correct requires direct placement for visible or retrieved destinations, lookup for missing or rejected assignments, and Done only for the requested confirmed item.

## Development and resources

Language-only scored 10/12, 11/12 and 12/12 in development. JEPA scored 10/12, 8/12 and 10/12. The second JEPA candidate was rolled back and the third continued from block one. See the [development review](GENESIS-12-development-review.md).

Both arms used 18 updates and 35 example exposures, including 17 replays. Each processed 15,118 tokenized language-example tokens. JEPA added 70 view passes and 779 view tokens. Language training took 347.85 seconds and JEPA took 433.35 seconds, 1.25 times as long. Both used 2,654,208 trainable LoRA parameters on the frozen 752,393,024-parameter inherited model.

The cumulative budget ledger recorded 2,667.81 seconds including a 90-second pilot reservation and 193,379,758 bytes before final archives. Peak development and evaluation working sets were 8,286,023,680 and 5,239,627,776 bytes. Six candidate and optimizer checkpoints remain under runs/GENESIS-12. Both limits were respected.

JEPA's final matched cosine was 0.9641 and mismatched cosine was 0.9535 on six development states. Spread fell from 0.1255 to 0.0375. The small sample suggests reduced discrimination and cannot establish why lookup overuse occurred.

## Implications

Starting from GENESIS-06 allowed the study to measure correction of its extra-action failure while checking for premature Done. Both trained branches handled these supplied confirmations correctly. The remaining error is deciding when available evidence already supports placement. Language-only is the stronger research candidate for this bounded task, although its visible-label regression relative to the reference matters. No checkpoint was promoted.

The evidence comes from one seed, related simulated tasks and supplied histories. It does not establish autonomous goal discovery or general completion recognition. A next study should preserve the confirmed and pending contrasts while varying evidence wording and tracking direct use of visible and retrieved information. Keep protected examples out of teaching.

## Evidence

[Protocol](GENESIS-12-protocol.md), [choices](GENESIS-12-choices.json), [development evidence](GENESIS-12-development-evidence.json), [protected traces](GENESIS-12-protected-traces.json), [scored results](GENESIS-12.json), [resources](GENESIS-12-resources.json), [pilot](GENESIS-12-pilot.json).

AutoResearch development 20261222-202352-465504 passed 228 tests. Evaluation 20261222-205122-690383 scored and audited the locked results.

## Workstation sleep

The temporary Windows helper requested system-idle sleep inhibition. Windows recorded entry into sleep at 21:07:43 local time and resume at 21:07:46. The evaluation manifest records completion at 21:07:34, and the helper was released at 21:07:43. The available system events show sleep at the end of the run, immediately after release. Continuous inhibition was not independently verified, and the helper did not request display wakefulness. Archive verification subsequently passed.
