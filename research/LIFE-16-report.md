# LIFE-16 | Learning from simulated practice

Willow completed all eight waking jobs and Alder seven on days 61–64, March 2–5, 2031. Their seven-tool campus remained persistent. Both made fresh decisions in simulation and received signed feedback on every action. **Quarter-weight practice tied the zero-weight comparison for both individuals. The joint prediction failed.**

[Inspect the 16 waking jobs and 16 simulated trials](LIFE-16-journal.md). The [full evidence](LIFE-16.json) includes each action, response, signed reward and per-exposure loss contribution.

## What they practiced

The scheduler ranked the most recent waking attempt for each job type and key, preferring unresolved jobs, then fewer rehearsals and more recent attempts. It selected one job each night. The organisms chose what to do. The first trial used greedy decoding. The second used temperature 1.6 sampling and up to 550 characters of prior simulated feedback. No action or solution was forced. Both began with copies of closing stock and lights, no personal memory, and the same reliable campus rules and records. Explicit simulation labels separated this experience from waking messages. Practice changed weights but never the living inventory, tray settings or episodic records. This study did not test unreliable dream physics, subjective certainty, spontaneous scheduling or waking recall of simulated events.

- Willow completed 5/8 simulated trials. Its 18 actions received 11 positive and 7 negative signals. It practiced the missed gold stamp job twice on night 61 and failed both times. On night 62 it completed both attempts. On day 63 it looked up the gold stamp and shipped a different item west correctly. That lookup supplied the room again. The remaining practice jobs were rose and mint, both already completed while awake.
- Alder completed 1/8 simulated trials. Its 23 actions received 7 positive and 16 negative signals. It practiced rose every night. Its successful retry on night 62 did not carry over to the waking rose job on day 63. Practice success alone was insufficient evidence of mastery.

In two of eight nightly pairs the second attempt succeeded after a first failure. The state reset, feedback, time and sampling all changed between trials. Neither attempt updated weights until consolidation.

## Feedback and limitations

A correct physical outcome or a first useful current record received +1. Wrong actions, repeated searches and unsupported or irrelevant queries received −1. For example, Willow earned +1 for the gold stamp lookup and −1 twice for sending ink east. Training reinforced or discouraged the selected path through the allowed action tokens. Every simulated action contributed to three updates in each nonzero branch. The live branch assigned one quarter of a waking decision's loss coefficient. This does not imply a quarter of the parameter change or a calibrated confidence.

**One overstrict negative label was identified.** Alder saw the current green rose tag in its night 62 first trial. The retry had the tag in its note and queried the correct green example. The scorer required rediscovery in that trial and marked the lookup negative. The subsequent high setting earned positive credit. The archived weights include the penalty. A [prospective rule](../life16/retry_credit.py) accepts matching plant evidence still visible in a retry, once. Two tests verified that the rule changes just this one label across the recorded practice actions and rejects missing or repeated evidence. It was not applied retroactively. Its effect on performance is unknown.

## Separate campus comparison

| Checkpoint | Willow plants | Willow earlier | Willow total | Alder plants | Alder earlier | Alder total |
|---|---|---|---|---|---|---|
| Day 60 parent | 3/4 | 8/8 | 11/12 | 3/4 | 8/8 | 11/12 |
| Day 64 zero | 4/4 | 6/8 | 10/12 | 3/4 | 8/8 | 11/12 |
| Day 64 quarter | 4/4 | 6/8 | 10/12 | 3/4 | 8/8 | 11/12 |
| Day 64 full | 4/4 | 6/8 | 10/12 | 4/4 | 8/8 | 12/12 |

Rows identify practice loss weight after four nights or the starting parent. Plants counts complete plant, example and light sequences. Earlier counts two each of direct, dated, team and stamp routes. Total counts complete routes across the same 12 isolated jobs. Physical completions matched exact-route counts in every arm. No stock penalty. No simulation note or assessment trace entered learning.

Willow missed both stamp transfers after all three training conditions, always sending west when the records required east. In the gold case both records agreed on east. Alder's quarter-weight copy read red for basil and queried blue. Full weight completed the job. The single-case gain does not establish an optimal weight. Both offline branches learned from the continuing branch's waking trajectory, including older experience replay. The zero branch excluded simulated losses. The comparison isolates their direct contribution on fixed logs, without measuring how independently lived trajectories would diverge. Simulated trials also add exposures and computation.

## Resources and verification

CPU SmolLM2-135M-Instruct, 134,515,008 parameters, 3,540,096 trainable. Base seeds 2111 and 2131 plus day for rehearsal and shuffling, plus 100 times day instead for sampled practice. Prompt fixture seed 2311 and assessment seed 2237. Twelve updates per branch. Each branch used 204 waking and replay exposures per individual. Willow added 54 simulated exposures and Alder 69 in each nonzero branch. Gradient clipping and AdamW shared across conditions.

- Willow used 58,860 sequence tokens for zero and 76,179 each for quarter and full. Shared feature extraction took 49.38 seconds. Fits in zero, quarter, full order took 17.97, 21.14 and 21.82 seconds. Waking, practice and assessment input/output tokens were 5,606/327, 5,474/299 and 27,460/1,776 in 13.49, 12.78 and 76.86 seconds.
- Alder used 58,905 tokens for zero and 82,827 each for quarter and full. Shared extraction took 56.78 seconds. Fits took 19.96, 26.10 and 24.91 seconds. Waking, practice and assessment tokens were 5,606/327, 7,615/359 and 25,792/1,668 in 13.91, 18.98 and 63.88 seconds.

Times exclude setup. Local run 369,692,683 bytes and archive 1,516,780 bytes. [Protocol](LIFE-16-protocol.md) and [prompt review](LIFE-16-prompts.json) at e728886. [Review](LIFE-16-review.md) and [locks](LIFE-16-choices.json) at 33406cf. Archive cb09c48. 178 development tests and two additional credit checks passed. Scoring, audit and logged replay passed with `python -m autoresearch verify LIFE-16 --replay`. Evidence folders 20261212-222818-573668, 20261212-223523-231450 and 20261212-223856-847542.

Continue day 65, March 6, from runs/LIFE-16 per-individual active.json. Preserve all endpoints. The quarter-weight branch was selected before evaluation.

- Willow has 25 paper, 22 ink, mint and basil low, rose and fern high. Checkpoint bd4b861336b42339d71b70c8f10dd0ffd303920d97aab4e3738fa3201a8f73f4.
- Alder has 26 paper, 25 ink, mint, basil and rose low, fern high. Rose remains incorrect. Checkpoint 3446e554eec00d482cee07892d715f11fd65e6bbce88b325da1ec40c11148aef.

A useful next training step is to preserve valid evidence through a retry while checking whether a simulated solution still agrees with current waking records before acting.
