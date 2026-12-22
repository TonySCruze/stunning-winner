# Candidate direction: shared meaning and protected learning

## Subsequent owner direction

The [GENESIS-11 plan](GENESIS-11-plan.md) proposes LLM-JEPA alongside language training with multi-layer LoRA. This supersedes the earlier deferral for this specific study. The first comparison focuses on useful learning and transfer over successive cycles, with selective forgetting permitted. It excludes pruning, a separate world model and full fine-tuning. Earlier hypotheses and results remain historical records. The plan has not been executed.

Current-priority note: follow [the immediate longitudinal testing goal](immediate-testing-goal.md). Follow-up suggestions below describe historical recommendations, not the active work queue. Original findings and frozen study decisions remain unchanged.

Status: owner proposal and source-reviewed hypothesis, 2026-12-11. This is a research note, not an implemented feature, registered experiment or empirical result. Preserve LM-N03 through LM-N05 unchanged. No new training, architecture replacement or pruning is authorized by this note alone.

## Source check

Randall Balestriero and Yann LeCun, Proving and Improving the Platonic Representation Hypothesis with JEPAs, arXiv:2610.39302v1 (2026-10-29), sections 2, 4 and 7: https://arxiv.org/html/2610.39302v1 .

The theorem assumes a finite world, injective observations, shared positive-pair relations, population optima and uniqueness up to orthogonal transformation. Alignment success does not establish general language equivalence, parameter-efficient fine-tuning or forgetting resistance. Its next-token alignment extrapolation is heuristic. Large experiments include image-model recaptions. These are source findings/limits, not EvoMind results.

Related consolidation source: Kirkpatrick et al., Overcoming catastrophic forgetting in neural networks (2017), https://arxiv.org/abs/1612.00796 . EWC selectively slows updates to weights important for earlier tasks. This is a closer existing mechanism for the shielding intuition, without proving the proposed geological account.

## Owner intuition and scientific translation

The owner compares learning to accumulated geological layers: new experience changes a surface region while older material becomes protected. Preserve the proposed intent: localized plasticity, increasing protection for useful consolidated knowledge, and continued learning under fixed capacity. Neural-layer depth is computation order, not the age of a memory; learning does not automatically bury old facts beneath newly added layers. A concept need not occupy one contiguous region or one transformer block. Age is not a sufficient importance score: rare useful knowledge may be old, and obsolete knowledge can also be old.

Separate two hypotheses. H1: carefully paired descriptions of the same underlying entity/attribute/value/context can improve useful representation learning at fixed resources. H2: protecting measured useful earlier functions can reduce interference while allowing new acquisition. Neither implies the other, and neither is demonstrated by the cited theorem or our current results. The PRH's geometry is not a map from concepts to safely removable weights.

## Connection to EvoMind evidence

LM-N03 isolated retrieval contribution. LM-N04 and LM-N05 demonstrated bounded unaided acquisition using direct final-block fine-tuning of native SmolLM2-135M-Instruct, without LoRA or Sculpt. LM-N05 retained neural size at 134,515,008 parameters and froze everything outside the final 3,540,096-parameter block, yet unrelated behavior degraded. An unchanged backbone therefore does not establish preserved functional access to its knowledge. Representations and behavior need separate checks.

## How to consider this without changing course

Keep the original model, parameter accounting, AutoResearch review gates and current controls. At the next appropriate prospective study, distinguish the contribution of better experience pairs from an explicit preservation intervention, with matched data/updates and separately recorded compute/storage. A small controlled comparison can test standard training, semantic-view consistency, function-preserving consolidation and their combination; this is a candidate design, not a frozen protocol.

Build positive pairs from verified descriptions of the same known simulated fact or event, not merely the same topic. Include entity, attribute, value, context and temporal version in identity. Do not merge negated facts, different entities or genuinely changed schedules. Paraphrases of one sentence are a limited proxy, not proof that the theorem's observation assumptions hold. Keep fresh evaluation wording out of training, replay, pair construction and selection. Avoid trivial identical/collapsed features and verify that distinctions between different facts survive.

For protection, evaluate usefulness and interference on allowed calibration/experience probes rather than assigning immunity based on age or physical layer depth. Preserving old outputs/relations or weighting updates by measured importance are candidates. New learning must remain possible; a frozen model can retain behavior while acquiring nothing. Report new acquisition, prior losses, unrelated instruction/semantic quality and resource costs separately. Use stronger semantic and instruction scoring than LM-N05's lexical endpoint.

For pruning, agreement across views or stability is a candidate diagnostic, not deletion permission. Low activation, low variance or stable geometry need not mean low causal importance. Future pruning trials require preserved recoverable parents, controlled ablation, earlier/new/unrelated behavior checks and subsequent relearning tests. Measure actual structural parameter removal, masking, regrowth and runtime/storage effects separately. Do not infer reclaimed learning capacity from zeroed weights or an equivalent representation after rotation. Count any projection head, teacher, mask metadata or frozen reference costs; keeping the student fixed does not make auxiliary resources free.

## Decision

Retain as a future implementation consideration focused on experience quality and protection of useful behavior. No JEPA replacement, pruning run, LoRA/Sculpt change or new experiment is started. Pruning efficacy and sustained learning remain open hypotheses. A future protocol should define falsifiable benefit and failure criteria with fresh data before implementation/evaluation.

## Deferred design considerations: multitask pressure and simplicity bias

Owner clarification, 2026-12-11: apply these ideas to the next EvoMind testing design while retaining the current fixed-capacity developmental goal. Their immediate application is task/data construction and measurement, not an automatic JEPA replacement or a new pruning rule.

Multitask pressure means fewer candidate representation functions may satisfy all task constraints simultaneously; it does not mean the network necessarily contains fewer features. Construct different tasks that genuinely depend on a shared latent state or reusable relation. Merely adding unrelated facts, repeating examples or rewording one question is insufficient evidence of shared representation learning. For example, a controlled object/location world could support forward lookup, inverse lookup and relation-based questions; all must have consistent ground truth and observable task context. Include cases that distinguish a reusable rule from an entity-to-answer table.

Simplicity bias is a hypothesis about preferred functions/solutions under a particular architecture, optimization and data distribution. It does not guarantee compact semantic features, fewer parameters or better generalization. An easy constant answer or wording shortcut can also be simple. LM-N05's location-answer spillover is a concrete reason to test these shortcuts rather than assuming that simple responses demonstrate useful abstraction.

Prospective primary question: at the same model size and controlled training resources, does pressure from related tasks improve acquisition, held-out transfer and earlier/unrelated behavior preservation? Separate this behavioral question from whether an internal representation is compact or shared.

Candidate design requirements (not the active study queue):

- Retain native SmolLM2-135M-Instruct, 134,515,008 total neural parameters, and the existing 3,540,096-parameter trainable final-block baseline unless a new protocol explicitly changes it. Keep external costs and any auxiliary parameters visible.
- Introduce multiple tasks over common controlled underlying structure, with single-task and multitask controls. Match total updates, training tokens as closely as feasible, label/vocabulary distributions and factual exposure where appropriate. State coverage differences explicitly; a single-task arm lacks some instruction exposure. A blocked-versus-interleaved comparison on identical multitask examples can separately test curriculum effects. Do not attribute their difference to task diversity alone.
- Freeze genuinely held-out entity/relation combinations and counterfactual changes to superficial wording or name/answer correlations. Evaluate represented tasks under new combinations first; transfer to a completely untrained task is a separate endpoint, not the same as paraphrase generalization. Do not use protected data for pairing, replay, selection or probe fitting.
- Retain unchanged, current-only/replay as appropriate and identical-retrieval comparisons. Keep unaided acquisition, per-task transfer, old-answer loss, semantic quality and instruction compliance as separate measures. Fix the known seven/7 and target-echo validity issues prospectively on development data.
- Balance answer classes and include negation/distinction cases where meaningful. Test constant answers and task-template shortcuts directly. Preserve negative transfer: more tasks can increase interference.
- Treat lower effective rank, feature alignment and other geometry as optional diagnostics with fixed data and evaluation procedures. None alone proves compact useful knowledge; low rank may be collapse. A compactness claim needs an explicit complexity measure, retained task distinctions and causal cross-task intervention evidence. Constant neural parameter count alone is not evidence of internal compression.
- Do not add explicit compression penalties, heads or consolidation interventions at the same time without a separate arm identifying their contribution. Start by measuring task pressure and transfer, then justify further mechanisms from the result.

Sources reviewed:

1. Huh et al., The Platonic Representation Hypothesis (ICML 2024), https://arxiv.org/pdf/2405.07987 . Multitask scaling and simplicity bias are proposed explanations for convergence, not a blanket proof of compact representations or retention.
2. Shah et al., The Pitfalls of Simplicity Bias in Neural Networks (NeurIPS 2020), https://arxiv.org/abs/2006.07710 . Simplicity preferences can favor predictive shortcuts and harm generalization.
3. Park, Convergent World Representations and Divergent Tasks (ICML 2026), https://proceedings.mlr.press/v306/park26d.html . Controlled multitask training produced geometric convergence, while some tasks harmed new-entity integration. This motivates reporting negative transfer rather than assuming convergence guarantees adaptability.

Status: testing priorities recorded; no new study ID, training run, pruning action or representation-compactness finding is claimed. A subsequent AutoResearch protocol must freeze exact tasks, comparisons, resource limits and failure criteria before development/evaluation.
