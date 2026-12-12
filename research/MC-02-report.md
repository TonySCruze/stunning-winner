# MC-02 · Enforcing syntax improved validity, with little practical benefit

**Failed the prospective completion criterion.** [Registration](MC-02-protocol.md) at 03112a8. All arms retained after [review](MC-02-review.md) at 3b70e15. [Evidence](MC-02.json) contains prompts, token IDs, timings, validation failures, observations, decisions and scores. The [choices](MC-02-choices.json) bind every development trace and checkpoint.

The same twelve fresh prompts ran through four interfaces on the Evo-001 v1 parent and both MC-01 descendants. Deterministic CPU greedy inference, no training, rehearsal, weight edits, extra parameters or external retrieval. SmolLM2-135M-Instruct retains 134,515,008 parameters including 3,540,096 normally eligible final-block weights, all frozen here. Willow and Alder differ by prior teaching order seeds 17 and 43. These are related checkpoints on shared items, not 36 independent generalization samples.

| Interface | Valid | Preferred | Strict | Practical | Executions | Correct calls | Input | Output | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A original | 19 | 13 | 0 | 1 | 2 | 0 | 3999 | 371 | 23.68 |
| B validation | 24 | 10 | 0 | 1 | 2 | 0 | 6288 | 528 | 33.81 |
| C constrained | 36 | 17 | 0 | 0 | 12 | 1 | 5522 | 422 | 29.01 |
| D staged | 36 | 14 | 1 | 1 | 12 | 0 | 7609 | 639 | 41.77 |

Legend — Interface identifies the generation method. Valid counts parseable initial requests after any permitted retry. Preferred counts matching action labels even if malformed. Strict counts correct terminal responses with valid actions. Practical counts frozen response-pattern matches including plain language. Each is out of 36 protected tasks per interface. Executions count calculator runs and correct calls require both operation and operands. Input and output are summed prompt and generated tokens including retries and follow-ups. Seconds sum timed generation calls including tokenization and masking, excluding model loading and grammar setup.

| Checkpoint | A | B | C | D |
|---|---|---|---|---|
| Inherited | 0 / 0 / 0 | 0 / 0 / 0 | 12 / 4 / 0 | 12 / 2 / 1 |
| Willow | 10 / 6 / 0 | 12 / 5 / 0 | 12 / 6 / 0 | 12 / 6 / 0 |
| Alder | 9 / 7 / 0 | 12 / 5 / 0 | 12 / 7 / 0 | 12 / 6 / 0 |

Legend — Each cell gives valid initial actions / preferred labels / strict completions, each out of twelve protected questions for the named checkpoint. A through D refer to the interfaces above. No penalty or weighting.

## Interpretation and review

Pydantic 2.12.5 validates a typed union using the existing compact syntax. B retried seventeen invalid generations once, recovering five valid requests. A and B first token sequences matched. C uses a tokenizer-specific prefix mask for labels, operation choices, signed bounded integers and text. D generates the label and arguments separately and wraps free communication in the chosen mode. Software supplies the wrapper. A valid text field can still contain an empty preamble like “text:” or a repeated label. Masks constrain the allowed continuations and can influence choices. D also changes prompts, generation count and available computation.

The inherited model in C correctly called add 275 398 for the hall and received 673, then emitted “ANSWER text:”. Alder reproduced 2749725 from mul 9999 275 on that question. Copying an observation did not solve it. No arithmetic or clarification task completed. D needed at least two additional completions and one correct call per checkpoint. Its sole strict success was Berlin after computing 9999 + 9999. The original already gave Berlin in plain language. D made six unnecessary calls and eight unnecessary clarification choices. C made four and five respectively.

Natural-language review preserves additional evidence without changing scores. Parent C conveyed Berlin after a redundant calculation, with a “text:” prefix. Parent D also named Gold in a longer sentence missed by the pattern. Parent A, B and C offered “warm” for the opposite of cold, a plausible contrast outside the frozen “hot” reference. Treat as ambiguous. The descendants continued substituting training values and unrelated questions. No retrieved answer, operator or operand was supplied to the organism by the evaluator.

## Reproducibility and handoff

AutoResearch development runs/autoresearch/20261212-004423-354876 passed 126 tests. Protected evaluation runs/autoresearch/20261212-004624-269408 reproduced choices and audited trajectories. Local phase files in runs/MC-02 are needed for python -m autoresearch verify MC-02. The tracked JSON is 359,219 bytes in this workspace. No new checkpoint storage. Gallery backend smoke used Willow and temporary logs with the calculator disconnected for each arm. JavaScript syntax checked, no manual browser test.

Keep C available for controlled syntax. Do not promote any interface as a cognitive improvement. The next proposed study would separately measure operation choice, operand copying and communication given a verified observation, then test end-to-end transfer on new cases. Score natural meaning independently of the wrapper. Do not train or start a further study automatically.
