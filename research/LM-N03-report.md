# LM-N03 | Retrieval explains the measured recall; training adds no accuracy

The protected unchanged model answered 4/4 facts correctly when supplied the same retrieved lessons as both trained candidates. Replay-trained and current-only models also answered 4/4. All three progressed from 0/4 before lessons, to 2/4 after locations, to 4/4 after schedules. The paired final training contribution was zero correct answers. The prediction of a positive training advantage failed; execution and integrity auditing passed. This resolves the missing control from LM-N02 within this small task: weight updates were unnecessary for the observed assisted recall.

| Model weights | Final with retrieval | Final without retrieval | Earlier facts retained with retrieval | Inherited labels retained |
| --- | ---: | ---: | ---: | ---: |
| Unchanged | 4/4 | 0/4 | 2/2 | 2/2 |
| Replay-trained | 4/4 | 0/4 | 2/2 | 2/2 |
| Current-only trained | 4/4 | 0/4 | 2/2 | 2/2 |

Legend: Model weights identifies no updates, current-plus-earlier replay updates, or current-only updates. Final columns count credited answers on four protected fictional-library facts after two lessons, with identical entity-selected taught exchanges or with retrieval disconnected. Earlier facts retained counts location questions credited after lesson one that remained correct after lesson two. Inherited labels retained counts two unrelated questions credited before training that retained credit after both lessons, with no retrieval supplied. Counts measure the frozen lexical endpoint, not full-response quality.

Earlier facts remained accessible through external memory after new lessons. No arm answered an earlier fact correctly unaided after lesson one, and final unaided recall was zero. Consequently neural retention of newly learned facts was not established; there is no demonstrated unaided acquisition to measure forgetting against. Do not describe the 2/2 assisted result as internalization or long-term neural memory. The unchanged arm did not undergo new weight learning; its comparison measures access to accumulated external lessons.

## Response review and limits

All twelve final assisted fact responses directly and unambiguously named the taught location or weekday. The replay-trained and unchanged responses matched verbatim on these four protected questions. Raw unaided replies invented stores, deferred to websites, or suggested an incorrect weekday. Both inherited labels retained lexical credit, but the cow/milk answer was rambling and confused production with digestion; the scorer found milk later in the response. Credit does not certify a sound explanation. On development only, current-only training received one final unaided weekday credit despite unsupported hours and a later suggestion of another day. Preserve this caveat without changing the frozen scorer or counting it as protected success.

This study uses one development library and one protected library, four facts each, one generation seed per query, two lessons, and paraphrases about already taught entities. It does not measure transfer to new entities, general skills, many-stage continual learning or population uncertainty. Perfect retrieved accuracy creates a ceiling for this endpoint. A zero difference here does not rule out training benefits on harder tasks, efficiency or other schedules. Replay also showed no measured accuracy benefit at this scale. Training changes responses, but changed wording is not proof of useful learning.

## Integrity and resources

AutoResearch develop ran 65 passing unit checks, validated pinned reference files, and stopped for recorded scientific review. Choices were committed before protected evaluation. The evaluation refit the deterministic decision file, then scored and audited all 54 records per split, exact retrieved contexts, paired prompt-token lengths, generation seeds, schedules, unchanged last-layer hashes and trained checkpoint chains. Parent weights and reference fingerprints were preserved. No test wording entered training, replay or retrieval. No fit replay, API teacher, GPU or checkpoint promotion was used.

Each candidate has 134,515,008 neural parameters; 3,540,096 last-layer parameters were trainable in each trained arm and unchanged weights received zero optimizer steps. Both worlds and trained arms used 64 optimizer steps total. CPU float32, two threads, eight AdamW steps per lesson at 1e-5, matched temperature .2/top-p .9, and 150-token generation caps were fixed. Development generation seeds were 1780+i and protected seeds 1980+i for six query indices, matched across arms/stages. One schedule was run, with no independent training-seed replication. External retrieval stored one selected taught exchange per queried fact, up to four available exchanges per world; the entity-aware lookup controller is part of the assistance. Full serialized contexts, storage bytes, input/generated token counts and per-stage training token counts remain in the evidence; repeated training-cost fields must be deduplicated by phase/arm/stage when totaling costs.

The cumulative managed development and evaluation took 644.3 seconds and occupied 113,711,537 bytes of study/log/evidence storage under the budget measurement at evaluation completion, excluding the shared pinned model/dependencies and later archive/report copies. Limits were 1,800 seconds and 4 GB with 1.5 GB free before checkpoint writes. Original checkpoints and logs remain under runs/LM-N03 and runs/autoresearch. The archived negative finding is complete; no checkpoint was promoted.

The next useful developmental question is whether training can acquire a behavior or recall a taught fact without the exact answer-bearing exchange supplied at inference. Establish usable acquisition on development data first, then freeze a fresh multi-lesson retention study. Retain unchanged-plus-retrieval as a standard control and report combined-system gains as well as unaided behavior.

[Protocol](LM-N03-protocol.md) | [Development review](LM-N03-development-review.md) | [Decisions](LM-N03-choices.json) | [Evidence](LM-N03.json) | [Handoff](LM-N03-handoff.md)
