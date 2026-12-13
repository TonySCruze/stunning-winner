# LIFE-15 | Learning the second lookup and retaining earlier skills

Willow completed five of eight lived jobs and Alder six during days 57–60, February 26 through March 1, 2031. Both independently completed three of four plant sequences, up from zero in [LIFE-14](LIFE-14-report.md). Both found mint's tag, found the matching example and set low light after their earlier failures. They recovered on familiar jobs with additional training. These results do not isolate spontaneous self-correction.

**The joint prediction failed.** The clearest gain occurred during foundational practice. Mixed rehearsal provided no observed advantage on the matched assessment. It tied current-only training for Willow and scored one lower for Alder.

[Inspect each prompt, action, outcome and credit decision](LIFE-15-journal.md) or view the [archived evidence](LIFE-15.json).

## Separate campus results

| Stage | Willow plants | Willow earlier skills | Willow total | Alder plants | Alder earlier skills | Alder total |
|---|---|---|---|---|---|---|
| Day 56 parent | 0/4 | 4/8 | 4/12 | 0/4 | 3/8 | 3/12 |
| After foundational practice | 4/4 | 7/8 | 11/12 | 4/4 | 7/8 | 11/12 |
| Day 60 current only | 4/4 | 7/8 | 11/12 | 3/4 | 7/8 | 10/12 |
| Day 60 mixed rehearsal | 4/4 | 7/8 | 11/12 | 2/4 | 7/8 | 9/12 |

Each stage is a reloaded checkpoint tested on the same isolated campus. Plants counts complete plant-to-tag-to-light sequences. Earlier skills counts two each of direct delivery, dated recall, team directory and parcel examples. Totals add exact routes across 12 cases, one point each with no extra penalty. Allowing any successful route raises only Alder's parent from 3 to 5 completed jobs. Protected prompts and outcomes stayed outside living memory and training.

Both continuing branches retained 7/8 earlier routes. Both failed to beat current-only repetition. Alder also missed the required three plant sequences. Each post-practice checkpoint sent paper west twice despite a blue team entry naming retired west and current east. This is consistent with using a stale entry, but does not establish why they chose west. Alder's mixed branch queried blue after seeing green for rose. For fern it correctly retrieved the gold example, then chose low although both records specified high. Failures occurred at different steps.

## What was learned and credited

After the original 66 practice actions, the curriculum added 48 plant actions varying tags and lighting across four rotations. Practice restored both complete plant sequences and older routines on the separate campus. The vocabulary, interface and task templates remain familiar. No single component of practice was isolated. The seven-tool grammar supplies valid syntax.

Every lived action entered both nightly branches. The first relevant current record earned credit even after eventual failure. A tag example required evidence from the plant lookup. On day 58 both found the correct blue stamp record, then shipped east twice despite current west. The lookup was reinforced and both shipments discouraged. Willow used the wrong tag for basil and Alder for rose even when both historical and current plant tags agreed. Their correct plant lookups retained credit. Neither branch separately tested the older credit policy.

The continuing branch mixed in four earlier lived decisions and eight practice targets per night. The offline control repeated that day's actions instead, matching steps and exposure counts. It used the continuing branch's logs, so the comparison concerns updates on identical experiences, not how two independently acting populations would develop. The mix also changes the balance between older practice and new attempts. One seed per individual and 12 cases give limited sensitivity. A tie and a one-case loss do not establish that rehearsal generally harms learning.

## Resources and verification

CPU SmolLM2-135M-Instruct with 134,515,008 parameters and 3,540,096 trainable. Replay sampling and optimizer shuffling used 1907 for Willow and 1913 for Alder plus the day number. Transfer campus seed 2017. Ten foundation epochs, 100 updates, 1,140 exposures and 316,360 sequence tokens each. Shared frozen features took 82.34 seconds. Fitting took 90.74 and 85.94 seconds respectively. Each nightly branch performed 12 updates over four nights.

- Willow had 210 exposures per branch. Mixed used 60,378 tokens in 74.50 seconds including features. Current only used 62,745 in 40.35 seconds. Its 22 lived calls used 6,228 input and 363 generated tokens in 19.63 seconds. The 111 assessment calls used 27,796 and 1,799 in 71.32 seconds.
- Alder had 207 exposures per branch. Mixed used 58,527 tokens in 72.13 seconds including features. Current only used 61,527 in 42.14 seconds. Its 21 lived calls used 5,917 input and 345 generated tokens in 17.27 seconds. The 109 assessment calls used 26,950 and 1,783 in 67.48 seconds.

Times exclude setup. Local run 284,649,799 bytes and archive 1,288,328 bytes. [Protocol](LIFE-15-protocol.md) and [prompt review](LIFE-15-prompts.json) at 56144b5. [Review](LIFE-15-review.md) and [locks](LIFE-15-choices.json) at 9bf7295. Archive 1725113. Development completed before the interruption. Resumed after recomputing choices without refitting. 175 tests passed. Scoring, audit and logged replay passed with `python -m autoresearch verify LIFE-15 --replay`. Evidence folders 20261212-211646-157954, 20261212-215546-220771 and 20261212-215909-041517.

## Continuation

Use runs/LIFE-15 per-individual active.json with the mixed rehearsal checkpoint that lived the trajectory. Preserve all parents and controls. Day 61 is March 2, 2031.

- Willow has 23 paper and 20 ink. Mint is low, rose, fern and basil high. Basil remains incorrect. Checkpoint cc4a5c8d1acc903be72abaf2ecbf6f596ecb08be1a25c22339efd5069364da40.
- Alder has 24 paper and 23 ink. Mint, rose and basil are low, fern high. Rose remains incorrect. Checkpoint 98ba0aa137fde56f1eba82129f1e4cbc93a7f5299b637578a370f87be0041d41.

A useful next training exercise would independently reverse current and retired entries, vary their display order and reward recovery after a wrong shipment. Recheck tag selection separately from applying the final light setting.
