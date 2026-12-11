# LM-N07 | Extra practice after LM-N06

Additional practice passed in these counts of three protected assignments: {'target': 0, 'related': 0}.

| Seed | Arm | Extra updates | Exact | Familiar | Fresh | Controls |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 601 | target | 0 | 32/64 | 32/64 | 16/32 | 2/4 |
| 601 | target | 64 | 30/64 | 31/64 | 16/32 | 2/4 |
| 601 | target | 128 | 32/64 | 32/64 | 16/32 | 2/4 |
| 601 | related | 0 | 33/64 | 32/64 | 16/32 | 2/4 |
| 601 | related | 64 | 41/64 | 32/64 | 16/32 | 2/4 |
| 601 | related | 128 | 41/64 | 32/64 | 16/32 | 2/4 |
| 602 | target | 0 | 31/64 | 32/64 | 16/32 | 2/4 |
| 602 | target | 64 | 32/64 | 32/64 | 16/32 | 2/4 |
| 602 | target | 128 | 32/64 | 32/64 | 16/32 | 3/4 |
| 602 | related | 0 | 35/64 | 32/64 | 16/32 | 2/4 |
| 602 | related | 64 | 35/64 | 32/64 | 16/32 | 2/4 |
| 602 | related | 128 | 35/64 | 32/64 | 16/32 | 2/4 |
| 603 | target | 0 | 32/64 | 32/64 | 16/32 | 2/4 |
| 603 | target | 64 | 32/64 | 32/64 | 16/32 | 2/4 |
| 603 | target | 128 | 32/64 | 32/64 | 16/32 | 2/4 |
| 603 | related | 0 | 36/64 | 32/64 | 16/32 | 2/4 |
| 603 | related | 64 | 36/64 | 32/64 | 16/32 | 2/4 |
| 603 | related | 128 | 36/64 | 32/64 | 16/32 | 2/4 |

Legend: Seed identifies the original LM-N06 assignment. Arm identifies target-only practice or related practice. Updates count additional optimizer steps since the restored checkpoint. Exact is each arm’s original training prompts, familiar queries the alternate object, fresh uses unseen box-room pairings, and controls are unrelated A/B questions. Scores count credited choices.

target, +0. Pooled counts exact 95/192, familiar 96/192, fresh 48/96, controls 6/12. Component exact 0/0, two-hop exact 95/192. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [1, 1, 0] of 48 each.

target, +64. Pooled counts exact 94/192, familiar 95/192, fresh 48/96, controls 6/12. Component exact 0/0, two-hop exact 94/192. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [2, 0, 0] of 48 each.

target, +128. Pooled counts exact 96/192, familiar 96/192, fresh 48/96, controls 7/12. Component exact 0/0, two-hop exact 96/192. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [0, 0, 0] of 48 each.
target lost 1 baseline-correct unrelated probe credits by the final pass.

related, +0. Pooled counts exact 104/192, familiar 96/192, fresh 48/96, controls 6/12. Component exact 54/96, two-hop exact 50/96. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [0, 0, 0] of 48 each.

related, +64. Pooled counts exact 112/192, familiar 96/192, fresh 48/96, controls 6/12. Component exact 58/96, two-hop exact 54/96. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [0, 0, 0] of 48 each.

related, +128. Pooled counts exact 112/192, familiar 96/192, fresh 48/96, controls 6/12. Component exact 58/96, two-hop exact 54/96. Fresh pairs with both answers correct, in option-order, room-hop and box-hop order, [2, 0, 0] of 48 each.
related lost 0 baseline-correct unrelated probe credits by the final pass.

Managed wall time 908.7 seconds, storage 230,978,788 bytes. All 76 unit tests passed, and the evaluation audited the roster and checkpoint chains. Total extra updates 1024. Training input tokens 72,768. Evaluation input tokens 265,752. Forced-choice scoring generated no text. Model size, seeds and schedule are in the protocol.

The assignments share vocabulary and templates. Exact questions are training examples and differ between arms. Fresh answers test a narrow two-hop rule with supplied premises. Related effects combine component practice with reduced direct target practice. No optimizer state was restored.

[Protocol](LM-N07-protocol.md) | [Development review](LM-N07-development-review.md) | [Evidence](LM-N07.json)


## Item-level transition review

After owner review, original saved logits were compared from +0 to +128 updates per question. The registered scores and prediction remain as archived. This review required no additional training or evaluation calls.

For related practice, exact-prompt credits gained 21 and lost 13 (91 of 104 initially credited retained), yielding net +8. Familiar probes gained 20 and lost 20 (76 of 96 retained). Fresh transfer gained 14 and lost 14 (34 of 48 retained). Unrelated controls gained/lost zero (6 of 6 baseline credits retained). The three assignments reuse the same four control questions.

For target-only practice, exact-prompt credits gained 18 and lost 17 (78 of 95 retained). Familiar probes gained/lost 15 each (81 of 96 retained). Fresh transfer gained/lost 7 each (41 of 48 retained). Unrelated controls gained two and lost one (5 of 6 retained).

These are correctness transitions under paired forced-choice prompts. Initial chance-level performance means a formerly correct answer may have been a guess. The transitions reveal behavioral instability, while proving loss of a learned general rule would require stronger starting competence. Aggregate stability and zero observed control losses cannot establish globally negligible degradation.

The owner accepts variable learning gains under acceptably small useful-behavior losses as a project-level development criterion. This interpretation does not alter the study's frozen negative transfer result.
