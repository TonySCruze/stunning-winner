# H4-P06 handoff

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

[Report](H4-P06-report.md) · [Protocol](H4-P06-protocol.md) · [Decision](H4-P06-choices.json) · [Evidence](H4-P06.json)

H4-P06 is a verified negative result: the combined adaptor and experience replay scored 40.00% on novel changed-rule inputs but did not clear either required paired single-component comparison, and gained only 3.33 percentage points over neither. Hindsight-only scored 43.33%; the binary-feedback combined arm scored 30.00%. The 97.50% return was obtained by an external route switch to the untouched parent. Preserve the distinction between exact environment feedback, replay memory, neural weights and external control.

The design was committed at `61aa946`, the rate choice at `35e9919`. Development and evaluation logs, audits and replay evidence are under `runs/autoresearch/20261210-204023-140565` and `runs/autoresearch/20261210-204316-866564`. Preserve `runs/P05` and `runs/P06` and their checkpoints, receipts and episode records outside Git. Python 3.13.2 and PyTorch 2.10.0+cu126 on CPU were used. AutoResearch ran 46 unit tests and replayed every test fit. Separate GPT-6.2 Sol Medium review independently checked the direct simulator and decision; no Astra was used.

No follow-up study or checkpoint promotion is authorized. Reproduction after archiving uses `python -m autoresearch verify H4-P06` subject to the remaining cumulative study budget; do not overwrite evidence or tune on the test worlds. Hindsight's best-of-arms oracle is a retrospective diagnostic and is not available to the system.
