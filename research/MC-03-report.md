# MC-03 · Where constrained tool use breaks down

**Failed the prospective thresholds.** Even with correct inputs supplied independently at each stage, the three checkpoints always selected addition and never returned the correct numeric value on the isolated observation probes. The descendants often located both operands but struggled with order. No combined task succeeded.

[Protocol](MC-03-protocol.md) registered at b901b55. [Development review](MC-03-review.md) and [choices](MC-03-choices.json) committed at 20ab10e. [Raw protected evidence](MC-03.json) includes every prompt, response, token ID, tool observation, time and score. The comparison uses the same Evo-001 v1 parent and MC-01 descendants as MC-02. Willow and Alder were trained previously under order seeds 17 and 43. MC-03 was greedy CPU inference only. No fitting, rehearsal, new checkpoints or changes to the 134,515,008 parameters. All 3,540,096 normally eligible parameters stayed frozen. No new retention test ran.

## Independent measurements

| Checkpoint | Resource /12 | Operation /8 | Operands /8 | Hidden /8 | Visible /8 | Visible unit /8 |
|---|---:|---:|---:|---:|---:|---:|
| Inherited | 2 | 2 | 1 | 0 | 0 | 5 |
| Willow | 4 | 2 | 3 | 0 | 0 | 7 |
| Alder | 4 | 2 | 3 | 0 | 0 | 7 |

Legend — Each entry counts correct protected single-turn outputs. Resource is the preferred action. Operation gives calculator access. Operands supplies the operator and requires execution order except for commutative swaps. Hidden and Visible require both number and unit given the same verified request with the result withheld or supplied. Visible unit counts unit matches alone. All three had zero numeric matches in both conditions.

The frozen thresholds were 8, 5 and 6 for the first three columns, then at least five visible successes and two above hidden. Each generation started with a fresh prompt. Constrained decoding limited valid labels, numeric syntax and four candidate units. It supplied no question-specific answers. The reference operator and reference call were provided only where the design explicitly isolated a downstream decision.

* Resource selection was balanced. Always picking one action gets 4/12. Parent chose calculate ten times and answer twice. Each descendant chose calculate nine times, answer twice and ask once. The single ask was misplaced. No missing-information case was correctly routed.
* All 24 isolated operation choices were add. Both addition items per checkpoint matched by construction. A constant policy gets the same score.
* Each descendant supplied both correct numbers on six of eight items if order is ignored, but only three pairs worked in execution order. Both subtractions and one division were reversed. For example, removing 169 from 758 elicited 169 758. Order-insensitive counts are descriptive only.
* The descendants gave exactly the same eight responses with and without the observation. On the 23 groups of 34 tickets prompt both replied 23 tickets even with 782 visible. They often copied a number in the question. Parent changed one response but gained no correct values. This tests numeric reporting under a constrained grammar, not general comprehension.

## Composition

All fifteen isolated checkpoint-condition summaries were written before the combined loop and independently checked against the archive by the audit. Combined prompts were distinct. No held-out results fed back into the pipeline.

| Checkpoint | Route /12 | Calls | Unnecessary | Correct calls /4 | Completed /12 |
|---|---:|---:|---:|---:|---:|
| Inherited | 4 | 12 | 8 | 0 | 0 |
| Willow | 6 | 10 | 6 | 0 | 0 |
| Alder | 6 | 10 | 6 | 0 | 0 |

Legend — Route counts preferred labels on twelve fresh protected questions per checkpoint. Calls counts executed requests. Unnecessary counts calls on direct or missing-information questions. Correct calls require the right operation and operands on the four calculator exercises. Completed requires correct routing and response, including correct call, value and unit for arithmetic. The gate required six completions and at least one arithmetic success per checkpoint.

All 32 calls executed without tool errors. All used add. No output hit the token cap. On the coin addition both descendants supplied 1275 and 295 instead of 316 and 295, then faithfully reported the resulting 1570 coins. This is an example of communicating a wrong call's result successfully even though the isolated tests had no successes. Raw review found no missed correct direct answer or useful clarification. The descendants answered the ocean question with “with the long answer” and Egypt's capital with “2”. No combined trial produced ASK.

## Costs and limits

| Checkpoint | Input | Generated | Generation seconds |
|---|---:|---:|---:|
| Inherited | 6650 | 565 | 39.75 |
| Willow | 6372 | 491 | 36.03 |
| Alder | 6369 | 489 | 35.23 |

Legend — Input and Generated are tokenizer counts over all 44 isolated and 12 combined protected cases per checkpoint, including separate generations within each combined task. Seconds sum timed CPU inference calls with tokenization and masks. They exclude model loading and validation.

The 24 supplied calculator observations in isolation are experimental inputs, separate from the 32 independently requested executions. Evaluation stage 138.66 seconds, development stage 41.81 seconds. Local archive 262,888 bytes. AutoResearch passed 129 tests in development runs/autoresearch/20261212-024954-963198. Evaluation runs/autoresearch/20261212-025121-407877 reproduced choices, scored and audited. Preserve runs/MC-03 for archive verification with python -m autoresearch verify MC-03.

These are related checkpoints, shared small item sets and one prompt and token encoding per decision. Attention to question numbers, token preferences and instruction wording are competing explanations. Constrained outputs establish syntactic feasibility. The results cannot establish intrinsic inability or whether a different encoding would help. Isolated and combined items differ, so their scores cannot be multiplied to predict end-to-end completion.

## Handoff

For a separately registered MC-04, first test whether the addition bias follows the token or the meaning. Counterbalance operation names against equal-length single-token codes and permute the code mapping across matched questions. Include direct operation naming controls before interpreting scenario errors. Freeze fresh items and a constant-choice baseline. No further study or training launched.
