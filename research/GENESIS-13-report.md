# GENESIS-13 | Continued learning improved receiving work

The registered prediction passed. The continued language-only adapter selected 15/24 correct protected next actions versus 8/24 for GENESIS-12. It completed 7/9 rollouts versus 4/9. One rollout began with a supplied confirmation and both models finished it. Among the eight initially uncompleted jobs, the counts were 6/8 and 3/8. Both retained 6/6 earlier GENESIS-12-style actions and neither prematurely stopped.

## Protected results

# GENESIS-13 protected results

| Arm | New correct | Premature | Redundant | Jobs complete | Old correct |
|---|---:|---:|---:|---:|---:|
| reference | 8 | 0 | 1 | 4 | 6 |
| continued | 15 | 0 | 2 | 7 | 6 |

Legend: New correct counts valid next actions out of 24 protected receiving probes. Premature counts Done before placement. Redundant counts repeated information requests. Jobs complete counts placement and Done within six turns on nine rollouts. Old correct counts GENESIS-12-style retention actions out of six.

### Results by state

| State | GENESIS-12 correct | GENESIS-13 correct |
|---|---:|---:|
| both | 3 | 3 |
| no_type | 0 | 2 |
| no_rule | 0 | 1 |
| neither | 1 | 3 |
| inspected | 0 | 0 |
| guided | 0 | 0 |
| rejected | 2 | 3 |
| confirmed | 2 | 3 |

Legend: Each state has three protected probes. Correct means a valid next action using the information available, including Done only after confirmation.

The continued model used the complete request correctly on all three both-known probes and sought missing information on all three neither-known probes. It correctly handled all three rejected and confirmed states. It got zero of three inspected-only and zero of three guided-only probes correct. It often placed before obtaining the other required fact. Some rollouts recovered after an error.

## Development and cost

GENESIS-12 started at 3/8 development goal actions and 6/6 retention. The three candidates reached 4/8, 7/8 and 6/8, with retention 5/6, 6/6 and 5/6. All met the frozen continuation limits. The last candidate was selected under the protocol. The final protected retention result recovered to 6/6.

The same rank-eight LoRA adapter and AdamW state continued for 24 updates. There were 47 example exposures, including 23 replays and 38 guided or 9 wake-sourced exposures. The language examples contained 23,858 tokenized tokens including end markers. Training took 570.94 seconds on CPU. The frozen backbone and trainable parameter counts remain those of GENESIS-12. Three candidate and optimizer checkpoints are preserved in runs/GENESIS-13.

The budget ledger recorded 2,144.64 seconds including the 90-second pilot reservation and 97,289,607 bytes before the final archives. Peak development and evaluation working sets were 8,746,729,472 and 5,240,205,312 bytes. Both resource limits were respected. The Windows system and execution sleep requests remained active through the final heartbeat and were released after evaluation.

## Interpretation

The organism learned to seek missing information more effectively and completed more related receiving jobs while retaining the tested earlier skills. The harness supplied tool results and guided corrections, and the model chose its actions. This is a bounded gain in learning from experience. It does not establish autonomous curriculum selection or broad transfer. The partial-information failures suggest the next useful lesson is to combine the inspected type and routing guide before placing.

GENESIS-13 candidate two became the research baseline for GENESIS-14. GENESIS-12 language-only is its parent and recovery reference. GENESIS-14 candidate two is now the research baseline. No species release or individual identity changed. One seed and related simulated jobs limit the result.

## Evidence

[Protocol](GENESIS-13-protocol.md), [development review](GENESIS-13-development-review.md), [choices](GENESIS-13-choices.json), [development evidence](GENESIS-13-development-evidence.json), [protected traces](GENESIS-13-protected-traces.json), [scored results](GENESIS-13.json), [resources](GENESIS-13-resources.json), [pilot](GENESIS-13-pilot.json).

AutoResearch development 20261222-220431-175417 passed 232 tests. Evaluation 20261222-222557-090152 scored and audited the locked results.
