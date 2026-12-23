# GENESIS-17 | Practice gains, held-out transfer regression

The registered transfer prediction failed. GENESIS-17 candidate two completed 0/6 held-out audit jobs versus 5/6 for GENESIS-15. Both recognized 4/6 audit success conditions and retained 6/6 earlier actions. The research baseline remains GENESIS-15.

| World | GENESIS-15 complete | GENESIS-17 complete |
|---|---:|---:|
| Lending | 5/6 | 5/6 |
| Assembly | 5/6 | 3/6 |
| Conversion | 0/6 | 5/6 |
| Held-out audit | 5/6 | 0/6 |

Legend: Completion requires a confirmed action followed by Done, or a correct direct conversion answer, within ten turns. Each world has six fresh protected jobs.

## What happened

The continued model improved direct conversion and raised total practice completions from 10/18 to 13/18. Assembly regressed, with repeated requests for incorrect part names among the failures. Audit goal recognition stayed 4/6.

An exploratory trace review found that both models reached a confirmed audit outcome on 5/6 jobs. The continued model repeated the marking action after confirmation on all five, so none met the completion rule. The reference acknowledged all five and prematurely stopped the remaining job. The continued model's remaining job exhausted its turns. This failure is especially relevant to identifying success from actual feedback.

The held-out result cannot establish which training component caused the regression. The harness supplied task tools, outcomes and feedback, and guided examples supplied successful actions. The model chose actions during rollouts. Goal questions measured recognition among alternatives, not independent formulation.

## Development and cost

The baseline completed 3/6 development jobs. Candidates zero, one and two completed 4/6, 1/6 and 5/6. Candidate one was rolled back after five premature stops. Candidate two had none and retained 6/6 earlier actions. All three scored 4/6 on development goal recognition.

The rank-eight multi-layer LoRA and AdamW state continued for 24 updates with seed 4017. There were 47 exposures including 23 replays, with 27 guided, 13 wake, four goal and three retention exposures. The sequences contained 22,137 tokens including end markers. Fit time was 470.72 seconds.

Development used 1,665.28 seconds. The cumulative ledger recorded 3,632.77 seconds and 98,452,539 bytes before final archives. Peak working sets were 10,404,225,024 bytes in development and 5,250,646,016 bytes in evaluation. The 253-test suite passed. One temporary Windows system keep-awake request covered training, review and evaluation through archiving.

## Decision and next direction

Preserve all candidates and the failed verdict. Do not advance the research baseline. Species releases and individual identities remain unchanged.

The next useful direction is to practice recognizing confirmed outcomes alongside gathering evidence and acting. Use fresh, varied training tasks, including already-complete states and direct answers. Test full episodes in a new held-out world. Keep protected traces out of training and selection. No GENESIS-18 study has started.

## Evidence

[Protocol](GENESIS-17-protocol.md), [development review](GENESIS-17-development-review.md), [choices](GENESIS-17-choices.json), [development evidence](GENESIS-17-development-evidence.json), [protected traces](GENESIS-17-protected-traces.json), [scores](GENESIS-17.json), [resources](GENESIS-17-resources.json).

AutoResearch scored and audited the locked evaluation in run 20261223-042714-852292. The profile was archived after the run.
