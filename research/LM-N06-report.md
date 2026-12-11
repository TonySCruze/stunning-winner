# LM-N06 | Related practice did not improve two-hop transfer

All final arms scored 48/96 across three protected assignments, exactly the fixed-answer baseline. Related practice beat both controls in 0/3 assignments, so the preregistered prediction failed. The audit and all 75 tests passed.

| Assignment | Frozen | Target only, round 1 | Target only, round 2 | Related, round 1 | Related, round 2 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 601 | 16/32 | 17/32 | 16/32 | 16/32 | 16/32 |
| 602 | 16/32 | 16/32 | 16/32 | 16/32 | 16/32 |
| 603 | 16/32 | 16/32 | 16/32 | 16/32 | 16/32 |

Legend: Assignment is the seed for object mapping and update order. Scores count correct A/B choices on 32 held-out box-room prompts before updates (Frozen) and after each 32-update round. Target only practices two-hop questions. Related replaces half with component-hop questions. The three assignments share a template and vocabulary.

Final related models chose a single letter on all 32 transfer questions in each assignment. Final target-only models either chose a single letter throughout or varied by box-room pair. No final trained model flipped its prediction on any of the 16 paired changes per assignment for each factor (object hop, room hop, or option order). This is a descriptive check on the frozen logits. One interim target-only score was 17/32 and did not persist. First-mentioned objects were always queried, so this protocol tests a narrow form of recombination and would need varied referents to support broader claims.

The eight secondary prompts per lesson all had answer A. This design flaw was recorded at development review and confounds secondary retention scores with response bias. In protected unrelated controls all arms finished at 2/4 in each assignment. Both trained models in 603 and target-only in 601 preserved zero of the two baseline-correct answers while gaining two different ones. Other final arms preserved both. Four constrained prompts provide limited coverage.

Model and budgets follow the protocol. The 134,515,008-parameter SmolLM2 model kept all but 3,540,096 native last-block weights frozen. No external retrieval or teacher. The four seeded assignments (600 development, 601-603 protected, shuffled with world + 100*round) used 512 AdamW updates on two CPU threads. Managed wall time was 362.7 seconds with 227,892,233 bytes of budgeted artifacts. Full per-stage training and prompt token counts and candidate logits are in the archive.

Training input tokens across all assignments: {'target': 18176, 'related': 18208}. Inference input tokens: 69060. No generated tokens.

Development run 20261211-120802-449634 and protected run 20261211-121022-999652 are under runs/autoresearch. Layer checkpoints remain under runs/LM-N06. The next protocol should establish reliable single-hop and seen-template competence on development before interpreting transfer failures, balance the retention probes, and vary which object is queried. This pilot leaves open whether related practice helps when both schedules have learned the basic task.

[Protocol](LM-N06-protocol.md) | [Development review](LM-N06-development-review.md) | [Choices](LM-N06-choices.json) | [Full evidence](LM-N06.json)
