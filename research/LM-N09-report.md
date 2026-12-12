# LM-N09 | Three lessons, temporary forgetting and unrelated damage

**Prediction failed.** Three descendants passed development. The last answered six of six protected fact prompts without memory, but intermediate losses exceeded the zero-loss budget. This is three register facts with two related wordings each, one seed and one trajectory.

## Protected observations

Both unchanged conditions earned zero one-word fact credits at every stage. Both trained conditions gained each new pair against that baseline. Probe 0 asks where the collection is stored and probe 1 asks which location houses it.

1. Both Kestrel answers were attic in both trained conditions (2/2).
2. Both Marigold answers were cellar. Both unaided Kestrel answers changed to cellar (2/4 overall). With retrieval only Kestrel 0 changed to cellar (3/4).
3. Both Nimbus answers were garden. Marigold retained both credits and all three lost Kestrel observations recovered to attic (6/6 in each condition). There were no other scored losses or recoveries.

All arms scored 0/3 on unrelated prompts throughout. This floor hides real damage. In order of wet opposite, two plus six and ripe banana color, both trained conditions gave attic three times, then cellar three times, then garden, attic and garden. Every unrelated response was a taught value. The unchanged model gave dry in a correct sentence, a non-answer and an ambiguous green or yellow. See [separate semantic review](LM-N09-review.json). Zero strict deficits cannot establish acceptable preservation.

## Development and costs

CPU seed 9, SmolLM2 Instruct 134,515,008 parameters, 3,540,096 eligible. Operator register feedback supplied the targets. The first attempt gave prose, the next two gave the previous location. Rule-based review suggested practice and then longer practice. This does not isolate the contribution of review, retries or replay. No spontaneous reflection is inferred.

- Kestrel accepted after 24 updates, 1,128 tokens and 5.79 s. Aided prompts added 16 input tokens per arm and took 76 microseconds to construct once.
- Marigold accepted after 24 more, 1,128 tokens and 5.94 s. Added 34 per arm and 62 microseconds.
- Nimbus rejected after 24, 1,128 tokens and 6.82 s for answering attic. The retry from the same Marigold parent passed after 40, 1,880 tokens and 9.32 s. Added 50 per arm and 74 microseconds.
- Total 112 updates, 5,264 training tokens and about 27.87 s including candidate save. Development process peak through each lesson was 1,436,188,672 bytes. Protected process peak was 1,435,435,008 bytes throughout. Shared aided assembly took about 212 microseconds including prompt creation. Added context totaled 200 tokens across arms. Protected inference including checkpoint validation took 59.31 s. Runner charged 230.63 s through audit and recorded 141,955,481 bytes before publication.

[Full evidence](LM-N09.json) includes attempts, hypotheses, step histories, decisions, raw prompts and responses. Run keys give stage, arm and retrieval flag. Checkpoints including rejected fc853da0 remain locally under runs/LM-N09/checkpoints by SHA-256, with duplicate work files retained. Windows memory measurement used psutil 7.2.2. AutoResearch development passed 97 tests and locked choices before evaluation. Evaluation refit and audit passed. No protected feedback entered training.

The current gate misses semantic regressions and overestimates retention from a single development wording. Before further continuation, use several development wordings and independently gate meaning and instruction compliance on controls with demonstrated initial competence. This small demonstration supports short-run acquisition and recovery only.
