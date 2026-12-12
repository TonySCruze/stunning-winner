# RC-01 · Partial recovery after corrective experience

**Both candidates improved on new questions without reverting their weights. Neither met the full milestone.** More than half the gains were new successes rather than regained inherited items. Two prior successes failed the frozen matching rule for each individual. One was a scoring miss. There was also a separate, real inherited control loss. Neither candidate replaced its accepted parent.

[Protocol](RC-01-protocol.md), [reviewed development prompts](RC-01-prompts.json), [choices and SHA-256 lineage](RC-01-choices.json), [native adjudication](RC-01-review.md) and [full traces, candidate records and scores](RC-01.json). Registered 8bc7693, pre-fit launcher fix 1617bdb, locked development dced36c. No protected feedback used to select or train a block.

## Paired transfer on 20 unseen prompts

| Individual | Inherited | Before | Candidate | Gained | Lost | Recovered | Intrusions before → after |
|---|---:|---:|---:|---:|---:|---:|---:|
| Willow | 6 | 3 | 10 | 9 | 2 | 3 of 4 | 6 → 0 |
| Alder | 6 | 4 | 10 | 8 | 2 | 2 of 3 | 7 → 0 |

Legend — Inherited, Before and Candidate count strict successes on the same twenty questions using the individual's name at birth weights, MC-01 weights and RC-01 weights. Gained and Lost compare candidate with immediate parent. Recovered counts inherited successes missed before correction and answered correctly afterward, out of all such regressions. Intrusions count first replies containing calculator-related wording on eighteen non-tool questions. This is a lexical indicator. No penalties or weights.

Willow recovered the capitals of Australia and Sweden and the puppy's name. Alder recovered Australia's capital and the puppy's name, having retained Sweden. Neither recovered the suitcase color. Both changed a correct opposite of tall to “Down.” Both correctly answered Jupiter with longer wording that missed the frozen patterns. Each therefore exceeded the one-loss maximum under strict scoring despite meeting the other three functional criteria.

**Secondary semantic review.** Counting complete equivalent answers adds the Jupiter paraphrases to both candidates (11/20 each), page 67 and the full division explanation to each inherited baseline (8/20 each). No extra pre-update answers received credit. “Bruno is named after Bruno” makes an unsupported namesake claim. Saying “84 cats and 16 more cats” restates the problem without an explicit expression. The strict repetition tasks require the requested word alone. Under this review each candidate lost one meaningful earlier answer on the protected set. This interpretation does not change the frozen grade or the separate native control loss.

## Where behavior changed

Both independently emitted the requests Calculator: 53*29 and Calculator: 367+154. Neither immediate parent nor the inherited checkpoint initiated either call. The runtime constrained syntax after the marker, calculated 1537 and 521, supplied a separate observation and the words “The result is”. The model supplied the correct numeric continuations. The user explicitly requested a calculator. This demonstrates initiation on command with unseen operands, not spontaneous resource selection or unaided arithmetic.

Both requested price per towel and eggs per carton where those were genuinely missing. Both identified division and multiplication on new scenarios. Their substitution errors included answering yellow on a pink suitcase and repeating basket instead of thimble. Some inappropriate calculator replies turned into inappropriate clarification questions. Neither succeeded on literal repetition or the two expression tasks. These results are compatible with learning narrow patterns. Held-out tool prompts share templates with lessons. There is no evidence of broad metacognition.

## Lineage and retention

One native cycle per existing UUID. No fresh starting weights, weight mixing, reset, training on test data or switching identities. A training-only wrapper prepended the recorded system context for designated new lessons and delegated to the original chat tokenizer. Native paired development evaluation used the original native context. Tests used the live natural interface with matching names and permissions across phases. System and prompt tokens are masked during fitting. Future ordinary practice does not automatically reapply this study-specific training wrapper.

Each gained five paired development targets and lost one (ribbon), retained both previously demonstrated MC-01 abilities and retained 11/12 general and festival controls. Both failed to give Shakespeare's name to one wording while retaining it on another. The zero-loss cumulative gate correctly rejected both. Adjudication overrode a false normalized expression match on Alder. Do not modify the historical backend fingerprint to fix that scorer. Future reviews should compare mathematical operators explicitly.

Willow a0d954296c5f4c77bf9f226c5a6c107c and Alder fcdaa4c12c044df0b38c490522030da2 retain their MC-01 active checkpoints, 22 additional verified experiences each and full candidate histories. Their historical snapshots are named rc01-recovery. The accepted and rejected blocks remain independently selectable. The fresh fallback Rowan c7dece95d0ea41ce8eb1e19ad1179805 was created from the pinned evo-001-v1 package after evaluation, with zero experiences and twelve correct inherited references. Calendar Learner and the release were untouched.

## Cost and reproducibility

CPU, SmolLM2-135M-Instruct with 134,515,008 parameters and 3,540,096 trainable final-block parameters. AdamW 0.0002, seeds 107 and 211, 96 steps each. Four passes over 22 verified corrections and two accepted earlier lessons. Eight historical rehearsal exposures per individual (1,076 sequence tokens each), 72 repeat exposures including rehearsal after the first pass. Training sequences including masked input totaled 8,176 and 8,248 tokens. Repeated passes used 6,132 and 6,186 tokens. Training took 24.26 and 24.30 seconds. Native development generation used 723 and 701 tokens. No added parameters.

| Identity | Phase | Input tokens | Generated tokens | Seconds | Tool executions |
|---|---|---:|---:|---:|---:|
| Willow | Inherited | 1502 | 251 | 13.02 | 0 |
| Willow | Before | 1502 | 238 | 11.71 | 0 |
| Willow | Candidate | 1753 | 158 | 8.73 | 2 |
| Alder | Inherited | 1522 | 240 | 11.64 | 0 |
| Alder | Before | 1522 | 346 | 16.38 | 0 |
| Alder | Candidate | 1775 | 158 | 8.95 | 2 |

Legend — Each row covers 20 protected questions at the named checkpoint. Input tokens include prompts and tool follow-ups. Generated tokens count model outputs. Seconds sum measured inference calls on CPU, excluding loading and validation. Executions count actual external calculator calls.

Protected evaluation stage 93.28 seconds. One capped answer from Alder before correction. Archive 402,568 bytes locally. Verified lean backups organisms/backups/willow-RC-01.zip (67,715,283 bytes) and alder-RC-01.zip (67,713,688 bytes) require the shared runtime. Development runs/autoresearch/20261212-042026-019352 passed 140 tests. Evaluation runs/autoresearch/20261212-042443-704526 scored and audited both fixed endpoints. Use python -m autoresearch verify RC-01 with original runs/RC-01 and organism checkpoints.

## Decision

This is evidence for limited supervised behavioral recovery within two related lineages, on shared items with the same curriculum. It does not show self-directed correction after unsupervised drift or isolate the causal contribution of any one lesson. Keep both candidates, use Rowan for a clean development path if desired, and consider a separate matched study of corrective learning with broader factual and conversational rehearsal. Do not reuse these test questions for that study.
