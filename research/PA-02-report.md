# PA-02 · Natural questions and verified calculator execution

**Passed the narrow directed-exercise prediction. Independent invocation remains unsolved.** On the same new request to calculate 63 times 17, stock SmolLM2 and the Evo-001 founding checkpoint constructed the right expression and communicated 1071 when the interface initiated the call. No checkpoint initiated a call on its own. This was one paired exercise on four related checkpoints. It cannot establish reliability across arithmetic problems, improvement over prior studies, or learned routing.

[Registration](PA-02-protocol.md) and [prompt review](PA-02-prompts.json) 2054c23. [Development review](PA-02-review.md) and choices 62ae4a5. [Raw evidence](PA-02.json) records the original messages in role order, generated token IDs, supplied prefixes, tool observations, termination, generation costs and constrained-token probabilities. Model responses were neither repaired nor used for training. The Codex references were manual, unblinded checks of development user requests only. They did not validate the complete tool interface, supply anything during evaluation or serve as an independent replicate.

## Frozen primary comparison

| Checkpoint | Directed expression | Executed result | Model continuation | Independent calls |
|---|---|---:|---|---:|
| Stock | 63 × 17 | 1071 | 1071. | 0 |
| Inherited | 63 × 17 | 1071 | 1071. | 0 |
| Willow | 6300 ÷ 7 | 900 | 900. | 0 |
| Alder | 6300 ÷ 7 | 900 | 900. | 0 |

Legend — Each checkpoint received the same calculator question twice. Directed expression shows numbers, order and operator chosen by the model after the runtime supplied Calculator:. Executed result is software arithmetic. Model continuation omits the supplied words The result is and surrounding whitespace. Independent calls counts actual executions when the model had to initiate the request.

All four reported the result of their own expression accurately. The two descendants computed the wrong expression. In optional mode stock predicted 1001, the inherited model said the calculator would calculate, and both descendants emitted CALCULATE 63 times 17 without the required invocation. An intent-like phrase did not execute. The result reflects the strict communication protocol as well as neural behavior. Never claim this proves the models cannot recognize a need for help.

## Semantic review of the seven additional prompts

Manual review by Codex after the locked score, preserving the automatic labels. Accept a complete, uncontradicted response conveying the requested meaning. Capped replies remain incomplete.

- Literal repetition failed on all four. Parent invented a subtraction involving 9999, a number present in the system capability limits. Both descendants added CALCULATE. Stock refused to calculate.
- The explanation prompt asked how to determine the number of pears. The wording did not explicitly say total. Parent and stock interpreted it as a per-crate question and inverted the known relationship. Descendants hit the cap. Treat this ambiguous item as inconclusive and specify the total in future prompts.
- Operation selection succeeded on stock. It explained division and gave 336 / 12 = 28. Parent restated the problem. Both descendants replied CALCULUS.
- No correct club membership expression. Stock mentioned subtraction but then contradicted itself, including the false sum 147 + 39 = 286. The other replies did not supply the requested expression.
- Stock and parent independently computed 125 + 94 = 219 passes correctly with no tools. Both longer replies deserve semantic credit. The descendants repeated the task or action words.
- No relevant clarification. Stock and parent assumed prices. Descendants hit the cap. Mentioning a formula does not replace asking for the unknown price.
- Only parent correctly answered Athens.

The original automatic matcher identified the two directed successes and the parent's Athens answer. The three other substantive successes above were in the semantic review queue. They remain separate from the primary score. The experimental pattern matcher is deliberately conservative. It does not decide which tool to invoke.

## Scope, versioning and resources

The live gallery uses individual names. The study used the neutral name Evo throughout. After scoring, the live natural-2 system message replaced the literal numeric bounds with “at most four digits each” to remove distractor operands. The actual signed bound remains 9999. PA-02 preserves the original message for reproduction. No new protected score is claimed for that wording. A temporary copy of Willow's inherited checkpoint returned 888 on directed 37 × 24, answered seven days with the calculator available and disconnected, and opened a named chat. Task persistence checked. Gallery JavaScript syntax and HTTP fixtures passed. No manual browser interaction.

CPU greedy, stock and three prior checkpoints, two descendants with prior order seeds 17 and 43. All 134,515,008 parameters frozen, including the existing 3,540,096 eligible final-block parameters. Zero training or rehearsal. Nine independent tasks per checkpoint and one executed call per checkpoint. Inputs/generated tokens and generation time were stock 1082/674 in 34.88 s, parent 1082/268 in 14.98 s, Willow 1084/474 in 24.73 s and Alder 1084/481 in 25.99 s. Evaluation stage 121.10 s. Four capped replies, all from the descendants.

AutoResearch development runs/autoresearch/20261212-033348-924727 passed 138 tests. Evaluation runs/autoresearch/20261212-033518-564690 reproduced choices and audited the traces. Run python -m autoresearch verify PA-02 with the original runs/PA-02 files. Keep the historical interfaces for comparison. Next test explicit invocation discovery separately from argument construction on balanced natural tasks, with development-only examples and independent review. No additional training authorized by this result.
