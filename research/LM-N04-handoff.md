# LM-N04 handoff

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

Completed development, reviewed and committed choices, then protected evaluation through AutoResearch. 68 unit checks passed; protected scoring and integrity audit passed. Profile archived, all changes committed. Read LM-N04-report.md and LM-N04.json first.

Protected replay-trained unaided recall: 0/4 to 2/4 to 3/4. Newly acquired earlier locations retained 2/2 after the new lesson; one new schedule correct, one schedule answered with a misplaced location. Current-only unaided final 2/4, retaining both earlier facts but learning neither schedule; unchanged 0/4. All final retrieved scores 4/4 with identical memory; two baseline-credited inherited labels retained in each arm. Directional prediction passed. Development replay final 2/4 versus current-only 3/4, so replay superiority is not independently established. Development inherited baseline zero and unrelated-response spillover limit capability-preservation claims.

256 optimizer steps; 134,515,008 neural parameters, 3,540,096 trainable per trained arm; about 5.4 cumulative managed wall minutes, two CPU threads. No checkpoint promotion. Original checkpoints in runs/LM-N04; development runs/autoresearch/20261211-062437-670643 and evaluation runs/autoresearch/20261211-062814-963228. Unit checks and fits need not be repeated. Use python -m autoresearch verify LM-N04 only for requested archive verification; no fit replay is supported.

Next developmental question: replicate across fresh worlds and extend the sequence beyond two lessons, preserving retrieval parity and unaided probes and broadening inherited behavior evaluation. Do not reuse protected examples for tuning, claim long-term retention or infer a general replay advantage from this single world. Preserve the original model and current negative findings.
