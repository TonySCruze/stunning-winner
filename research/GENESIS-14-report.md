# GENESIS-14 | Better evidence gathering and completion

The registered prediction passed. The continued adapter selected 26/30 correct protected next actions versus 18/30 for GENESIS-13. It completed 7/9 jobs versus 6/9, with no premature stops in either arm. GENESIS-13-style retention improved from 4/6 to 6/6 and GENESIS-12-style retention stayed 6/6.

| Arm | Correct | Premature | Redundant | Jobs complete | GENESIS-13 retention | GENESIS-12 retention |
|---|---:|---:|---:|---:|---:|---:|
| GENESIS-13 reference | 18 | 0 | 2 | 6 | 4 | 6 |
| GENESIS-14 continued | 26 | 0 | 0 | 7 | 6 | 6 |

Legend: Correct, premature and redundant count next-action outcomes across 30 protected receiving states. Jobs complete counts placement followed by Done within eight turns on nine rollouts. Each retention column counts correct next actions on six fresh probes of the named earlier interface.

## Behavior by state

| State | GENESIS-13 correct | GENESIS-14 correct |
|---|---:|---:|
| Both facts supplied | 3 | 3 |
| Type missing | 0 | 1 |
| Guide missing | 1 | 3 |
| Both missing | 3 | 3 |
| Inspection supplied | 0 | 3 |
| Guide supplied | 0 | 1 |
| Inspection then guide supplied | 3 | 3 |
| Guide then inspection supplied | 3 | 3 |
| Placement rejected | 2 | 3 |
| Placement confirmed | 3 | 3 |

Legend: Each row contains three protected probes. Correct means an action supported by the available evidence, including Done after confirmation.

Inspection-only performance rose from 0/3 to 3/3. Guide-only performance rose from 0/3 to 1/3. Four remaining wrong actions requested inspection with an incorrect parcel name. Two protected rollouts repeated an incorrect inspection argument until the turn limit. One other failed reference rollout recovered in time. The continued model still needs reliable argument copying and recovery from rejected tool calls.

## Development and cost

The unchanged baseline scored 9/10 development goal actions, 5/6 GENESIS-13 retention and 6/6 GENESIS-12 retention. All three candidates scored 10/10 on the goal. GENESIS-13 retention was 6/6, 5/6 and 6/6, and GENESIS-12 retention was 6/6 throughout. All passed the continuation limits. The frozen rule selected candidate two.

The rank-eight multi-layer LoRA and AdamW state continued for 24 updates with seed 4014. The 47 exposures included 23 replays, 37 guided and 10 wake-sourced exposures. The training sequences contained 26,170 tokens including end markers. The three fit blocks took 589.53 seconds on CPU. Development used 1,480.93 seconds and the cumulative ledger recorded 2,682.97 seconds and 97,710,207 bytes before final archives. Peak working sets were 8,709,955,584 bytes in development and 5,240,676,352 bytes in evaluation. Both caps were respected. The 235-test suite passed. Temporary Windows system sleep requests were released after each phase.

## Implications

The trained model combined supplied evidence more reliably and retained the measured earlier skills. The harness supplied tool feedback and guided corrections. The model selected the actions. This is a useful gain in the receiving world. The small related task sets and single seed leave broad transfer and autonomous curriculum selection open.

Candidate two became the research baseline for GENESIS-15. GENESIS-15 candidate two is now the research baseline. Its parent is GENESIS-13 candidate two. Species releases and individual identities remain unchanged. Preserve all checkpoints and the original verdict.

## Evidence

[Protocol](GENESIS-14-protocol.md), [development review](GENESIS-14-development-review.md), [choices](GENESIS-14-choices.json), [development evidence](GENESIS-14-development-evidence.json), [protected traces](GENESIS-14-protected-traces.json), [scored results](GENESIS-14.json), [resources](GENESIS-14-resources.json).

AutoResearch development 20261223-000632-925053 completed. Evaluation 20261223-003159-913952 scored and audited the locked results. After the run, the archived profile and parent lookup were updated to support future verification after baseline advancement. The executed setup remains in commit a8051e6 and the choices in 50dceae.
