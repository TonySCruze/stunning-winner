# Candidate direction: shared meaning and protected learning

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
