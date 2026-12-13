# GENESIS-03 | Why GENESIS-02 underperformed

The wording prediction failed. The available evidence supports two distinct problems. The format score exaggerated improvement and the fine-tune favored familiar response patterns over dependable use of the changing fact. No tested setting solved this. No causal evidence here requires verbal reasoning training.

## Recheck of GENESIS-02

On the original 40 questions the registered meaning change of 25 to 23 consists of five gains and seven losses. Twelve correct parent responses ended in punctuation without other prose. Accepting a period or exclamation mark after a correct single word changes joint scores from 11 versus 21 to 23 versus 21. The strict format requirement rewarded punctuation removal. Original new phrasing also changed objects. The new audit crosses the two phrasings on the same facts.

## Matched comparison

Each row below uses the same 40 familiar and 40 unseen-wording questions. Each pair reverses the correct answer. The [protocol](GENESIS-03-protocol.md) specifies the original semantic scorer and the comparison threshold.

| Model | Familiar pairs | New pairs | New pairs with explanatory mappings |
|---|---:|---:|---:|
| Founder | 7 | 9 | 10 |
| GENESIS-02 and reproduced 1 block, 2 passes | 9 | 6 | 9 |
| 1 block, 6 passes | 7 | 6 | 8 |
| Varied, 1 block, 2 passes | 8 | 6 | 9 |
| Varied, 1 block, 6 passes | 7 | 6 | 8 |
| 2 blocks, 2 passes | 9 | 7 | 9 |
| 2 blocks, 6 passes | 8 | 7 | 9 |
| Varied, 2 blocks, 2 passes | 9 | 7 | 10 |
| Varied, 2 blocks, 6 passes | 9 | 6 | 8 |

Legend — Each count is out of 20 two-sided semantic pairs per wording. Varied replaces 120 of 160 training prompts while preserving targets. Unmarked rows use original templates. Last column is an exploratory rescore accepting a sentence explicitly linking the queried color to the correct object. Run python -m genesis03.sensitivity. It leaves the archived scores unchanged.

The archived and rebuilt two-pass branches generated identical token sequences on 80/80 trials. The original first loss reproduced to 0.000001. No evidence of a broken optimizer or a generation change in the reconstruction. Wording diversity, depth and repetition respectively changed registered unseen pairs by averages of -0.25, +0.75 and -0.25 out of 20 across four matched comparisons. None met the prespecified meaningful improvement criterion. This tests reuse of existing examples, not increasing the number of independent examples. Changing depth also changes which representations can adapt.

The founder and archived branch both gave 57/80 content-correct answers under the exploratory rescore. Total complete pairs were 17 and 18 respectively. For named ownership the founder passed 4/8 pairs and the branch 1/8. Identical normalized outputs across ownership pairs rose from two to five. Both got every current-color pair correct. The founder said unknown on 16/16 gap prompts. The branch still said unknown on 13/16. The archived model solved only one gap pair. The deepest six-pass diverse branch improved to three gap pairs but remained at one ownership pair. Effects vary by task.

Teacher-forced answer prediction on original lessons rose from 100/214 tokens to 156 and 188 after two and six passes. Varied two-block training reached 204/214. In contrast, end-token loss on the original one-block fit fell from 0.290 to 0.0028 by pass two. The model learned termination and fitted the teaching examples while transfer stayed weak. These data do not identify a unique internal mechanism. Four entity groups, one seed and narrow paraphrases limit confidence. No training on protected outputs. For the next controlled intervention test larger numbers of independently recombined facts, especially swapping ownership with the question held fixed, and evidence present versus absent without the same omission cue. Keep meaning and format separate.

## Cost and integrity

SmolLM2-360M-Instruct CPU float32, 361,821,120 total parameters, 9,832,320 or 19,664,640 trainable. Seed 3202. Four fits of 120 updates each. Unpadded training tokens per six passes 52,506 original and 53,034 varied, with cached frozen prefix. Fit seconds excluding caching for original single, varied single, original deep and varied deep 58.76, 61.11, 83.46 and 85.23. Generation 44,052 tokens, 288.50 seconds. Local run 630,042,334 bytes excluding runner logs and archive. [Locks](GENESIS-03-choices.json) and [evidence](GENESIS-03.json). 204 tests passed. AutoResearch development 20261213-063709-625946, evaluation 20261213-064439-994110 and logged verification 20261213-065022-797832. No promotion or change to day zero or LIFE.
