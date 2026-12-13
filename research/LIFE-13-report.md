# LIFE-13 | Independent directory and example lookup

**The registered prediction passed.** Willow and Alder each filled 36 of 36 isolated orders after training, up from 28 each for their LIFE-12 parents. They selected the appropriate index and color and shipped correctly in all 16 library cases each. Neither parent selected a library tool. Both descendants retained direct delivery and dated recall. The two share a lineage and are not independent replications across model families.

[Compare every action and prompt](LIFE-13-journal.md) or inspect the [archived results](LIFE-13.json).

## What changed

For “Please ship paper in a parcel with a blue stamp.” Willow chose find_example with query blue. The library returned an accepted shipment of folders to the west room. Willow shipped paper west. In the paired case only the example room changed. Willow shipped paper east. Both descendants followed all four reversals for each source. The environment supplies the rule that stamps determine the room and constrains shipment items to ink and paper. Folders cannot be shipped. The model still had to choose the correct current item and room.

| Assessment | Willow parent | Willow trained | Alder parent | Alder trained |
|---|---|---|---|---|
| Search directory then ship | 0/8 | 8/8 | 0/8 | 8/8 |
| Find example then ship | 0/8 | 8/8 | 0/8 | 8/8 |
| Direct shipment | 4/4 | 4/4 | 4/4 | 4/4 |
| Recall then ship | 4/4 | 4/4 | 4/4 | 4/4 |
| Ask then ship | 4/4 | 4/4 | 4/4 | 4/4 |
| Faded recall, ask, ship | 4/4 | 4/4 | 4/4 | 4/4 |
| Correct a supplied mistake | 4/4 | 4/4 | 4/4 | 4/4 |
| Filled by any route | 28/36 | 36/36 | 28/36 | 36/36 |

Each column represents one checkpoint immediately after reload, before or after LIFE-13 training. The first seven rows count exact action sequences ending in a correct shipment. Library queries must use the correct color. Each row crosses two items and rooms, plus two colors for library orders. The last row counts all orders filled in three calls including guesses and the supplied initial error where present. No penalty for extra shipments. Mirrored orders share first decisions and are not independent trials.

Parents filled half the library cases without retrieving a record. Willow's parent first asked the customer on four stamp cases. Customers lacked those routes. Other initial library actions from both parents were immediate deliveries. Across the entire assessment Willow went from 50 shipments to 36 and Alder from 52 to 36, excluding four supplied errors each. The retry task supplied a prior error and an explicit destination. No newly trained copy made a fresh error in this sample, so recovery from its own mistakes remains open.

## Scope and limits

Training used 76 developer-provided action targets with and without explanations. The organisms had no resident instructor. The first constrained decision saw only tool descriptions, date context, request and any prior failed shipment. A local index returned one card only after a query. No assessment material entered training or ongoing memory. The earlier [LIFE-12](LIFE-12-report.md) result for missing rooms stays unchanged. Both parents succeeded on all clarification cases here, so these comparisons cannot attribute improvement in clarification to training. The development set used west ink requests, with both parents filling 4/7 and descendants 7/7.

Transfer is narrow. The assessment changed the dates and used “Please ship” after practice with “Ship”, “Please send” and “Please deliver”. The same objects, query words, task structures and room vocabulary were practiced. Dates and request forms were not independently randomized. A color cue can trigger a learned lookup. The library contains two exact keys per source, rebuilt for each isolated shift. This establishes neither open-ended research nor durable learning from retrieved examples. On the unrestricted development stamp prompt the parents produced “Send ink to east west” and descendants produced “ask_customer():”. None issued valid JSON. Credit the structured six-tool grammar for valid syntax.

## Resources and provenance

CPU SmolLM2-135M-Instruct, 134,515,008 parameters, 3,540,096 trainable in the final block. Per individual 104 AdamW updates across eight epochs, 1,216 practice exposures and 339,296 sequence tokens counting repetitions. The shared frozen feature cache took 86.40 seconds. Training and saving took 98.55 seconds for Willow and 100.42 for Alder. Inference across both arms, development, unrestricted benchmarks and assessment used 34,797 input and 2,176 generated tokens in 113.38 seconds for Willow, 34,741 and 2,190 in 116.59 seconds for Alder. Identical prompts counted once per arm and split. Times exclude setup. Local run 58,047,589 bytes, archived results 1,390,762 bytes.

- Willow seed 1601, LIFE-12 parent 027ad3578b9819d9a93d7a4c7c25b38b794e2e6e3506e479b7e5dd92eda38999, LIFE-13 descendant f04352f464a1652f0d665e87159df00e950e1a41c55c14d17763463182a6699d.
- Alder seed 1613, LIFE-12 parent 020d2ceefbf22ab5042b3a7aa526892873c98fb4206d1fdae26474056df582e8, LIFE-13 descendant 98401eabe8fed69aa62e0e381bb63392cefc7a51e18e0bf0cec73a30d77828e8.

[Protocol](LIFE-13-protocol.md) and [practice prompts](LIFE-13-prompts.json) at 519c06a. [Review](LIFE-13-review.md) and [locks](LIFE-13-choices.json) at 7e8057c. Archive 3442a18. AutoResearch folders 20261212-192131-017396, 20261212-192839-431235 and 20261212-193238-824435. 169 tests passed. Scoring, audit and logged replay passed with `python -m autoresearch verify LIFE-13 --replay`.

Preserve both checkpoints in runs/LIFE-13 alongside all parents. Active day 52 memories and stock remain in runs/LIFE-10. Day 53 remains February 22, 2031. No automatic promotion. A useful next training step would add examples with competing records and unfamiliar wording, then check whether the individual chooses a relevant example without a fixed stamp cue.
