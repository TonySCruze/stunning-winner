# GENESIS-16R1 | Transfer did not complete across worlds

The frozen GENESIS-15 candidate two failed the registered transfer prediction. It completed 0/6 scheduling jobs and 0/6 record-reconciliation jobs within eight turns. No weights or memory were updated. GENESIS-15 remains the research baseline.

| World | Correct probes | Completed jobs | Premature probes | Premature jobs | Rollout errors |
|---|---:|---:|---:|---:|---:|
| Scheduling | 24 | 0 | 0 | 0 | 42 |
| Records | 12 | 0 | 0 | 0 | 47 |

Legend: Each world has 24 supplied-state next-action probes and six full rollouts. Errors count wrong, invalid, redundant or extra actions during rollouts. Completion requires confirmation followed by Done. The prediction required at least 18/24 correct probes and 4/6 completed jobs in each world, with at most one premature stop of each kind.

## What happened

Scheduling probes were 6/6 at every supplied stage. In full rollouts, all six jobs began with a valid room-availability check. The model then made 42 reservation attempts without reading the event brief. Each was rejected for missing information. None reached the availability-change contingency. The supplied partial probes had already received the brief, so their success did not demonstrate that the model could manage the opposite order on its own.

Records probes were 0/6 at the initial state, 0/6 after one supplied read, 6/6 after a supplied rejection and 6/6 after confirmation. Across full rollouts the model attempted 31 resolutions and produced 16 unparsed actions, with one valid register read. It often tried to resolve before obtaining the copies and policy. Neither world showed premature Done. The model could acknowledge supplied confirmation while failing to reach it independently.

The simulator supplied tool descriptions, facts and feedback. The model chose actions. These results show a gap between responding to a supplied state and sustaining a successful sequence. They do not isolate the contribution of earlier training or demonstrate autonomous curriculum selection.

## Costs and revision

The first GENESIS-16 development assessment exposed a slot-format scoring defect and was retired before protected evaluation. R1 accepted equivalent slot separators. Both development assessments and the locked R1 evaluation count toward the cumulative ledger of 2,195.47 seconds and 1,781,206 bytes before final archives. The R1 evaluation stage took 1,302.79 seconds. Peak R1 working set was 5,239,480,320 bytes. All 249 unit tests passed. Temporary Windows sleep inhibition was released after each phase.

## Next direction

Use these findings to design GENESIS-17 training across fresh, varied practice environments. Teach the model to maintain the set of required facts, acquire whichever is still missing after either order of tool use, and respond to rejection with a useful next action. Rehearse earlier skills. Reserve a new world and fresh tasks for protected transfer assessment. Keep the GENESIS-16 protected traces out of training and selection.

No GENESIS-17 training has started. Species releases and individual identities remain unchanged.

## Evidence

[Protocol](GENESIS-16R1-protocol.md), [development review](GENESIS-16R1-development-review.md), [choices](GENESIS-16R1-choices.json), [development evidence](GENESIS-16R1-development-evidence.json), [protected traces](GENESIS-16R1-protected-traces.json), [scores](GENESIS-16R1.json), [resources](GENESIS-16R1-resources.json), [retired assessment](GENESIS-16-report.md).

AutoResearch scored and audited the locked evaluation in run 20261223-031001-322436.
