# EvoMind handoff after H4-P02

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

**Study complete. No experiment is running.** Open the existing EvoMind repository containing this file. Use the repository root as the working directory. The results commit is `c84a142` on `main`. The selector choices were committed before test adaptation in `0c0c49f`.

Start with [project instructions](../AGENTS.md), [the report](H4-P02-report.md), [the ledger](research_ledger.jsonl) and [the research queue](roadmap.md). The [protocol](H4-P02-protocol.md), [selector weights and decisions](H4-P02-choices.json) and [raw results](H4-P02.json) are committed.

## What to carry forward

The 326-parameter selector chose among six predefined strategies. On ten fresh worlds it gained 7.65 percentage points over always updating the channel using a score weighted 75% toward adaptation and 25% toward retention. Output renaming accounted for the advantage. Excluding renaming, the weighted scores were 84.64% for the selector and 85.16% for channel-only. At four and six coordinates the two strategies tied. At eight the selector trailed by 2.5 points in changed-task accuracy.

The readout learned the new names but recovered zero of 240 original names on return. No context cue distinguished the two incompatible mappings. The intermediate weights stayed frozen, so this does not establish that a procedure was erased. The selector still updated six of ten unchanged worlds.

## Recovery and verification

The saved results matched all 50 development and 60 test episode files. All 20 source checkpoint hashes matched. The original replay reproduced the final tensor hash and score of every selected action. The closeout check passed all 23 tests, verified the decisions were unchanged from the precommit, and found no Git integrity errors.

For an exact replay, preserve the ten `runs/A01/301-fixed.pt` through `310-fixed.pt` files and ten `runs/P02/401-fixed.pt` through `410-fixed.pt` files. These checkpoints total 257,728,000 bytes. The runs directory is local and excluded from Git. A clone alone will lack those exact files. Keep the existing directories and use a new run directory for future work. The report gives replay commands.

## Historical proposed follow-up

With output names fixed, can a learned update policy beat both channel-only updates and a simple threshold rule under input corruption, changed action dynamics and reduced channel capacity? Include combined changes, a retention floor and a cost for unnecessary updates. Freeze a new protocol before fitting. This is a proposal for the next chat. No new study has started.
