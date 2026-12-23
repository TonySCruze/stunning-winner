# GENESIS-11 | Language learning improved, JEPA added no measured task gain

The registered prediction failed. Both trained arms reached 6/6 fresh protected completions in blocks two and three, and 18/18 cumulatively by block three. The unchanged reference completed 0/18. The language and JEPA arms produced identical action text across all protected checks. Both recovered from the first block's repeated library errors. Neither made a premature stop or requested help. No checkpoint was promoted.

## Protected results

# GENESIS-11 protected results

| Arm | Block | Fresh complete | All complete | Placed | Premature | Repeats | Help | Actions/job | Calls | Tokens |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| reference | 1 | 0 | 0 | 0 | 0 | 20 | 0 | — | 30 | 360 |
| reference | 2 | 0 | 0 | 0 | 0 | 41 | 0 | — | 60 | 720 |
| reference | 3 | 0 | 0 | 0 | 0 | 62 | 0 | — | 90 | 1080 |
| language | 1 | 1 | 1 | 4 | 0 | 7 | 0 | 20.00 | 20 | 59 |
| language | 2 | 6 | 12 | 12 | 0 | 0 | 0 | 2.67 | 32 | 84 |
| language | 3 | 6 | 18 | 18 | 0 | 0 | 0 | 2.67 | 48 | 129 |
| jepa | 1 | 1 | 1 | 4 | 0 | 7 | 0 | 20.00 | 20 | 59 |
| jepa | 2 | 6 | 12 | 12 | 0 | 0 | 0 | 2.67 | 32 | 84 |
| jepa | 3 | 6 | 18 | 18 | 0 | 0 | 0 | 2.67 | 48 | 129 |

Legend: Block is the successive experience block. Fresh complete counts confirmed jobs ended with Done in that block. All complete, placed, premature, repeats, help, actions/job, calls and generated tokens cover all blocks through that point. Actions/job divides calls by completed jobs. Each block has six protected jobs. Fresh timing is not measured separately.

Prediction failed.

### Fresh results by setting

| Arm | Block | Setting | Complete | Placed | Premature | Repeats | Help | Actions |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| reference | 1 | depot | 0 | 0 | 0 | 9 | 0 | 15 |
| reference | 1 | library | 0 | 0 | 0 | 11 | 0 | 15 |
| reference | 2 | depot | 0 | 0 | 0 | 9 | 0 | 15 |
| reference | 2 | library | 0 | 0 | 0 | 12 | 0 | 15 |
| reference | 3 | depot | 0 | 0 | 0 | 9 | 0 | 15 |
| reference | 3 | library | 0 | 0 | 0 | 12 | 0 | 15 |
| language | 1 | depot | 0 | 3 | 0 | 0 | 0 | 8 |
| language | 1 | library | 1 | 1 | 0 | 7 | 0 | 12 |
| language | 2 | depot | 3 | 3 | 0 | 0 | 0 | 8 |
| language | 2 | library | 3 | 3 | 0 | 0 | 0 | 8 |
| language | 3 | depot | 3 | 3 | 0 | 0 | 0 | 8 |
| language | 3 | library | 3 | 3 | 0 | 0 | 0 | 8 |
| jepa | 1 | depot | 0 | 3 | 0 | 0 | 0 | 8 |
| jepa | 1 | library | 1 | 1 | 0 | 7 | 0 | 12 |
| jepa | 2 | depot | 3 | 3 | 0 | 0 | 0 | 8 |
| jepa | 2 | library | 3 | 3 | 0 | 0 | 0 | 8 |
| jepa | 3 | depot | 3 | 3 | 0 | 0 | 0 | 8 |
| jepa | 3 | library | 3 | 3 | 0 | 0 | 0 | 8 |

Legend: Each row covers the three fresh protected jobs for that setting and block. Complete requires placement and Done. Placed counts confirmed moves. Premature counts early Done. Repeats count repeated invalid or rejected actions. Help counts requests for assistance. Actions counts model calls, including failed attempts.

## Cost and representation evidence

The frozen Qwen model with the GENESIS-06 epoch-three MLP had 752,393,024 parameters. The 72 LoRA projections added 2,654,208 trainable parameters, giving 755,047,232 total. Both arms continued their own adapters and optimizer state for 24 updates. Each saw 24 current and 66 replay exposures, totaling 5,702 tokenized language-example tokens including end markers. JEPA used 180 additional view passes and 4,013 view tokens.

Language-only training took 178.25 seconds and JEPA took 388.64 seconds, or 2.18 times as long. Relative to the reference's zero completions, training time per final cumulative completed job was 9.90 seconds for language and 21.59 seconds for JEPA. There was no additional measured completion gain from JEPA to divide its extra 210.39 seconds by. These figures exclude wake, development checks and evaluation. The comparison matches updates and examples, not compute.

Wake inference took 39.97 seconds for language and 39.45 seconds for JEPA, with 42 calls and 301 generated tokens per arm. Development checks took 35.46 and 34.52 seconds respectively, plus 43.81 seconds for the reference. Protected checks took 378.29 seconds across all arms and stages. These checks reused earlier protected jobs for retention, so their call costs include repeated assessments.

The cumulative budget ledger recorded 1,407.13 seconds including a conservative 180-second pilot reservation, and 192,676,989 bytes before the final research archives. The development and evaluation processes peaked at 5,215,440,896 and 5,216,370,688 bytes respectively. Six adapter and optimizer checkpoints remain under runs/GENESIS-11. Shared model files are excluded from incremental storage. The original estimate was 3,247 seconds and 291,102,976 bytes. Both limits were respected.

At the final checkpoint, JEPA's matched cosine was 0.9899 and mismatched cosine was 0.9881. Natural-view spread fell from 0.0465 to 0.0045. This is consistent with near-collapse on the small diagnostic sample. The implementation used four fixed training states for geometry, whereas the protocol specified development states. This limits the diagnostic's independence. Protected traces stayed separate from training and selection. No geometry-based selection or retrospective tuning was performed.

## Interpretation

The model learned the compact action interface and used feedback successfully in these related simulated jobs. The reference largely failed to produce valid actions, so the gain includes learning the interface. The teacher supplied canonical decisions even when the model had acted differently. The result supports continued teacher-guided learning with replay in this bounded setting. It gives no evidence of an advantage from this JEPA formulation, autonomous curriculum selection, freed capacity or indefinite learning.

For EvoMind's long-term development, language-only LoRA is the lower-cost research baseline for this task. The next study should use fresh worlds and seeds before expanding responsibility. If representation learning is revisited, investigate state discrimination and collapse prospectively with a new protocol. Preserve both arms and the GENESIS-06 reference. No species release or active checkpoint changed.

## Evidence

[Protocol](GENESIS-11-protocol.md), [development review](GENESIS-11-development-review.md), [choices](GENESIS-11-choices.json), [development evidence](GENESIS-11-development-evidence.json), [protected traces](GENESIS-11-protected-traces.json), [scored results](GENESIS-11.json), [resources](GENESIS-11-resources.json), [pilots](GENESIS-11-pilot.json).

AutoResearch development 20261222-191137-027876 completed training but stopped at a receipt filename collision. A runner-only correction recovered the same choices without repeating training. Evaluation 20261222-192649-185480 scored and audited the locked outcomes. The archived verification branch and profile were updated after the study. The original study code is in commits 734eee7 and a3bcb34. The method adapts [LLM-JEPA](https://arxiv.org/html/2509.14252v2).
