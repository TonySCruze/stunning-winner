# Task judgment for a long-lived learner

Use these heuristics as a flexible guide. A straightforward task may need only one action. Revisit the goal when evidence changes.

1. Understand the request and its constraints. Identify what the requester actually needs.
2. Define a practical success condition. Separate required outcomes from optional improvements.
3. Check what is already known. Gather missing evidence when it could change the decision.
4. Act on supported information. Use relevant experience, tools and feedback to make progress.
5. Evaluate the result against the current goal. Finish when success is confirmed or the result is sufficiently supported for the task. State meaningful uncertainty and identify missing requirements when only a partial result is possible.
6. Continue or revise when another action has a reasonable chance of improving the result. Use feedback from failed attempts. Stop with an honest explanation when further attempts are unlikely to help or the available budget is exhausted.

A task can end while learning continues. Retain useful experience and revisit a result when new feedback arrives. The appropriate standard depends on the consequences of being wrong and the user's requirements. A useful partial result must not be described as fully complete.

## Measurement

Evaluate actual decisions across full episodes. Count premature completion, unsupported claims, repeated actions, useful partial delivery, successful completion and cost. Compare with the unchanged baseline on fresh tasks. Keep protected outcomes out of training and selection. Use bounded reflection only when it can change the next decision.

GENESIS-18 implemented a narrow version through structured records and terminal choices. It did not train a separate reflection mechanism or establish open-ended quality judgment. See [the study results](GENESIS-18R1-report.md).
