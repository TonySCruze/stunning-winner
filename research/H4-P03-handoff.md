# EvoMind handoff after H4-P03

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

One study completed December 10, 2026. No job remains running. Open this existing repository. Read AGENTS.md, README.md, the foundation, addenda, protocol, ledger, [report](H4-P03-report.md) and [roadmap](roadmap.md) before new work.

The protocol was frozen at 7ea88a5, all test decisions at 5d2968d and results at f9c6184. All 27 tests passed. The selector refit matched the lock. All 80 selected actions replayed exactly. The audit confirmed all 120 episodes and 20 parent hashes. Preserve runs/P02/401-fixed.pt through 410-fixed.pt and runs/P03/501-fixed.pt through 510-fixed.pt, as well as the earlier run directories. Git alone cannot restore these files. See [reproduction steps](H4-P03-replay.md).

On four unseen combinations across ten fresh worlds, the selector passed the original criteria with 39.79% changed accuracy and 97.08% on return. It gained 3.55 utility points over channel updates. The threshold took exactly the same actions as channel-only on all primary episodes. The learned advantage came from mostly freezing on joint input and dynamics changes with no channel loss. It showed no reliable utility advantage over freezing. World 502 fell below 90% return in two combinations despite all four condition means passing.

For the next study, consider a matched genuine versus sham context cue for conflicting targets. On the full channel, 156 of 240 identical observed triples required different answers across the two environments under joint input and dynamics changes. Compare against freezing and a simple rule that updates only under channel loss, disclosing any privileged information. Require evidence of changed-rule learning alongside retention. Use fresh worlds, a new ID, frozen criteria and a separate run folder. No follow-up experiment has begun.

## Reporting and local checks

Include a plain-language legend directly below every table in reports and chat recaps. Define all columns and give the score formula. [AutoResearch v0.1](autoresearch.md) is ready. GPT-6.2 Astra High remains the scientific lead. Use `python -m autoresearch check` for compact checks. The full `python -m autoresearch verify H4-P03` already passed 36 tests, archive comparison, audit, replay and independent decision checks. Repeat only when revalidation is needed. Hindsight uses final scores and cannot guide test-time choices.

Register the next study separately and keep the review pause between develop and evaluate. Both live phases were exercised with fixtures. No new scientific experiment has started.
