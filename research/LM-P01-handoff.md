# LM-P01 handoff

[Report](LM-P01-report.md) · [Protocol](LM-P01-protocol.md) · [Evidence](LM-P01.json) · [Decision](LM-P01-choices.json)

Development and final scores were completed and audited. The numeric gate passed, but an imbalanced final test set and constant predictions explain the apparent improvement. This does not establish rule acquisition or progressive learning. Partial replay was intentionally stopped at the user's request; seed 201 completed and seeds 202–203 did not. The original runner therefore has an interrupted manifest and no final completion report. Do not claim full replay verification.

Preserve `runs/LM-P01`, `runs/autoresearch/20261210-225318-516486`, `runs/autoresearch/20261211-010324-131897`, the original model and frozen reference logits. They are outside Git. The budget ledger was conservatively exhausted by interruption and its lock may remain; do not silently clear it or restart fits. Future studies need a new protocol and protected test data, with meaningful checks for constant prediction and class imbalance.

The user requested that routine evaluation and verification no longer automatically replay fits or rerun a completed unit suite. Use optional `--replay` or `--checks` only when a particular concern or explicit request warrants it.
