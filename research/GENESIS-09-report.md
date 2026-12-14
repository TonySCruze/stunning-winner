# GENESIS-09 | Premature completion

The [prediction](GENESIS-09-protocol.md) failed. Retain GENESIS-06 epoch three as the reference. Both settings use the same routing mechanics with different requests, tool descriptions and outcomes. One held-out item per setting and one seed limit generalization. No promotion.

## What happened

GENESIS-06 finished 16/16 jobs in 29 attempts. GENESIS-09 finished 8/16 in 46. Efficient pairs declined from four to two of eight. On separate supplied confirmations the parent continued all four times and the descendant replied Done all four times. These are prompted acknowledgements. No extra actions executed on completed tasks.

- Depot completion declined from 8/8 to 5/8. Four jobs saw a premature Done after lookup. Three recovered with correct placement. Both assignments in the described rejection pair triggered a lookup, wrong placement and two further searches.
- Library completion declined from 8/8 to 3/8. The descendant placed both visible returns immediately and guessed one missing assignment correctly. On five other jobs it said Done 17 times despite pending check-in. Both supplied histories ended with four premature acknowledgements each.
- In all, 21 premature Done responses across nine jobs versus none for the parent. This exploratory count uses saved assistant responses in runs/GENESIS-09/test.json. All invalid actions were Done. No truncations. [Recorded outcomes](GENESIS-09.json).

## Intervention and limitations

The final MLP received one confirmation and three original rehearsal examples per update. The two initial [practice replies](GENESIS-09-practice.json) attempted placement again, earning -1 each. The next four earned +1 for Done. Environmental feedback changed the first-token loss only on these six practice turns. All began with completed jobs. Supervised rehearsal included pending tasks but no autonomous practice penalized saying Done on them. The combined changes cannot establish a unique mechanism. Next teach paired pending and confirmed states in identical settings, reward valid continuation while pending and penalize premature Done. Track both error directions before considering promotion. Keep protected jobs out of teaching.

[Training measurements](GENESIS-09-probabilities.json) record baseline and every update. First six rows per snapshot give probabilities for the first Done and tool-opening tokens. The next eight groups of three compare lookup and place name tokens under the native tool prefix on visible, missing and retrieved prompts respectively. Done outranked tool opening on all six by update two. Lookup first outranked place on a visible prompt at update four, reached five of eight by six and ended at two of eight. Missing-label lookup preference fell to one of eight at update 13 and recovered to eight at 19. These are conditional training diagnostics. No earlier epoch received held-out scoring.

## Resources and verification

Verified GENESIS-06 epoch three on Qwen3.5-0.8B text, 752,393,024 parameters, 11,010,048 trainable. Seed 3909. CPU float32 three threads. AdamW 0.00001. 24 updates, 72 rehearsals and 24 supervised terminal examples (1,935 target tokens including end tokens), plus six practice replies. Fit including practice and probes 226.60 seconds. Evaluation parent then descendant 282.17 and 324.30 seconds, 15,019 and 23,592 input tokens, 874 and 724 generated tokens, including separate stop probes. Local study 132,668,257 bytes excluding shared files and runner logs. Preserve [all three checkpoints](GENESIS-09-choices.json) under runs/GENESIS-09. Earlier startup exited before generating results. Batch two succeeded.

218 tests passed. AutoResearch development 20261214-003310-275148, evaluation 20261214-004339-045843 and verification 20261214-005459-722148. Replay rescored logged actions and checked hashes without regenerating.
