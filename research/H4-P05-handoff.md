# H4-P05 handoff

[Report](H4-P05-report.md) · [Protocol](H4-P05-protocol.md) · [Evidence](H4-P05.json) · [Decision](H4-P05-choices.json)

Preserve runs/P04 and runs/P05, including parents, receipts and episode records outside Git. From the EvoMind root, use `python -m autoresearch verify H4-P05` with Python 3.13.2 and PyTorch 2.10.0+cu126 on CPU. The development and evaluation logs are under runs/autoresearch/20261210-201233-909840 and runs/autoresearch/20261210-201446-302405.

The prediction failed. Practice conflict accuracy averaged 6.63% against a 50% target. A positive practice gain came with losses on unchanged answers. The practice versus novel gain difference was uncertain. Keep this archive closed and preserve the single unsampled practice input in world 709.

A fresh study could compare binary and exact feedback on identical practice draws, with an explicit teacher-assisted arm. This would test whether the feedback format constrains practice performance. Use new worlds, a new protocol and a separate decision lock.
