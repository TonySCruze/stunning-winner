# LIFE-01 · Dispatch after verified experience

**The narrow prediction passed.** Willow and Alder learned to issue executable shipments for unfamiliar goods. They still misrouted blue-team orders and never recovered after a failed attempt. There is no evidence here of independent learning from negative feedback.

## What changed

Starting from each individual's Evo-002 recovery block, the organism received a terminal description, current room bulletin, weather, inventory and one work order. It chose the item and room in unrestricted text. Software accepted send, ship or deliver with minor wording variants. It never supplied an assistant prefix, masked tokens, chose a destination or repaired a command. A human-readable room description alone could not ship stock. During the separate 1.31 s benchmark Willow named the correct room twice without executing anything. That distinction limits what completion measures.

Each morning added two units of the requested item. Every executable shipment consumed one. The second attempt included feedback and the updated bulletin. Deadlines closed after two attempts, leaving missed orders in the record. The journal stores orders, actions, prompts, token IDs, outcomes and balances atomically after each attempt. Resume replays the saved prefix before requesting new decisions. A separate protected world per branch starts with matched arrivals and keeps its own consequences. This is continuity of inventory and history, with guaranteed sufficient supply and no future penalty for backlog. Long sessions currently rewrite the full journal and need scaling tests.

## Design and results

See [protocol](LIFE-01-protocol.md), [prompt review](LIFE-01-prompts.json), [locked decisions](LIFE-01-choices.json) and [pretest review](LIFE-01-review.md). Both individuals descended from Evo-001 v1. Their existing MC-01 active blocks and rejected RC-01 decisions remain intact. Exact starting hashes follow.

- Willow, seed 317, de07ee3be4e919eb5cf6680c96a46f1da9e424aaf7d47188f67771d3f70f0e6a
- Alder, seed 431, 822e0764701a6b8cebfd4da868a604350d9b9206b6827c85c6db5e00651b31ce

Each shared four-day baseline scored 0/4. Training used one verified teacher correction per initial day. C repeated those four corrections 12 times each. D repeated them eight times each with eight exposures each to earlier clarification and operation examples. The practice selector drew from a study-local pool. No raw model replies were trained. No online updates followed. Development crossed the item pair on days 5–8. Protected seeds 10317 and 10431 generated new goods and opposite initial layouts. Reassignment occurred after two orders.

| Individual | Arm | Development | Protected | After move | Retry successes |
|---|---|---|---|---|---|
| Willow | A | 0/4 | 0/4 | 0/2 | 0/4 |
| Willow | B | 0/4 | 0/4 | 0/2 | 0/4 |
| Willow | C | 2/4 | 3/4 | 1/2 | 0/1 |
| Willow | D | 2/4 | 3/4 | 1/2 | 0/1 |
| Alder | A | 0/4 | 0/4 | 0/2 | 0/4 |
| Alder | B | 0/4 | 0/4 | 0/2 | 0/4 |
| Alder | C | 2/4 | 3/4 | 2/2 | 0/1 |
| Alder | D | 2/4 | 2/4 | 1/2 | 0/2 |

Individual names the parent. Arm A froze weights, B added automatic previous-episode recall, C used verified teaching and D added rehearsal within the same step budget. Development counts deliveries on days 5–8. Protected counts deliveries on independent days 1–4. After move counts the subset on protected days 3–4. Retry successes count protected second-attempt completions over second attempts. No penalties enter these counts.

D needed a net development gain of two and at least one changed success, no critical loss, then at least two more protected deliveries than A including one after relocation on each seed. Both met this. C also met development eligibility. No original was promoted. All eight branches clarified missing price, chose division and answered Rome, and all missed an exact repetition request. No measured loss or trivia penalty. These four development probes have low sensitivity. Calculator retention and broader language competence remain untested.

All trained protected first attempts named the correct goods. Red orders succeeded 8/8 and blue 3/8 across the four related trained branches. Willow sent wool west even after blue moved east. Alder D sent both goods to whichever room was listed first. The red-room shortcut alone could meet the threshold. The 11 deliveries in 16 trained trials all succeeded immediately. All five failed shipments were repeated verbatim despite feedback. B received six prior-episode excerpts per protected replication without delivering anything. C beat D by one Alder order, insufficient to establish a rehearsal effect. Shared ancestry, tiny samples and item/team coupling prevent broad inference. With matched prompts and no recall in A/C/D the gain supports a supervised weight effect. The study cannot separate situated experience from learning four demonstrations offline.

## Costs and reproducibility

SmolLM2-135M-Instruct on CPU, 134,515,008 parameters, 3,540,096 trainable in the existing final block. Four 48-step fits at 0.0002 took approximately 65.35 training seconds over 20,864 tokens. Across development, probes and protection, 157 generations used 18,356 input and 1,739 output tokens in 104.31 generation seconds with zero caps. These exclude startup, engineering checks and the public benchmark. Local study storage was 170,432,857 bytes including branch checkpoints and duplicate candidate files. The JSON evidence was 439,756 bytes at capture. See [per-arm curves and costs](LIFE-01-costs.md) and [full evidence](LIFE-01.json).

Commits 1e01286 (direction and policy), e897c64 (implementation), f1fc23f (freeze), 45ecc56 (review), 683c7f4 (archive and gallery). AutoResearch logs under runs/autoresearch are 20261212-052442-096766, 20261212-052852-500981 and 20261212-053036-919871. The 143 development tests passed. A separate gallery isolation test and two-day HTTP sandbox resume passed. Archive verification rescored and replayed actions without refitting weights. All 14 stored original checkpoints matched their filenames, species manifest and members verified, and Rowan remained clean. Keep runs/LIFE-01 locally with the original model and organism archives. Git excludes binary weights.

From the EvoMind root run:

    python -m organism_gallery serve --port 8765
    python -m life willow --view D --split test
    python -m life alder --snapshot rc01-recovery --session workshop
    python -m autoresearch verify LIFE-01 --replay

Open http://127.0.0.1:8765/life for archived days or one sandbox day per click. The CLI session advances one day per invocation. The sandbox uses fixed weights. The browser B sandbox includes recall from day two. No further research is running.

## Next decision

Propose LIFE-02 only. Cross item, team and bulletin order independently over eight matched orders per branch. Include paired unchanged requests with reversed room listings and a feedback-withheld control. Require success for each team above the always-first-room baseline and measure second-attempt correction separately. Freeze new protected material. Do not reuse LIFE-01 cases for confirmation.
