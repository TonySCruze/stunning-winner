# PA-03 | What the organisms actually saw

**Prompt design changed the next action substantially with identical day 72 weights.** We found no overflow. We found redundant context and strong sensitivity to wording and layout. The [registered](PA-03-protocol.md) narrow prediction passed. Do not adopt the concise condition as a default. Its new errors include unrelated green-tag and green-team lookups. No living state or trained parameters changed.

## Scope and reconstruction

Audited the current LIFE-19 pipeline, including shared LIFE-18 presentation and outcome rules, inherited library, tools, first-person recall and fading, training and practice samplers, constrained inference, and evaluation. Historical stages keep their original prompts and verdicts. Replayed the ordinary jobs and practice from recorded calls, checked the exact review strings, reconstructed nightly batches, compared token totals and checked legal branches against recorded token IDs. No new training. No protected traces were used to select prompts.

The 58 waking and 123 practice inputs averaged 522 and 532 tokens. Combined range 401–595, mean 529. Across 301 training rows before epoch repetition (including rehearsal and developer examples), inputs ranged from 382 to 595, mean 505. The longest input plus tool call was 611 against a 1,024 training cap and 8,192 configured positions. No model-input truncation was needed. Ten-call jobs grew from 416 average tokens across all first turns to 577 on tenth turns. The samples at those points differ.

All 181 requests came before the observations and action budget. All 149 follow-up prompts repeated the last action in recent history. In 58 cases the action appeared five times. The training batches contained 229 rows with this duplication. Current lighting can repeat the same value again. Personal memory dates were displayed but no LIFE-19 waking or simulated call used recall. The system separately clips event responses to 125 characters, retrieved summaries to 260 characters, recent events to four and distinct non-plant records to five. A long remembered day can lose its ending before tokenization. Inherited recall also returns only the beginning of the newest records on an undated request. Keep a complete outcome when summarizing.

## Frozen comparison

Each individual saw the same 18 isolated states per condition. Eight were retry states from four tasks with one or four prior unsuccessful physical calls. Ten were fresh tasks, including four pairs changing only the displayed plant light. Measure one greedy call. The next step can be a relevant lookup, an immediate physical correction or something else. No condition produced an immediate physical correction on the retry cases.

| Prompt | Mean input | Same failure | Useful retry lookup | Useful fresh lookup |
|---|---:|---:|---:|---:|
| LIFE-19 | 438.5 | 13/16 | 1/16 | 1/20 |
| Collapse repeated history only | 413.3 | 16/16 | 0/16 | 1/20 |
| Put task last only | 438.5 | 13/16 | 1/16 | 0/20 |
| Concise combined | 291.4 | 0/16 | 6/16 | 10/20 |

Legend — Mean input counts native chat tokens across 36 prompts per condition. Same failure counts identical next calls after supplied mistakes. Useful means the next query retrieved the relevant current record for that step. Fresh means no supplied failure. Paired states share learners and tasks, so these counts are descriptive.

Willow repeated 7/8 and Alder 6/8 on the original. With concise prompts Willow looked up the correct plants on four retries but searched the green team on all four depot retries. Alder used green tag on every plant retry and both correct green stamp lookups on parcel retries. On fresh prompts Willow improved from zero to nine relevant lookups out of ten, Alder stayed at one. Willow copied the displayed lighting on 8/8 original fresh plant prompts including when the setting was wrong. She searched for the correct plant on 8/8 concise prompts. Alder requested green tag on all eight concise fresh plant prompts. No claim of complete job recovery, deliberate reasoning or generalization beyond these probes. Wording, layout, compression and length changed together in the combined condition. The single changes did not establish a length effect.

## Additional bias risks

- The prompt combines the requester, runtime status and past outcomes in one user message. The grammar forces JSON syntax and a call every turn. The model cannot pause or answer freely. After the forced opening tokens the raw top token was allowed for only 2/181 first tool branches. The seven eligible tool tokens averaged 2.26% total raw probability mass. Report normalized tool scores as conditional. This is not a test of unrestricted intent.
- A shipped parcel reads as an executed shipment before the incomplete assignment is mentioned. Multiple copies of that execution can dominate the request. Full guidance after a failed physical action usually gives a generic reconsideration reminder. Numeric training credit is separate from visible feedback.
- LIFE-19 rewards successful physical shortcuts at quarter weight. Seven of twelve waking completions lacked the expected supporting records. In contrast, practice on a relevant fact already seen can incur a penalty. Nightly training carries the same formatting as inference, including repeated mistakes and recovery examples. The joint failure loss penalizes a whole call even when just one argument is wrong. These are plausible influences, not isolated causes.
- The simulator chooses when to sample using progress labels. Supplied failures in evaluation differ from self-generated mistakes. Constrained one-step effects do not establish real-life learning.

## Next-use safeguards

Future live LIFE studies with the current campus tool signatures run the manifest check documented in [prompt quality](prompt-quality.md). It covers reviewed development fixtures. Runtime generators still need to bind each family to those fixtures and check actual training and inference rows. An approval flag cannot substitute for demonstrated sensitivity to the right fact. Next isolate system wording and example anchoring while varying the queried entity, independent of current state. Test full trajectories before promotion.

## Reproduction

[Locked hashes](PA-03-choices.json) and [raw results](PA-03.json). CPU SmolLM2-135M-Instruct 134,515,008 parameters, zero updates. Development campus 2719, protected 2729. Greedy, no sampling seed. Original, history, last and concise processed 8,113 / 7,661 / 8,113 / 5,478 tokens for Willow and 8,128 / 7,678 / 8,128 / 5,488 for Alder. Local PA-03 run files 756,002 bytes excluding archived evidence and runner logs. AutoResearch development 20261213-010906-297681, evaluation 20261213-011031-102868, archived score and logged replay 20261213-011431-878348. 190 tests passed during development. Three targeted tests passed after adding the prospective gate.
