# LM-N11 | Formatting instructions on the current organism

**The presentation prediction failed.** The final N10 organism was compared with itself under one fixed formatting instruction. Its weights stayed unchanged. The instruction did not produce numbered steps or bullet lists on the protected tasks, and a longer explanation remained repetitive. All three learned festival answers remained correct in both conditions.

## What changed

The procedural answer changed from separate prose statements to a paragraph using First, Next and Finally. Both gave the correct three actions, but neither produced numbered steps. The picnic answer stayed a single sentence listing all three items instead of bullet points. Both simple-fact answers were identical clear sentences.

The draft-versus-final explanation improved in content. Without guidance it contradicted the supplied definition by calling a draft finalized and ready to share, and ended mid-sentence at the token cap. With guidance it stated the supplied distinction correctly, but repeated it three times. Presentation was poor in both. The unrelated Hamlet answer improved from "The Bard." to "The author of Hamlet is William Shakespeare." The former is a correct conventional name, not a factual loss; the latter is clearer.

Against the prospective rubric, none of the four protected formatting tasks earned a higher presentation score with correct content. No protected presentation regression or content loss occurred. All six protected retention checks were correct in both arms, including three learned festival mappings and Berlin, Shakespeare and Au. Across the four formatting tasks, content correctness increased from 3/4 to 4/4. These few hand-reviewed answers do not establish a general accuracy gain.

Development also exposed a risk: the guided procedure used numbered steps but invented a key and extra actions. This is why organized formatting alone was insufficient for success. Neither development condition preserved all source details reliably on that task.

## Scope and evidence

Parent: final N10 checkpoint 69afe00ea46b1c5e0a614750a66922a819bacc85042d7a4517e5bb8b4bbf04e2. Source content hash matched before and after generation and during archive audit. All 134,515,008 neural parameters were unchanged; zero training updates, no retrieval, no new descendant and no promotion. Default tokenizer system instruction was preserved; guidance was appended to the user message. Seed 11, CPU two threads, greedy decoding, 160 new tokens maximum. Only the unguided protected draft explanation hit the cap.

There were four development generations and twenty protected generations. Raw assembled prompts, responses, cap flags, token counts, time, peak process memory and individual content/presentation review reasons are in [the archive](LM-N11.json). Review was by Codex with target and arm visible, with no blinded or independent second rater. The subjective rubric and small task set limit generalization. There was one fixed instruction and no prompt sweep or changes after development.

Protocol/code were committed before development (b318e12). The 103-test suite passed. Development choices and review were committed before evaluation (2386d1e). AutoResearch evaluation re-derived choices and audited the paired roster, unchanged parent, prompts, budgets and labels; the scientific pass flag is false. Original raw local records were compared with the archive before publication. [Protocol](LM-N11-protocol.md), [development review](LM-N11-development-review.md).

## Decision

Keep the N10 organism and current default prompting intact. Do not adopt this instruction as a demonstrated formatting improvement. Prompting alone showed isolated clarity/content benefits but did not reliably improve requested structure. Training on verified examples with rehearsal is a reasonable subsequent option, requiring its own bounded protocol and factual-preservation checks. No such training or further study was started in this round.

Measured generation costs (excluding model startup, checkpoint checks and reviewer time):

- dev: 4 generations, 340 input tokens, 166 output tokens, 7.81 seconds; peak process working set 1,436,213,248 bytes.
- test: 20 generations, 1536 input tokens, 497 output tokens, 25.71 seconds; peak process working set 1,435,496,448 bytes.
