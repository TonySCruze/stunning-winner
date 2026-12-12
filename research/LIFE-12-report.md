# LIFE-12 | Learning when to retrieve a memory

Both trained descendants independently called recall on all eight dated cases each, including four where the record had faded. When the room survived, each followed the returned room on all four orders. Neither day 52 parent chose recall. This is evidence of a learned, narrow ability to initiate and use dated lookup after reloading the final block. The application supplies the date filter and the memory. There is no open-ended search.

**The combined prediction failed.** Neither descendant asked on the four unspecified-room orders. Each guessed east, filling two and repeating the same error on west orders. Earlier success on the development request did not carry over. In the ink case the probability assigned to asking among allowed tools fell from 99.7% to 39.4% for Willow and from 99.3% to 17.7% for Alder. The date and wording changed together, so we cannot attribute this to the verb alone.

## Outcomes

| Independent assessment | Willow parent | Willow trained | Alder parent | Alder trained |
|---|---|---|---|---|
| Direct delivery | 4/4 | 4/4 | 4/4 | 4/4 |
| Recall then ship | 0/4 | 4/4 | 0/4 | 4/4 |
| Ask then ship | 0/4 | 0/4 | 0/4 | 0/4 |
| Recall, ask, ship | 0/4 | 2/4 | 0/4 | 0/4 |
| Correct supplied error | 4/4 | 4/4 | 4/4 | 4/4 |
| Any successful route | 14/20 | 17/20 | 14/20 | 16/20 |

Each column describes a frozen day 52 parent or its newly trained copy immediately after reload. Each of the first five rows counts the required sequence ending in a correct shipment across ink and paper crossed with east and west. The last row includes all filled orders within three calls, including guesses and alternate routes. No stock penalty enters the scores. These are paired cases with repeated prompts.

Willow followed a faded lookup with a customer question and correct shipment on both ink orders. On paper Willow guessed east. Alder always guessed east after a faded lookup. Each parent made 32 shipments, Willow made 25 after training and Alder 26, excluding four supplied errors per arm. The retry result demonstrates correction of a supplied wrong shipment when the request explicitly names the destination. It does not establish recovery from an unaided guess when the room is unknown.

[Inspect messages, tool choices and consequences](LIFE-12-journal.md) or [read the complete archive](LIFE-12.json).

## Intervention and limits

No resident instructor. Developer-authored examples used the depot tools and covered direct orders including unrelated prior examples, dated requests, clarification, missing records and corrections. Each of 44 action targets appeared with and without a short reason. Only constrained action decisions contributed to loss. Training notes do not establish that the model can explain its choices. No practice examples appeared in assessment. Distinguishing irrelevant examples was practiced but not independently scored. No web access, example search, spontaneous practice or delayed retention was tested.

Development used ink west on a new date with “Please send”. Both parents filled two of five and both descendants filled five. The protected assessment used a new date and “Please deliver”. The contexts are closely related. Dated requests can cue a learned rule. Opposite hidden targets with identical initial requests check whether later actions depend on the returned room. No live day passed and no protected history entered training or memory.

## Checkpoints and cost

Keep day 52 active states in runs/LIFE-10. No automatic promotion. To continue a trained branch, pair the corresponding day 52 state with its verified runs/LIFE-12 checkpoint. Day 53 remains February 22, 2031.

- Willow seed 1511, parent c4ba731cd846c876b74ec5aadb2734fb077c2922f60e17b1dde9150b8df1bdac, descendant 027ad3578b9819d9a93d7a4c7c25b38b794e2e6e3506e479b7e5dd92eda38999.
- Alder seed 1523, parent a4448ddc7aac66cf40934cf277595f7049f7d93bfb54fabfe753bd98f006b3d9, descendant 020d2ceefbf22ab5042b3a7aa526892873c98fb4206d1fdae26474056df582e8.

CPU SmolLM2-135M-Instruct with 134,515,008 parameters and 3,540,096 trainable. Per individual 96 AdamW steps, 1,056 action exposures and 238,704 sequence tokens counting repetitions. Cached frozen-layer inputs took 42.29 and 44.44 seconds, final-block training and saving took 72.45 and 69.79 seconds respectively. Combined development and assessment for parent and trained arms used 14,609 input and 1,239 generated tokens in 115.20 seconds for Willow and 14,342 input and 1,228 generated in 114.45 seconds for Alder, counting each identical prompt once per arm and split. Times exclude setup. Local run 57,359,433 bytes, results 664,492 bytes.

166 tests passed. [Protocol](LIFE-12-protocol.md) and [practice prompts](LIFE-12-prompts.json) at 35b72d8. [Development review](LIFE-12-review.md) and [locks](LIFE-12-choices.json) at 341c951. Archive 9ed680a. AutoResearch folders 20261212-183846-810822, 20261212-184502-897602 and 20261212-184853-522061. Scoring, audit and logged replay passed with `python -m autoresearch verify LIFE-12 --replay`.

Proposed follow-up only. Independently vary date and wording on frozen copies to locate the clarification failure. Preserve dated recall as a capability to recheck when development resumes.
