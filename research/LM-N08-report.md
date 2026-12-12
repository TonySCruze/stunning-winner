# LM-N08 | Published protection methods and combined protection pilot

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

The frozen protection prediction failed for all five registered contrasts. Every adaptation arm retained all 19/19 parent-credited old facts across three worlds. Ordinary training acquired 2/6 new facts, while replay, EWC, EWC plus replay, DER, SI and combined protection each acquired 0/6. Ordinary training lost one of six baseline-credited unrelated answers, while all protection arms retained six. These results show a retention floor on the taught facts and an acquisition tradeoff under this fixed recipe.

| Arm | Old correct after training | Baseline old lost | New correct | Baseline unrelated lost |
| --- | ---: | ---: | ---: | ---: |
| ordinary | 21/24 | 0/19 | 2/6 | 1/6 |
| replay | 22/24 | 0/19 | 0/6 | 0/6 |
| ewc | 20/24 | 0/19 | 0/6 | 0/6 |
| ewc_replay | 21/24 | 0/19 | 0/6 | 0/6 |
| der | 21/24 | 0/19 | 0/6 | 0/6 |
| si | 20/24 | 0/19 | 0/6 | 0/6 |
| combined | 20/24 | 0/19 | 0/6 | 0/6 |

Legend: Arm is ordinary current training, added old-answer replay, empirical-Fisher EWC, EWC with replay, prefix-logit DER, retrospectively calibrated SI, or EWC+DER+SI combined. Old correct counts eight taught facts per world after a fifth lesson. Baseline old lost counts initially credited facts that became incorrect. New correct counts two equipment facts per world after training, from zero baseline. Baseline unrelated lost counts lost baseline-correct answers across three worlds sharing four unrelated questions. Counts are nested in three reused LM-N05 mappings and are not independent question-level replications.

The parent old scores were 5/8, 8/8 and 6/8. Ordinary ended 7/8,8/8,6/8 and learned the first new equipment fact in worlds 1 and 2. Replay ended 7/8,8/8,7/8. EWC, SI and combined ended 6/8,8/8,6/8. EWC+replay ended 6/8,8/8,7/8. DER ended 7/8,8/8,6/8. Every arm kept all originally credited old answers and some improved previously missed old answers. The parent was regenerated under this study seeds and prospective scorer, so changes from the earlier LM-N05 report cannot be attributed to adaptation.

## Design and method scope

All arms restored the learned LM-N05 combined round-four parent, then used 32 identical alternating new-example updates. One development world preceded the three evaluation worlds. EWC with replay controls ran before DER, followed by SI and combined protection because the owner wanted simultaneous methods considered and prior LM-N05 had shown forgetting. The combined arm contains EWC, DER and SI penalties without additional labeled old CE replay. The design tests a single combined recipe. It does not estimate every interaction or show that a method is necessary.

The student remains native SmolLM2-135M-Instruct with 134,515,008 parameters and 3,540,096 existing final-block parameters updated. Empirical Fisher is average squared gradient of mean answer CE over eight old taught examples. Importance is normalized to global mean one and used in a mean quadratic penalty with coefficient 1e5. SI importance is obtained from eight old-experience calibration updates, accumulating negative gradient times actual AdamW weight change, with displacement damping .001, positive clipping and the same normalization/coefficient. Parent weights are restored after calibration. Retrospective SI supplies an approximation to the missing original learning trajectory.

DER preserves parent full-vocabulary logits at the first assistant-token position of an old taught prompt, with mean-squared error coefficient .1. It is a prefix-only adaptation of classifier DER, and old answer prefixes often begin with the same word. This limited target may weakly constrain the later fact-bearing tokens. It does not reproduce full-sequence distillation. Parent targets are static within the new lesson. Single fixed method strengths, normalized penalties and these adaptations substantially limit negative conclusions about the publications.

Replay adds old answer CE every step in addition to new CE. DER adds an old-prefix forward pass. Update counts match, while extra tokens and regularizer/calibration costs differ. All eight old taught exchanges remain available externally for calibration/replay, with no retrieval during evaluation. Auxiliary anchors, importance and logits are training storage, not additional inference-time neural parameters.

## Scoring, validity and review

The prospective scorer accepts seven or numeral 7, requires exactly one target word for the instruction probe, and rejects family alternatives and listed hedges/negation when the target appears. Raw text remains in the evidence. It retains limited synonym and negation coverage and can credit label-only responses. Seeds dev6800 or test7800 +100*world+i are paired across arms. Sampling temperature .2, top-p .9, cap64, CPU float32 and two threads were frozen. The chosen new names and facts are separate from the earlier lessons. New evaluation wording was excluded from training and protection statistics.

New equipment acquisition was zero for all development arms. This limited what could be expected from the fixed follow-up. The protocol had no acquisition-feasibility stop and evaluation proceeded without tuning, with that limitation recorded before opening results. The three old mappings and their prior outcomes were already known from LM-N05, so these are follow-up interventions on learned parents rather than new-world replication.

All 78 unit checks and the final checkpoint/response audit passed. Importance buffers were nonzero and normalized to approximately one on development. A direct analytic check of the actual penalty implementation verified zero loss at the anchor and the expected importance-weighted restoring gradient after a known displacement. The audit verified response roster, recomputed scores, parent layer hashes, 32-step histories and saved parameter counts. Non-final parameter hashes were checked around each complete world run. Original parent files were fingerprinted before loading. No checkpoint was promoted.

An initial scoring-pattern syntax issue was corrected before managed execution. Two startup invocations overlapped and the budget lock rejected one before executing study stages. Its failed manifest was preserved. No two study processes trained concurrently.

## Resources and next action
Managed wall time was 552.6 seconds and measured study/log storage 573,694,380 bytes at evaluation completion, within 30 minutes and 4 GB. Across four worlds there were 896 adaptation updates, 32 SI calibration updates and 32 Fisher backward passes. Adaptation input tokens 63,856, including additional replay/DER forwards. Calibration/Fisher/target forward costs are additional, and not included in that adaptation token subtotal. Actual sampled response calls 448, inference input tokens 17,240 and generated tokens 3,885. Shared model files and archived report copies are outside this storage measurement.

Original checkpoints and protection buffers are under runs/LM-N08. Managed development 20261211-133250-978930 and evaluation 20261211-133623-726596 remain under runs/autoresearch. The rejected startup is 20261211-133250-979201. All empirical results and negative findings are retained.

This pilot provides no demonstrated old-fact protection advantage because ordinary training lost no credited old facts. It also provides no evidence that stacking all three protections helps new acquisition under these coefficients. The next useful development work is a lesson with reliable acquisition and measurable interference plus a small development-only strength calibration, followed by fresh protected examples. SI should be accumulated during that earlier learning trajectory, and DER targets should include fact-bearing positions. Published mechanisms remain candidates under better-matched implementations, rather than permanent components justified by this pilot.

[Protocol](LM-N08-protocol.md) | [Development review](LM-N08-development-review.md) | [Choices](LM-N08-choices.json) | [Evidence](LM-N08.json)

Primary sources reviewed: https://arxiv.org/pdf/1612.00796 , https://arxiv.org/pdf/2004.07211 , https://arxiv.org/pdf/1703.04200 .
