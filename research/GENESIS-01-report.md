# GENESIS-01 | Day zero

**GENESIS-01-001** is an isolated research founder with no developmental parent or memories. Its [birth record](GENESIS-01-founder.json) references untouched SmolLM2-360M-Instruct with native chat. The original pretraining and vendor instruction tuning remain inherited. No lineage updates, jobs, tools, gallery release or promotion. The [development choice](GENESIS-01-choices.json) was committed before evaluation and remained fixed. Independent restoration with `python -m genesis01.founder` verified 361,821,120 parameters and zero trainable. Both LIFE-19 active fingerprints and checkpoints still matched PA-04.

## Inherited ability

| SmolLM2 configuration | Answers | Pairs | Extra lines | Seconds |
|---|---:|---:|---:|---:|
| 135M base plain | 3 | 0 | 26 | 13.8 |
| 135M Instruct plain | 7 | 1 | 25 | 13.3 |
| 135M Instruct chat | 0 | 0 | 0 | 14.1 |
| 360M base plain | 11 | 1 | 29 | 33.1 |
| 360M Instruct plain | 6 | 2 | 8 | 32.1 |
| 360M Instruct chat | 15 | 3 | 0 | 19.8 |

Legend — Answers count correct first lines on 32 held-out prompts. Pairs require both answers correct out of 16. Extra lines count prompts with additional nonempty continuation content, allowed after a complete first line. Seconds measure CPU generation and formatting across 16 development and 32 evaluation requests per configuration, excluding load. Shorter answers can reduce runtime.

The founder failed the requirement of 12 pairs and one in every skill. It passed one of two pairs each for word selection, present versus past and dated information visible in text. It passed neither pair for relevance, uncertainty, tool descriptions, rule application or rejection of a failed option. Each skill has only two pairs. The strict score mixes format and comprehension. One founder sentence correctly identified the named person's object but failed the one-word requirement. The 135M chat zero is not proof of zero understanding.

In all four uncertainty trials the founder said unknown, including both answerable cases. It repeated the failed option on all four retry questions. Both rule pairs drew a fixed response across reversal. These tendencies appeared before any EvoMind learning in this lineage. Tests used new words and entities with familiar templates. They do not establish actual tool use, autobiographical recall, training efficiency or forgetting. Selection of the founder is provisional for research only.

## Reproduction

[Protocol](GENESIS-01-protocol.md) and [full outputs](GENESIS-01.json). Deterministic CPU seed 3101, two threads, batch four, greedy, 12 generated tokens maximum, no answer grammar. Native chat includes the tokenizer's default system message. The common plain wrapper uses Question and Answer fields. All 288 responses consumed 12,849 unpadded input plus generated tokens. Parameter counts 134,515,008 and 361,821,120. Local weights 269,060,552 bytes per small model and 723,674,912 per larger model. Weights are ignored by git. Restore files under models/SmolLM2-<variant> from HuggingFaceTB using the exact revisions and SHA-256 values in genesis01/prepare.py. Runner files 316,024 bytes excluding model files, logs and archive.

200 unit tests passed. AutoResearch development 20261213-060515-349476, evaluation 20261213-060726-088985 and archive verification 20261213-060949-772698. Verification checked logged inputs, token decoding, selection and scores. No second generation run. See the [curriculum](GENESIS-curriculum.md) for future stages. Start by testing response format separately from semantic correctness and balancing first versus last, known versus unknown and unchanged versus reversed conditions. Keep the existing training hold.
