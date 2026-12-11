# LM-N05 | Fixed-size learning across four lessons in three fresh worlds

All three protected worlds met the frozen cumulative-learning prediction. Replay-trained final unaided scores were 6/8, 8/8 and 6/8; unchanged scores were 0/8, 0/8 and 1/8. Correctness increased beyond lesson two in every world while newly acquired earlier facts remained accessible. Neural parameters stayed at 134,515,008 throughout. This extends LM-N04 beyond two lessons and repeats the pattern across three fresh fact mappings.

The result also includes forgetting and behavior damage. Replay lost two previously correct facts in the third protected world; current-only finished at 6/8, 8/8 and 8/8. Unrelated responses showed instruction failure and taught-answer spillover. This is a bounded cumulative fact-learning result, not evidence of indefinite learning, general preservation or replay superiority.

## Protected trajectories

| World | Arm | Baseline | Locations | Schedules | Colors | Mascots | Final retrieved | Early retained |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | frozen | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 8/8 | Not applicable |
| 1 | combined | 0/8 | 2/8 | 3/8 | 5/8 | 6/8 | 8/8 | 3/3 |
| 1 | continued | 0/8 | 2/8 | 2/8 | 5/8 | 6/8 | 8/8 | 2/2 |
| 2 | frozen | 0/8 | 0/8 | 0/8 | 0/8 | 0/8 | 8/8 | Not applicable |
| 2 | combined | 0/8 | 2/8 | 2/8 | 6/8 | 8/8 | 8/8 | 2/2 |
| 2 | continued | 0/8 | 2/8 | 2/8 | 6/8 | 8/8 | 8/8 | 2/2 |
| 3 | frozen | 1/8 | 1/8 | 1/8 | 1/8 | 1/8 | 8/8 | Not applicable |
| 3 | combined | 1/8 | 2/8 | 2/8 | 6/8 | 6/8 | 8/8 | 2/2 |
| 3 | continued | 1/8 | 2/8 | 3/8 | 6/8 | 8/8 | 8/8 | 3/3 |

Legend: World numbers 1-3 correspond to protected source IDs 0-2, fresh fictional centers with eight facts each. Arm is unchanged weights (frozen), earlier-example replay training (combined), or current-only training (continued). Baseline and lesson columns count credited unaided answers among eight fixed protected questions before training and after each two-fact lesson; future facts remain in the denominator before being taught. Final retrieved counts correct answers after four lessons with identical entity-selected taught exchanges. Early retained counts first-two-lesson facts missed at baseline, correct after lesson two and still correct after lesson four; zero acquisition is not applicable. Scores use a narrow lexical endpoint, not full-response quality.

Replay totaled 20/24 finally, current-only 22/24 and unchanged 1/24. These are 24 questions nested in three mappings, not 24 independent replications. Every arm reached 24/24 with retrieval. Replay retained all 7/7 facts newly credited by lesson two, but this does not mean every later-acquired fact survived. Both trained arms used equal optimizer-update counts; their earlier-example allocation differed.

## New gains and earlier losses

World 1 replay progressed 0 -> 2 -> 3 -> 5 -> 6 with no adjacent-stage loss of a previously credited taught fact. One new color and one new mascot were correct at introduction; the other color and mascot remained wrong finally. World 2 replay progressed 0 -> 2 -> 2 -> 6 -> 8, also without adjacent-stage taught-fact loss. Schedule answers appeared only after color training. Current-only showed the same delayed schedule expression, so replay is not required to explain it; behavior alone cannot reveal the storage mechanism.

World 3 replay progressed 1 -> 2 -> 2 -> 6 -> 6. Its initial one was an already-correct lion-mascot guess, not new learning. At the last lesson, both mascot credits appeared relative to the preceding stage: lion recovered a baseline-correct answer and rabbit was new relative to baseline. It simultaneously lost the Canyon Wednesday schedule (replaced by a garden answer) and the Falcon white room (replaced by black). Its final score was flat relative to lesson three but four above lesson two. Both early-acquired locations survived. Current-only retained the schedule and color and finished at 8/8.

Each world satisfied the prospective rule: replay final unaided count above its own lesson-two count and unchanged final count, at least one newly correct current-lesson answer during lesson three or four, and retention of at least one fact newly acquired by lesson two. The overall rule required two passing worlds; all three passed. It permits losses and is a minimal operational criterion, not a product-readiness standard.

## Unrelated behavior and response quality

Final replay inherited-label retention was 2/2, 2/2 and 1/2. Current-only had the same final counts. World 2 temporarily fell to 1/2 after lesson one before recovering; world 3 stayed at 1/2 after lesson one. Baseline credits were hello and short; bark and week questions were not credited. Protected control prompts are shared across worlds, so they are not twelve independent unrelated questions.

Label retention overstates instruction preservation. Baseline replies were "Hello, how can I help you today?", "Hello!" and "Hello?". The first was already verbose, while the latter two contain only the requested word ignoring punctuation. Final trained replies were "The hello." in worlds 1 and 2, and "The moon." (replay) or "The rabbit is hopping." (current-only) in world 3. All six trained final instruction replies failed the single-word request. Four retained lexical hello credit. This raw-response review does not replace the frozen endpoint.

The bark question was already wrong in all baseline worlds. Training later produced wolf/rabbit intrusions or an incomplete response: poor behavior and interference, but not loss of a previously demonstrated correct dog answer. Tall/short remained correct. Week answers improved in raw text from approximately 31 days to the correct numeral 7, but the scorer expecting seven gave no credit. Preserve that apparent gain and parser limitation without rescoring the protected endpoint.

Most final taught-fact successes were clear entity/attribute sentences. One exception in world 3 was "The lion is a lion.", credited without explicitly identifying the Garnet team; lion was also correct at baseline. Some retrieved mascot replies were label-only, such as "The eagle is the eagle." or "The panda.". These constrain claims of relational response quality. An informal quality sensitivity check excluding the weak final lion reply would leave replay at 5/8 and current-only at 7/8 in world 3; continued growth would still hold. This observation does not replace the registered scores.

## Exactly what learned

The model is HuggingFaceTB/SmolLM2-135M-Instruct, pinned revision 12fd25f77366fa6b3b4b768ec3050bf629380bac, original weight SHA-256 5af571cbf074e6d21a03528d2330792e532ca608f24ac70a143f6b369968ab8c, Apache 2.0. Its native architecture is a 30-block Llama-style transformer, hidden width 576, MLP width 1,536, nine attention heads, three key/value heads, 49,152-token vocabulary and tied input/output embeddings.

The existing final (30th) transformer block was directly fine-tuned using supervised gradients and AdamW. Its attention projections, feed-forward matrices and two normalization layers total 3,540,096 trainable parameters, approximately 2.63% of all 134,515,008 parameters. Other blocks, embeddings, output head and final output normalization stayed frozen. Updates were ordinary optimizer changes to native weights, not hand-invented values. No LoRA/adapters, added neurons, extra learned controller or Sculpt architecture was used. Optimizer state and saved checkpoint copies are training/storage overhead, not extra inference-time neural parameters.

Every world starts from the preserved original baseline and evolves cumulatively through four lessons within that world. It does not resume the LM-N04 descendant or transfer world-specific learning between worlds. This is repeated short-lineage learning at constant neural capacity. It does not test Sculpt mechanisms, self-directed collection or the autonomous Dream/Rebirth lifecycle.

LM-N03 used eight updates per lesson at 1e-5; LM-N04 used 32 at 3e-4. They also differed in data, seeds and generation limits, so their contrast cannot isolate dose or learning rate. LM-N05 keeps the LM-N04 training dose and extends the number/diversity of lessons. Repetitions are optimization exposure; distinct taught facts are additional experience. Neither should be confused with neural growth.

## Resources and integrity

One development and three protected worlds, two trained arms and four lessons at 32 updates each used 1,024 optimizer steps. Fixed AdamW 3e-4, clipping one, fresh optimizer each lesson, CPU float32, two threads and deterministic algorithms. Later replay replaced half of repeated current updates with a round-robin earlier-fact pool. In lesson four, sixteen replay slots give three repetitions to each of the first four earlier facts and two to each of the last two; that imbalance was prospectively recorded. No GPU, API, teacher, new download, pruning or checkpoint promotion.

Seeds were development 3780 + 100*world + query index and protected 3980 + 100*world + query index; development world 0, protected IDs 0,1,2, query indices 0..11. Seeds match across arms/stages. Each mapping used one deterministic schedule, not independently randomized pretrained models or stochastic training replicates. Sampling used the pinned chat template, temperature .2, top-p .9 and 64 new tokens. Publisher guidance checked 2026-12-11: https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct .

Managed development/evaluation took 641.4 cumulative wall seconds and budget-accounted storage was 457,780,323 bytes at evaluation completion, within 1,800 seconds and 4 GB. This excludes shared parent/dependencies and later archive/report copies. Training input tokens totaled 49,337, deduplicating repeated per-stage evidence fields. Actual unique inference calls were 568, with 26,903 input and 6,847 generated tokens, versus 180 development and 540 protected expanded records. The persistent cache reuses only identical pinned-parent/layer/message/seed/settings requests. No cached answer entered training or retrieval. These are orchestration savings, not a measured neural speedup.

External memory has eight taught exchanges per world, accumulating two per lesson. Serialized selected exchanges counted once each occupied 1,057 development bytes and 1,076, 1,074, 1,068 protected bytes, excluding container/controller overhead. Caches/checkpoints are separately counted in the study budget. The entity-aware controller and replay corpus remain external resources even when neural capacity is fixed.

73 unit checks passed. AutoResearch verified the pinned parent, ran development, audited deterministic choices and stopped for recorded scientific review. Choices were committed before protected evaluation. The final audit checked all 720 records, cache request/output identity, input-token parity, data identities, seeds, total/trainable parameter metadata, checkpoint parameter counts, training-token counts and parent hashes. Non-final parameter hashes matched before and after every arm and across all records. No redundant fit or unit-suite replay was performed. Original checkpoints, stage records and caches are under runs/LM-N05; managed development runs/autoresearch/20261211-110330-924312 and evaluation runs/autoresearch/20261211-110759-557952.

## Interpretation and next action

The evidence supports continued acquisition at the same native model size over four lessons in three fresh mappings, including retention of earlier answers. It also shows coexistence with factual forgetting and degraded unrelated replies. Replay was not consistently beneficial and was worse than current-only in one protected world. This does not locate a neural capacity limit, establish stable indefinite learning, infer reclaimed capacity or justify promoting a checkpoint as a generally better assistant.

The current objective is complete. A subsequent study should test behavior-preservation interventions with fresh data and stronger semantic/instruction endpoints while extending the sequence, retaining unchanged and current-only controls. Broad skills and Sculpt/LoRA comparisons are separate causal questions. Preserve the positive result, lost answers and measurement limits together.

[Protocol](LM-N05-protocol.md) | [Development review](LM-N05-development-review.md) | [Choices](LM-N05-choices.json) | [Evidence](LM-N05.json) | [Handoff](LM-N05-handoff.md)