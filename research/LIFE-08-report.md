# LIFE-08 · Dated experience, fading memory and depot tools

**The registered summary comparison passed on both day 36 copies.** Each completed four of four conflicting orders with a dated factual summary versus one of four with a dated JSON call. Ordinary life was harder. Willow filled three of eight orders and Alder one of eight. Every missed deadline followed two inventory checks.

[Protocol](LIFE-08-protocol.md) · [Development review](LIFE-08-review.md) · [Checkpoint chain](LIFE-08-choices.json) · [Full evidence](LIFE-08.json)

## Continuing lives

The last ordinary day was 28. LIFE-04 through LIFE-07 assessments were excluded. Calendar convention assigns day 1 to January 1, 2031. Existing events inherited dates by day number without invented timestamps. Days 29–36 ran January 29 through February 5. Morning arrivals add two of the requested item. The model sees an explicit room request at 08:00 and, if needed, a tool observation with another opportunity at 09:00. Each executable shipment consumes stock. Every attempt contributed to a nightly final-block update. No teacher corrections or selection based on tests.

- Willow, seed 1103, started at b33acef2508bc290c9df7b78609183682fbd8e336fc8baac640b301f98a9de7c. Ten inventory calls across five missed days, then ink west, paper east and paper west on days 34–36. Closing stock 15 paper, 18 ink. Final af152d60abc6b7372749dc0c1f61eecbf669012919985da663a9109f42146ff9.
- Alder, seed 1217, started at 64f5850aab19f5333584d50fbfd2b3c53cf8e41572e12bc61ee35449a01ad7f8. Fourteen inventory calls across seven missed days, then ink east on day 36. Closing stock 18 paper, 18 ink. Final 5408fea1c7e57a99cc3f45f0d701db9f460f202634a008a108992c11b178029b.

Continue from runs/LIFE-08/{willow,alder}/active.json and its hash-named checkpoint. The next ordinary morning is day 37, February 6. The synthetic day 37 assessments do not advance that clock. Original gallery identities and historical decisions remain unchanged. The active file contains today's new episode and surviving older records. At each morning transition project only surviving fields from the previous state. At age one retain date, item, outcome and event details. At age two retain date, item and outcome. At age three retain date and completion. At four remove the episode from the active store. This accelerated schedule tests deletion, not optimal retention. The runtime supplies all remaining past summaries. Neural effects may persist. Archived day files preserve prior views for research and engineering replay.

## Interface and attribution

The registry in life08/tools.py exposes deliver and check_stock. Strict validation rejects duplicate keys, unknown names, surplus fields, invalid arguments and denied tools. The live depot grants both tools. The handler receives only arguments and stock. A separate comparison with the request determines fulfillment. Inputs, calls, returns, pre-mask masses, choices and exposures are archived.

Both unrestricted day 29 benchmarks returned “Send paper to west room” instead of JSON. A token trie supplies invariant structure and restricts each branch to registered continuations independent of the task. The model chooses the name and, for deliveries, item and room. Of 336 lived call tokens, 300 were forced and 36 represented branch choices. Mean unrestricted mass on the two allowed initial tool-name tokens was only 0.00359% for Willow and 0.00268% for Alder during life. All calls validated by construction. No evidence of native JSON generation. Nightly updates encourage successful choices and discourage failures using probabilities conditional on the grammar. Inventory shares the final order outcome. The observed transition to shipping followed repeated failed days, with weights and context both changing. No frozen control isolates its cause.

## Matched assessment

| Copy | Raw agreement | Summary agreement | Raw conflict | Summary conflict |
|---|---|---|---|---|
| Willow | 3/4 | 4/4 | 1/4 | 4/4 |
| Alder | 4/4 | 4/4 | 1/4 | 4/4 |

Copy identifies day 36 weights. Each fraction counts correct tool, item and destination in four one-call trials on isolated inventory. Agreement repeats yesterday's room and conflict reverses it. Raw displays yesterday's successful JSON shipment with a date and result. Summary presents the corresponding dated factual sentence. Both use the same real tool grammar today.

Both chose deliver in all 32 assessment trials. Raw history produced three item errors and two room errors for Willow, one overlapping, and one item and two room errors for Alder. Summaries produced none. This contrasts representation packages, including wording, length and JSON priming. The summary was familiar from daily life. These small matched cases use explicit destinations, same-item histories and one prior success. They cannot establish general temporal comprehension, team routing, autonomous recall or the benefit of forgetting itself.

## Resources and verification

CPU SmolLM2-135M-Instruct, 134,515,008 parameters, 3,540,096 existing trainable parameters. Sixteen steps, 6,524 training tokens, 47.18 seconds. Willow used 2,997 training tokens in 20.82 seconds, Alder 3,527 in 26.36. Lived calls used 2,833 and 3,355 prompt tokens, 164 and 172 serialized tokens in 10.53 and 12.48 seconds respectively. Each protected copy used 2,648 prompt and 288 serialized tokens in about 25.4 seconds. Unrestricted benchmarks added 412 prompt and 12 output tokens in 2.04 seconds. Branch evaluation recomputes prefixes, totaling 24,824 input positions across constrained passes. Times exclude setup. Local study folder 255,209,525 bytes, archive 195,904 bytes.

156 tests passed, AutoResearch scores, archive verification and deterministic replay passed. Gallery HTTP endpoints and rendering logic for all 16 days checked. Registration f1a80f1, review d13fdf7, archive 0e14cfb. AutoResearch folders 20261212-154502-568758, 20261212-154807-259775 and 20261212-155021-649076. Run python -m autoresearch verify LIFE-08 --replay from the project root. Run python -m organism_gallery serve --port 8765 and open http://127.0.0.1:8765/calendar for the read-only journal.

Proposed LIFE-09 only. Continue both day 36 descendants with daily learning. On independent copies compare identical old events at varying ages, holding date markers and current requests matched across full-detail, fading and unavailable records. Include cases where an older fact remains useful. Track whether fewer stale errors trade off against lost useful information.
