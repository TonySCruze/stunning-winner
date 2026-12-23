# GENESIS-15 | Recovery from failed tool calls

The registered prediction passed. GENESIS-15 completed 9/9 protected recovery jobs versus 8/9 for GENESIS-14. Both selected 30/30 correct next actions on the protected probes and retained 6/6 actions on each earlier interface. Neither stopped prematurely.

| Arm | Correct | Premature | Redundant | Recovered jobs | GENESIS-14 retention | GENESIS-12 retention |
|---|---:|---:|---:|---:|---:|---:|
| GENESIS-14 reference | 30 | 0 | 0 | 8 | 6 | 6 |
| GENESIS-15 continued | 30 | 0 | 0 | 9 | 6 | 6 |

Legend: Correct, premature and redundant count outcomes across 30 protected next-action probes. Recovered jobs count completed jobs within eight turns on nine rollouts beginning after a supplied failure. Each retention column counts correct actions on six fresh probes.

The reference's one incomplete rollout obtained the guide, then alternated wrong bins with redundant guide requests until the turn limit. The continued model completed that job without an additional error. The other eight rollouts completed in both arms. This is a small gain on a near-ceiling comparison.

## Development and cost

The baseline and all three candidates scored 10/10 development goal actions and 6/6 on each retention set. All passed continuation limits and candidate two was selected. All six wake jobs completed without an incorrect decision. Guided corrections still used supplied failed histories. The development probes offered little room for improvement.

The rank-eight multi-layer LoRA and AdamW state continued for 24 updates with seed 4015. There were 47 exposures including 23 replays, with 40 guided and seven wake-sourced exposures. Training sequences contained 26,718 tokens including end markers. Fit time was 526.22 seconds.

The development-only batching comparison matched exact responses, prompts, token counts and outcomes. On eight probes, batch four took 43.90 seconds versus 53.78 seconds at batch two, an 18.4% reduction. On two jobs, batched rollouts took 34.32 seconds versus 39.30 seconds serially, a 12.7% reduction. These timings are small-sample measurements.

Development used 1,365.33 seconds. The cumulative ledger recorded 2,224.20 seconds and 97,742,553 bytes before final archives. Peak working sets were 9,777,352,704 bytes in development and 5,241,192,448 bytes in evaluation. Both limits were respected. The 240-test suite passed. Temporary Windows system sleep requests were released after each phase.

The full run took 37.1 minutes, compared with 44.7 minutes for GENESIS-14. Study tasks and workloads differ, so the total difference cannot be attributed solely to batching.

## Implications

GENESIS-15 preserved the tested evidence-gathering skills and completed one additional recovery job. The harness supplied initial failures and tool feedback. The model chose subsequent actions. This does not establish broad transfer or autonomous curriculum selection.

Candidate two is the new research baseline under the owner's standing direction. Its parent is GENESIS-14 candidate two. Species releases and individual identities remain unchanged.

## Evidence

[Protocol](GENESIS-15-protocol.md), [development review](GENESIS-15-development-review.md), [choices](GENESIS-15-choices.json), [development evidence](GENESIS-15-development-evidence.json), [batch comparison](GENESIS-15-batch-check.json), [protected traces](GENESIS-15-protected-traces.json), [scored results](GENESIS-15.json), [resources](GENESIS-15-resources.json).

AutoResearch development 20261223-010941-883336 completed. Evaluation 20261223-013308-012256 scored and audited the locked results. The profile was archived after the run.
