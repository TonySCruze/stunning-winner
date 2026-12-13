# GENESIS-06 | Conditional lookup improved, one parcel unfinished

Epoch three met the [registered criterion](GENESIS-06-protocol.md). The descendant solved four of six paired assignments efficiently versus three for the GENESIS-05 parent. Both placed directly on all four visible labels. Blank-label lookup followed by correct placement rose from two to four of four. The gain was confined to the sand pair. Both made placement guesses on all four prior rejection requests. Each used 21 turns overall. Completion fell from 12/12 to 11/12. No promotion.

The descendant made three wrong placements versus seven. It looked up the assignment after all three. In the failed sand case the request ruled out silver, the model tried ruby, lookup returned bronze, the model tried silver and used its last turn looking up bronze again. New training should pair competing old and current evidence with corrective actions. Include varied descriptions, conflict-free controls and retrieval across multiple turns. Use new examples only. Two parcels with fixed wording and one seed cannot establish general recognition of uncertainty. The intervention combines curriculum, additional exposure and relative loss weighting. [Outcomes](GENESIS-06.json)

## Reproduction

Pinned Qwen3.5-0.8B text, 752,393,024 parameters. Restored GENESIS-05 epoch three by SHA. Final MLP 11,010,048 trainable parameters. Seed 3606. Three passes of 48 lessons, 1,259 target tokens per pass, 36 updates. Lookup token weights doubled before normalization within each batch. CPU float32 three threads. Fit including caching 254.55 seconds. Parent and descendant evaluation used 9,118 and 9,147 input tokens, 555 generated tokens each, 137.37 and 139.44 seconds. Local storage 132,501,188 bytes excluding shared files and runner logs. Keep all epochs. Restore runs/GENESIS-06/epoch3.pt as the final MLP on the frozen Qwen model after verifying [hashes](GENESIS-06-choices.json).

212 tests passed. AutoResearch development 20261213-131112-502384, evaluation 20261213-131928-433014 and verification 20261213-132459-377240. Logged replay rescored saved tool actions without regenerating responses.
