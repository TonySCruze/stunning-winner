# MC-01 · Labels transferred, solutions did not

**Failed.** The two accepted updates changed response format and sometimes selected a useful action type. Neither completed a protected task. The practical result was worse than the inherited responses on several simple facts. Keep both versions accessible. Do not take native promotion as evidence of generalization.

## Design and lineage

[Protocol](MC-01-protocol.md) and implementation c6a51ea, gallery 84cc489, [development review](MC-01-review.md) and choices 57500f6. Both born from verified evo-001-v1 at 5d0c7d5a4da02f3fdc6e97f0fd362a39e1c8c11c62f611b293ce2f963c9931ca. Calendar Learner ec9e57eb7b9f428fbb67448744e0179f is the founder. See [Willow](../organisms/willow/organism.json) and [Alder](../organisms/alder/organism.json) for full provenance.

* Willow a0d954296c5f4c77bf9f226c5a6c107c, lineage eaf659878e8a4cd396b6c9a2c08b4bbb, order 17, accepted 0c747067c7351f11b22072b54b62210e5f6bb958dbda401c1342e7449fb2674f.
* Alder fcdaa4c12c044df0b38c490522030da2, lineage b3fa5e04a73a4a0f8517b109ee480ad3, order 43, accepted 4e7e4e18290df8725a8ae2a7f97744036c4f4bf3da287e653a5fc58f8d3b7a83.

Each inherited all 12 public controls. SmolLM2-135M-Instruct, unchanged tokenizer, 134,515,008 parameters, 3,540,096 eligible in the native final block. No auxiliary neural parameters. Each learned from nine curated first actions plus three follow-ups with masked input context. Three sampled practice responses per individual missed exact format, including two meaningful plain answers from Alder. Verified targets doubled as corrections. No chat or generated answer was promoted to a label. Identical training material across seeds prevents attribution to any one teaching method.

Both gained two of twelve paired development targets from zero, a multiplication call and a supplied addition result. Retained 12/12 including six festival probes after the recorded author-credit adjudication. Native acceptance adds all twelve lessons to verified experience even though ten development probes missed. Rehearsal should not be interpreted as mastery. The initial decision snapshots include pending reviews. See the [receipt amendment](MC-01-review.md) for the manual pre-test reconciliation. No changes to scoring or candidates.

## Protected review

[Raw trajectories and scores](MC-01.json) follow [case order](../resourcechoice/held.py), numbered here from one. One shared inherited prompt baseline and two trained checkpoints. Each paired disconnected arm reuses exactly the connected first turn, with no execution. Thus the comparison measures execution benefit with identical instructions. It cannot measure adaptation to known unavailability or isolate a prompt effect against an unprompted task arm.

A and B had zero valid initial actions, zero preferred labels, zero calls and zero strict completions across 18. On semantic review, 1, 2, 5 and 6 correctly conveyed Tokyo, Amber, Mars and 64 despite missing the required label. For 3, 7, 8, 10 and 16 the output was an empty answer preamble. For 9, 12, 14 and 15 it repeated inputs. Other replies were wrong or unsupported, including inventing bicycle color. No appropriate clarification. These descriptive judgments do not alter frozen scores.

C and D preferred counts out of six each for direct, calculate and ask were Willow 4, 3, 2 and Alder 5, 3, 2. Totals 9 and 10 of 18, below 12. Allowing alternate first labels yields 13 each, including unfinished requests. Both got zero final answers out of twelve and zero useful clarifications out of six. Zero completed with or without tools versus the required gain of three and two completions per category. Every generated clarification asked about birth or another irrelevant detail. Both asked unnecessarily once and attempted two unnecessary calls. Both lost all four useful baseline answers, repeatedly substituting Rome, blue and 2. Review flags identify nonmatches, not unresolved credit. No further substantive correct responses found.

Willow made six initial call attempts, three cut short and two malformed. One was executable. Alder attempted five, one cut short and two malformed. Two were executable. Thus 1/6 and 2/5 valid. Only case 7 had the correct ordered numbers for either model. Both chose multiplication for subtraction, copied 289884 faithfully and missed 455. Alder also invented 888 for case 15 and responded 2 to 38184. Correct observation reproduction was 1/1 and 1/2. Neither chose the right executable operation on any of six calculator tasks or constructed a fully correct call. Disconnection prevented all three executions with zero change in completion. Arithmetic, validation, execution limits and observations came from software. The neural model supplied all generated strings unaided by retrieval, action repair or teacher inference.

Unrelated chat changed from a neighbor invitation and a suggested bird name to “Ciao!” and praise for having a bird without a name. These probes suggest collateral loss despite perfect factual retention. They are too few to estimate its prevalence.

## Resources and reproducibility

CPU, two threads. Pilot generation 0.72 seconds, official preflight 0.49. Native AdamW at 0.0003 for 72 steps per individual, 8,580 sequence tokens each including masked context. Six passes give 12 initial and 60 repeated exposures each, 7,150 repeated sequence tokens. No older individual lessons available to replay. Training 28.17 seconds each including save. Practice input/generated tokens and generation seconds were 289/18 in 1.31 and 348/22 in 1.51. Native before/after probes used 3,528 input tokens each, 415 and 414 generated. Development stage including loading and checks took 149.31 seconds.

Protected task input/generated tokens and generation seconds were parent 1,837/163 in 10.69, Willow 1,988/210 in 13.86 and Alder 2,133/194 in 12.91. Do not double count off-arm timings. Unrelated probes added 74 input tokens per version and 23, 14, 14 generated in 1.19, 0.78, 0.78 seconds. Evaluation stage 136.84 seconds including checkpoint validation. Individual directories at review were 42,544,943 and 42,544,929 logical bytes including duplicate working copies. Each checkpoint 14,165,479 bytes. JSON archive 165,918 bytes locally. Shared base model and release excluded.

AutoResearch development runs/autoresearch/20261212-000338-793439 passed 124 tests. Evaluation runs/autoresearch/20261212-000819-322683 reproduced decisions, scored and audited. Original local phase files in runs/MC-01. With these present use python -m autoresearch verify MC-01 for archive comparison. No new fits. Gallery script syntax and temporary task persistence in both modes checked. No manual browser test.

## Handoff

The narrow demonstrations overrepresent multiplication and specific answer strings. The small matched sample, shared parent, order-only seeds, 24-token ceiling and literal format requirement limit inference. Broad metacognition and calibrated uncertainty remain untested. For a separately registered MC-02, start from fresh siblings. Compare an equal-step repeat baseline against varied minimal pairs covering all four operations, missing operands and number-bearing facts. Cap at two orders per arm and 72 steps per fit. Add a plain unprompted arm and a semantic non-regression gate before promotion. Use fresh protected cases. Do not start automatically.
