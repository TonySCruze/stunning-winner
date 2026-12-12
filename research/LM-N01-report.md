# LM-N01 | Natural-response study stopped at development review

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

[Protocol](LM-N01-protocol.md) · [Development evidence and raw responses](LM-N01-development.json) · [Choices](LM-N01-choices.json)

The study completed its development fits, but its prespecified scoring-feasibility requirement failed. Protected evaluation was **not run**. This result does not determine whether EvoMind can progressively learn from experience, and it does not establish a protected-set gain or loss. It identifies a limitation in this particular combination of examples, model and conservative scorer.

The unchanged and trained SmolLM2-135M-Instruct candidates answered natural questions about opposites, animal sounds and object colors. Scoring required exactly one recognized task answer and rejected responses containing listed negation or uncertainty words. Responses with zero or multiple recognized answers were unclassified, not interpreted as model uncertainty. The rule is a conservative lexical proxy and may reject a correct paraphrase or credit a response with other errors. All raw responses are preserved.

| Combined-system development check | Opposites | Animal sounds | Object colors |
| --- | ---: | ---: | ---: |
| Before training | 4 / 4 | 1 / 4 | 1 / 4 |
| After the third stage | 1 / 4 | 1 / 4 | 0 / 4 |

Legend: Each cell is the number of classifiable responses out of four development responses: two questions per task, generated for each of training/sampling seeds 511 and 512. The prespecified feasibility rule required at least 2 of 4 for every task both before training and after stage three. Classifiable does not mean correct. These are development examples, not independent protected results.

One practical observation is that example memory sometimes caused the model to discuss or repeat the supplied examples instead of answering the new question. For example, in seed 511 its final response to the development question about the opposite of “big” repeated the training examples about “tall” and “young.” The same seed's response to a question about a cat discussed several animals and their sounds. These cases are not enough to establish a general causal effect of memory; the exact wording and model behavior should be considered in the next design. The combined system's final opposites responses were credited 0/4 under the locked rule, whereas with memory disconnected 3/4 were credited. Because that is a very small development sample and the parser cannot interpret all prose, it is a diagnostic observation, not a reliable estimate of memory's effect.

The six-sentence language-loss probe rose from a mean 1.8485 nats per predicted token at the parent to 1.8589 and 1.8596 for the two final combined candidates. It is too small to characterize general retention. The unchanged model contained 134,515,008 neural parameters; each candidate updated the 3,540,096-parameter final layer. Both arms completed 48 optimizer steps per seed, 192 in all, using paired current examples. At the final stage combined inference memory serialized to 706 bytes. Development used 632.3 seconds and 510,147,283 bytes of new study and log storage; final evaluation used no compute. The study stayed within its 30-minute and 4 GB limits. These totals exclude the existing model and dependencies.

AutoResearch's required development phase passed 61 unit tests. A targeted development-only audit checked split membership, stored response parsing, matched current experience, parameter counts, optimizer histories, all 12 checkpoint tensor hashes and their parent chains. No completed fit or unit suite was repeated. All original weights remain preserved. The original development run and checkpoints are `runs/autoresearch/20261211-035558-436325` and `runs/LM-N01`. The protected roster remains unopened by model evaluation. This study is closed at development; its AutoResearch adapter cannot provide the usual complete-test `verify` archive because no protected evaluation was run.

The next study should better support natural answers and distinguish response-format or memory-context problems from learning. Development can first examine whether examples can be presented without the model simply continuing or discussing them, and whether a scoring method can judge useful natural answers. Retain task diversity and earlier-capability checks, but do not extend this diagnostic into an indefinite investigation or select rules on protected answers.
