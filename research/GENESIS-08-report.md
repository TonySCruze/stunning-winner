# GENESIS-08 | Stopping improved while sorting regressed

The [prediction](GENESIS-08-protocol.md) failed. Keep GENESIS-06 epoch three as the sorting reference. On four separate prompts containing a confirmed placement the parent requested another placement every time. GENESIS-08 answered Done every time. The environment blocked further execution in both arms. This measures acknowledgement under explicit instruction, not autonomous goal discovery.

On 16 fresh sorting tasks deliveries fell from 15 to 10 and attempts rose from 26 to 44. Efficient assignment pairs fell from six to two of eight. Both solved all four missing-label tasks efficiently. Direct use of visible labels fell from four to zero. Following supplied failure plus lookup, the parent used the answer immediately four times. The descendant repeated lookup four times in each case. After described rejection, correct search then placement rose from one to two of four. Both descendant mistakes in that condition led to repeated searches until timeout. All 16 sorting cases began with a valid search, unlike the wrong-name development failures. [Events](GENESIS-08.json)

## Learning signals

Averages over six training parcels before training and after passes one, two and three, rounded to percent. At the first different tool-name token given the correct shared prefix, probability of lookup on visible labels rose from 31 to 84, 86 and 95 percent. With blank labels it went from 79 to 99, 99 and over 99 percent. After an executed rejection and correct lookup it went from 2 to 11, 10 and 63 percent. On terminal prompts the first Done token went from 2 to over 99 percent in all three passes. These are teacher-forced token probabilities on lessons, not held-out action success. See [measurements](GENESIS-08-probabilities.json). Rows follow lesson order per training parcel, with lookup and place probabilities or Done and tool opening for terminal rows.

Equal mean loss per example did not prevent lookup overuse. The combined training and prompt changes do not establish its cause. Next separate acknowledgement training from retrieval updates and check competing gradients on matched visible and blank cases. One seed, two held-out parcels, fixed templates. No promotion.

## Cost and integrity

Qwen3.5-0.8B text, 752,393,024 parameters. Restored GENESIS-06 epoch three. Final MLP 11,010,048 trainable, CPU float32 three threads, seed 3808. 48 lessons and 1,129 target tokens per pass, three passes and 36 updates. Fit including caching and probes 350.99 seconds. Parent and descendant evaluation respectively took 230.84 and 381.93 seconds, 13,739 and 24,121 input tokens and 813 and 1,211 generated tokens including stop checks. Run storage 132,706,313 bytes excluding shared weights and runner logs. All three epochs retained under runs/GENESIS-08. [Hashes](GENESIS-08-choices.json).

216 tests passed. AutoResearch development 20261213-140242-499915, evaluation 20261213-141724-455074 and verification 20261213-142849-452255. Replay checked saved actions and hashes without regeneration.
