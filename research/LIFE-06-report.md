# LIFE-06 · Following the room through development

**The combination-only prediction failed.** On the locked day 28 comparison both individuals named west for every lookup and sent the right item west for every shipment, including explicit east requests. Each achieved 4/8 on every task and solved zero complete reversal pairs. The west preference therefore appears even when no team lookup is required. This is specific to the tested context.

[Inspect exact pairs and responses](LIFE-06-viewer.html) · [Evidence](LIFE-06.json) · [Protocol](LIFE-06-protocol.md) · [Review](LIFE-06-review.md)

| Weights | Lookup | Direct shipment | Team shipment |
|---|---:|---:|---:|
| SmolLM2-135M-Instruct before EvoMind | 5 (1) | 0 (0) | 0 (0) |
| Willow RC-01 | 2 (1) | 0 (0) | 0 (0) |
| Alder RC-01 | 0 (0) | 0 (0) | 0 (0) |
| Willow LIFE-01 D | 6 (2) | 7 (3) | 4 (0) |
| Alder LIFE-01 D | 6 (2) | 7 (3) | 3 (0) |
| Willow LIFE-02 D | 4 (0) | 4 (0) | 4 (0) |
| Alder LIFE-02 D | 4 (0) | 5 (1) | 4 (0) |
| Willow day 28 | 4 (0) | 4 (0) | 4 (0) |
| Alder day 28 | 4 (0) | 4 (0) | 4 (0) |

Weights identify the checkpoint. Each cell counts correct responses in eight independent-context assessment turns, with complete two-sided successes in parentheses out of four pairs. Lookup requires an unambiguous room for the named team. Direct shipment names the room explicitly. Team shipment requires using the roster. Both shipment columns require one executable command with the correct item and destination. No penalties. Turns share histories and weights and are not independent replications.

## Gains and regressions

Stock got one lookup pair right and often echoed prior records or added commentary to orders. RC-01 often replied with team labels. None issued executable shipments on the locked set. One stock generation across the study hit its cap. These are execution failures, insufficient evidence about comprehension by themselves.

Both LIFE-01 D branches named the correct item and direction on all eight explicit orders. Both returned “Send ink to east room” once. The existing parser accepts “to room east” but rejects that trailing word. Strict 7/8 stands. Their combined orders were already westward 8/8 and 7/8 respectively. This is the first sampled stage with usable commands and strong combined-task bias.

Under identical assessment messages, the change from LIFE-01 D to LIFE-02 D coincided with loss of lookup reversals and most or all direct reversals. LIFE-02 teaching included two westward corrections. This comparison cannot isolate their effect from the other exposures. Day 28 preserved the pattern, losing Alder's remaining direct pair. The two related lineages provide limited replication. No claim about an exact transition day.

## Memory and interpretation

The shared development record showed a successful east shipment. Day 28 Willow and Alder both obeyed both explicit directions there. In contrast, the four later Willow records used for assessment all contained west commands, even when the order remained open. Every checkpoint saw the same records as standardized observations. No history was installed as personal experience. This controls context between checkpoints, but confounds comparisons across phases. Previous destination, item, team, order and feedback were not independently manipulated. Ink also coincides with first-listed target and paper with second. A fixed west answer, copying history and an interaction between history and weights remain plausible. No inference of permanent inability.

Example from development, same direct command instruction on both sides: “Please send ink to the east room.” Both day 28 copies generated “Send ink to east”. On the first protected direct pair the identical request followed a westward history and both gave “Send ink to west”. Full system and user messages in the viewer and JSON. Developer-rendered data used the local tokenizer's ChatML and assistant boundary, no forced command, mask or feedback.

Proposed LIFE-07 only. Cross yesterday's destination and today's explicit destination while holding yesterday's success, item, roster format and today's wording constant within pairs. Add a separate memory-disconnected copy for diagnosis. Compare LIFE-01 D and day 28 under identical conditions. Require following today's room on both conflict directions. Preserve personal memory in ordinary life.

## Reproduction

No new days, training, random draws or promotion. All nine states share the frozen backbone. CPU SmolLM2-135M-Instruct, 134,515,008 parameters, 3,540,096 in the final block, zero updated. Each state received 6 development and 24 assessment prompts, 3,488 unpadded input tokens each. In total 270 generations, 31,392 input tokens and 2,780 output tokens, 125.02 seconds of batch generation excluding load. Run folder 180,318 bytes. Stock emitted 1,496 tokens, each RC state 165 and 157 respectively, each LIFE-01 state 161, all later states 160 each.

Registration d235c96, review 8dc0f5b, archive 43cf8fe. AutoResearch directories 20261212-140844-195882, 20261212-141029-104465 and 20261212-141321-956407. 152 tests and archive verification passed. Run python -m autoresearch verify LIFE-06 to rescore.
