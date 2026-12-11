# H4-P04 | Switching protected old answers but learned few conflicts

December 10, 2026 · [Protocol](H4-P04-protocol.md) · [Rate lock](H4-P04-choices.json) · [Per-seed evidence](H4-P04.json)

**The joint prediction failed.** The externally supplied context bit restored every original prediction, including six errors. This gave 234/240 correct on return versus 117/240 when forced to keep using the adapted route. The training was identical. Switching helped retrieval by design.

On 153 conflicting triples the model answered both ways correctly 14 times. The prespecified equal-world mean was 9.32%, below 50%. The adapted route gained 14 changed answers on conflicts relative to freezing but lost 29 on the 87 nonconflicting triples. Overall changed accuracy fell from 84/240 to 69/240. Thus the small gain on conflicts did not improve overall performance. The study cannot establish autonomous cue discovery, durable retention or general rule mastery.

Each primary paired gain was 9.32 percentage points (95% t interval 4.40 to 14.25, ten worlds, nine degrees of freedom). The three comparisons overlap. With the full channel, a constant route cannot give two answers to one input. The channel-loss rule froze, freezing solved no changed conflicts, and every correctly changed conflict was also correct on return. Under channel restriction, restoring the channel itself can distinguish contexts.

## Held-out scores

| Condition | Route | Both | New conflict | Changed | Return |
|---|---|---:|---:|---:|---:|
| ID | genuine | 9.32% | 9.32% | 28.75% | 97.50% |
| ID | sham | 0.00% | 9.32% | 28.75% | 48.75% |
| ID | freeze | 0.00% | 0.00% | 35.00% | 97.50% |
| ID | rule | 0.00% | 0.00% | 35.00% | 97.50% |
| IDC | genuine | 13.06% | 13.06% | 27.92% | 97.50% |
| IDC | sham | 11.09% | 13.06% | 27.92% | 89.58% |
| IDC | freeze | 3.98% | 3.98% | 24.58% | 97.50% |
| IDC | rule | 3.71% | 3.71% | 24.17% | 95.83% |
**Legend.** ID changes observed starts and dynamics. IDC also restricts the channel. Route identifies the switching or control strategy. Both and New conflict give the percent of conflicting held-out triples solved under both rules or under the new rule, respectively. Changed and Return cover all 24 withheld inputs after adaptation and after restoring the environment. Each percentage averages ten worlds equally without penalty.


## World-level checks

| Seed | Conflicts | Both | Changed | Return | Both under restriction |
|---|---:|---:|---:|---:|---:|
| 601 | 14 | 1 | 7 | 24 | 2 |
| 602 | 16 | 1 | 5 | 24 | 3 |
| 603 | 15 | 2 | 7 | 22 | 2 |
| 604 | 16 | 2 | 7 | 24 | 4 |
| 605 | 15 | 1 | 7 | 24 | 2 |
| 606 | 13 | 3 | 10 | 23 | 1 |
| 607 | 17 | 0 | 6 | 23 | 1 |
| 608 | 16 | 2 | 7 | 24 | 1 |
| 609 | 14 | 0 | 7 | 23 | 2 |
| 610 | 17 | 2 | 6 | 23 | 2 |

**Legend.** Seed identifies the fresh world. Conflicts counts observed inputs requiring different answers among 24 withheld triples. Both counts conflicts answered correctly in both environments with genuine switching. Changed and Return count correct predictions out of 24 after adaptation and after switching back. The final column repeats Both with six channel coordinates during adaptation and changed scoring. All other counts use the full channel. No penalties apply.

## Execution and review

Astra 6.2 High designed the protocol and approved 0.001 after reviewing seeds 501–510 (534/1,200 versus 256 at 0.01). Protocol commit 5a89369 preceded development and b61493a locked selection. AutoResearch v0.1 passed 40 tests, refit, direct simulation audit and exact replay. Astra 6.2 High reviewed the interpretation and approved the negative archive. Preserve this negative result without further tuning.

Two CPU workers used two threads each. Each fresh parent trained for 480 batches of 128. Each adaptive fit used 40 batches of 64. The two cue settings shared one fit per episode, using 1,099,032 neural scalars including 15,884 trainable copies. Controls stored 1,083,148. The privileged rule trained 16,384 only under restriction. No external retrieval or teacher served predictions. New checkpoint files total 128,864,000 bytes. The full P04 folder occupied 129,029,133 bytes. Stage wall times were 69.03 s for parents, 13.25 s for development, 15.19 s for evaluation and 20.55 s for replay. See the JSON for all seed timings and hashes.
