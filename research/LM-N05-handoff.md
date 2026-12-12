# LM-N05 handoff

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

Completed and audited through AutoResearch develop, recorded review/committed choices, then evaluate. 73 checks passed; overall cumulative-learning prediction passed in all three protected worlds. Read LM-N05-report.md and LM-N05.json. Package sequence5; original checkpoint/cache/stage files under runs/LM-N05. Development managed run 20261211-110330-924312; evaluation 20261211-110759-557952. About 10.7 cumulative managed minutes, two CPU threads, 1,024 optimizer steps. No promotion or redundant replay.

Replay unaided trajectories: [0,2,3,5,6], [0,2,2,6,8], [1,2,2,6,6]. Current-only final 6/8,8/8,8/8; unchanged 0/8,0/8,1/8. All final retrieved 8/8. Replay retained all 7/7 facts newly correct by lesson two. World 3 lost Canyon Wednesday and Falcon white after mascots despite new mascot credits. Keep these losses beside the positive net-growth result.

Native pinned SmolLM2-135M-Instruct, 134,515,008 parameters, ordinary supervised AdamW updates to final block's existing 3,540,096 parameters. No LoRA, Sculpt, extra neurons or learned controller. Other weights remained frozen/hash-equal. Every world begins from the original baseline, then has four sequential lessons; it is not the LM-N04 descendant extended indefinitely.

Unrelated label credits do not certify behavior preservation: final inherited credits 2/2,2/2,1/2 but all trained final single-word hello replies failed compliance. Numeral 7 misses the scorer's seven. Bark replies were already wrong at baseline and later showed wolf/rabbit intrusion; tall/short persisted. Some mascot replies were label-only, including world-3 lion/lion, also a baseline-correct mascot. Preserve raw-quality caveats and development control losses. Do not tune or rescore against these protected examples.

Archive is closed to development/evaluation. Use python -m autoresearch verify LM-N05 only for requested archive checks; no extra fits under this ID. Next question is behavior preservation and longer sequences with fresh worlds and stronger semantic/instruction endpoints. Keep current-only as a comparator. No claim of Sculpt validation, capacity saturation, general reasoning growth or indefinite retention follows.

## Owner review

2026-12-11: the owner recognizes this as a small win and requested preservation of the complete research record. The next discussion is the owner's proposed parameter-pruning system; its details have not yet been supplied. No pruning experiment has been started. The current empirical archive and its limitations remain unchanged.
