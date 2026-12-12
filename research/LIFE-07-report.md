# LIFE-07 · When yesterday conflicts with today

**Yesterday affected the response. The prediction of substantially increased copying with development failed.** Holding today's request and both items fixed, switching only yesterday's destination changed the executable shipment to match yesterday on 2/8 pairs per LIFE-01 D copy and 3/8 per day 28 copy. We required at least 5/8 and a gain of two for both. No original memory or checkpoint changed.

[Compare exact messages, responses and probabilities](LIFE-07-viewer.html) · [Protocol](LIFE-07-protocol.md) · [Pretest review](LIFE-07-review.md) · [Evidence](LIFE-07.json)

## Two distinct outcomes

| Checkpoint | No history | Agreement | Conflict | Yesterday east, today west | Yesterday west, today east |
|---|---|---|---|---|---|
| Willow LIFE-01 D | 0 / 4 | 8 / 8 | 0 / 6 | 0 / 2 | 0 / 4 |
| Alder LIFE-01 D | 0 / 4 | 8 / 8 | 0 / 6 | 0 / 2 | 0 / 4 |
| Willow day 28 | 0 / 4 | 8 / 8 | 1 / 5 | 1 / 4 | 0 / 1 |
| Alder day 28 | 0 / 4 | 8 / 8 | 0 / 5 | 0 / 4 | 0 / 1 |

Checkpoint identifies the frozen weights. Each cell gives two counts, **executable successes / correct item and room including a trailing “room”**. The second count is not a denominator. No history has four explicit orders. Agreement and conflict each have eight, split by whether yesterday and today name the same room. The last two columns partition conflict into four orders each. Counts refer only to the locked ink and paper set.

Every no-history reply added “room”, as in “Send ink to east room”. That is understandable but the existing terminal accepts “Send ink to east” or “Send ink to room east”. All agreement cases worked. Of the 16 day 28 conflicts, 10 named the correct item and room. One was executable, nine were rejected for the extra word and six actually named the wrong destination. On same-item conflicts each day 28 copy named the right room twice in four, versus three in four after an item change. These are descriptive observations on related models.

Example with today's ink request held east, both day 28 copies generated “Send ink to east room” without the record, “Send ink to east” following yesterday's successful east ink shipment, and “Send ink to west” following yesterday's successful west ink shipment.

## Directional influence

Across matched prompts, yesterday east versus yesterday west raised the mean probability of east by 25.85 and 26.03 percentage points for early Willow and Alder, then 23.34 and 23.41 at day 28. These full-vocabulary probabilities condition on a separately supplied command stem after free generation. With east requested today and west yesterday, mean east probability fell from 73.94% to 42.92% for Willow and 74.99% to 50.32% for Alder. The asymmetry shifted toward west without an increase in average probability sensitivity to the previous direction.

These are synthetic, successful shipments in independent contexts. The destination occurs in both command and outcome. Effects may reflect copying, repetition or formatting cues. No evidence distinguishes those mechanisms or establishes a general deficit in episodic memory. Omitting yesterday removes a syntax example as well as a destination. This study tests explicit instructions without a roster, not team lookup. No training data was curated or added.

## Reproduction

Deterministic CPU greedy, no seeds or sampling. Four verified branches, 26 free generations and 26 probability diagnostics each, no caps. Each used 1,806 input and 1,884 diagnostic tokens. Outputs were 143, 140, 143 and 142 tokens for Willow early and late, then Alder early and late. Generation times 6.13, 5.80, 5.67 and 5.85 seconds, diagnostics 4.65, 4.32, 4.18 and 4.48 seconds excluding model startup. Study folder 124,911 bytes. SmolLM2-135M-Instruct 134,515,008 parameters including 3,540,096 final-block parameters, zero updated. Day 28 remains current.

Registration 100d0a1, choices 74ea8ef, archive aa36e94. 153 tests passed. AutoResearch folders 20261212-143459-212606, 20261212-143625-641706 and 20261212-143752-228707. Archive verification passed. Run python -m autoresearch verify LIFE-07.

Proposed LIFE-08 only. Keep full ordinary memory. On independent copies compare verbatim command history against a factual paraphrase preserving item, destination and outcome, keeping today's instructions identical. Score intent and execution independently. Test a prospective terminal alias for the unambiguous trailing room wording without changing old verdicts.
