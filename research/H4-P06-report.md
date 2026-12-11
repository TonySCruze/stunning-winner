# H4-P06 | The combined adaptor and hindsight prediction failed

December 10, 2026 · [Protocol](H4-P06-protocol.md) · [Locked choice](H4-P06-choices.json) · [Full evidence](H4-P06.json)

The preregistered joint prediction failed. The combined system answered 96 of 240 novel changed-rule cases correctly (40.00%). Its paired advantage over adaptor-only was uncertain, its mean was below hindsight-only, and its 3.33-point gain over neither component did not meet the five-point requirement. It exceeded the frozen parent's mean, but the 95% interval for that contrast included zero; the frozen gate required only a positive mean. The 97.50% return score passed, with every original prediction exactly restored by the externally supplied route switch. This is engineered access to the parent, not evidence of learned retention or autonomous context recognition.

Exact observed outcomes gave the combined arm a descriptive 10.00-point advantage over its matched binary-feedback version on novel cases. That comparison changes the information supplied by the environment; it does not isolate a benefit of hindsight or establish that either feedback regime is generally better. Replay stored prior practice inputs, predictions and observed outcomes externally during fitting and was disconnected at evaluation. Neither the retrospective best-arm oracle nor evaluation outcomes were available to the system. The study does not establish a benefit of combining the adaptor and replay, nor a general absence of such a benefit in other settings.

## Verified review

Locked learning rate 0.001. The development combined arm scored 100/240 at 0.001 and 74/240 at 0.01 on familiar inputs.

| Stratum | Arm | Changed | Conflict | Unchanged | Both | Return |
|---|---|---:|---:|---:|---:|---:|
| acquisition | combined | 53.58% | 33.68% | 81.02% | 32.74% | 98.04% |
| acquisition | adaptor-only | 51.25% | 32.98% | 76.46% | 32.25% | 98.04% |
| acquisition | hindsight-only | 48.75% | 26.80% | 78.91% | 26.22% | 98.04% |
| acquisition | neither | 45.75% | 26.47% | 72.27% | 25.75% | 98.04% |
| acquisition | binary-combined | 40.50% | 12.21% | 79.28% | 11.70% | 98.04% |
| acquisition | freeze | 41.46% | 0.07% | 98.40% | 0.00% | 98.04% |
| familiar | combined | 42.08% | 25.48% | 71.12% | 24.86% | 98.33% |
| familiar | adaptor-only | 41.67% | 26.91% | 65.54% | 26.91% | 98.33% |
| familiar | hindsight-only | 41.25% | 22.11% | 72.80% | 22.11% | 98.33% |
| familiar | neither | 37.50% | 26.21% | 56.65% | 25.50% | 98.33% |
| familiar | binary-combined | 31.67% | 9.32% | 70.20% | 9.32% | 98.33% |
| familiar | freeze | 37.92% | 0.62% | 100.00% | 0.00% | 98.33% |
| novel | combined | 40.00% | 26.27% | 69.35% | 25.06% | 97.50% |
| novel | adaptor-only | 36.67% | 25.30% | 61.21% | 24.68% | 97.50% |
| novel | hindsight-only | 43.33% | 25.40% | 80.22% | 24.19% | 97.50% |
| novel | neither | 36.67% | 25.74% | 58.23% | 25.15% | 97.50% |
| novel | binary-combined | 30.00% | 7.45% | 76.43% | 7.45% | 97.50% |
| novel | freeze | 32.50% | 0.00% | 98.75% | 0.00% | 97.50% |
**Legend.** Stratum identifies the P05 acquisition, familiar or novel set. Arm identifies the adaptation condition or frozen parent. Changed scores every row against the changed rule. Conflict scores changed answers where the original and changed targets differ. Unchanged scores changed answers where the targets agree. Both requires correct changed and restored answers on a conflict. Return scores every row after restoring the original setting and route. Values are unpenalized equal-world means. Conditional means omit worlds where the relevant subset is empty.

| Novel comparison | Mean | Paired 95% interval |
|---|---:|---:|
| Combined minus adaptor-only | +3.33 pp | -0.83 to +7.50 pp |
| Combined minus hindsight-only | -3.33 pp | -7.73 to +1.07 pp |
| Combined minus neither | +3.33 pp | -2.76 to +9.43 pp |
| Combined minus binary-combined | +10.00 pp | +3.53 to +16.47 pp |
| Combined minus freeze | +7.50 pp | -0.04 to +15.04 pp |
| Interaction | -3.33 pp | -7.50 to +0.83 pp |
**Legend.** Novel comparison uses all 24 changed-rule novel rows per world. Interaction subtracts the hindsight-only minus neither gain from the combined minus adaptor-only gain. Mean is the unpenalized equal-world difference in percentage points. The interval uses a two-sided paired Student t calculation with nine degrees of freedom.

| Test world | Combined | Adaptor only | Hindsight only | Neither | Binary combined | Frozen | Original return | Oracle arm |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| 801 | 12 | 10 | 10 | 8 | 7 | 7 | 24 | combined |
| 802 | 6 | 7 | 8 | 7 | 6 | 7 | 24 | hindsight-only |
| 803 | 9 | 9 | 11 | 11 | 3 | 6 | 23 | hindsight-only |
| 804 | 11 | 11 | 11 | 11 | 8 | 7 | 22 | combined |
| 805 | 9 | 6 | 8 | 5 | 9 | 8 | 23 | combined |
| 806 | 10 | 10 | 10 | 9 | 8 | 7 | 22 | combined |
| 807 | 9 | 9 | 10 | 7 | 9 | 9 | 24 | hindsight-only |
| 808 | 10 | 7 | 12 | 10 | 7 | 12 | 24 | hindsight-only |
| 809 | 8 | 7 | 10 | 9 | 7 | 8 | 24 | hindsight-only |
| 810 | 12 | 12 | 14 | 11 | 8 | 7 | 24 | hindsight-only |
**Legend.** Test world gives the seed. Each arm column gives its changed-rule novel correct count out of 24. Original return gives the restored-rule correct count out of 24, shared by all arms. Oracle arm identifies the hindsight choice with the highest changed count, using the protocol tie order.

The retrospective oracle averaged 44.58% on novel cases.

| Arm | Resident | Trainable | Mean fit seconds | Replay payload bytes |
|---|---:|---:|---:|---:|
| combined | 1,097,496 | 14,348 | 0.552 | 102,400 |
| adaptor-only | 1,097,496 | 14,348 | 0.546 | 0 |
| hindsight-only | 1,097,496 | 6,156 | 0.393 | 102,400 |
| neither | 1,097,496 | 6,156 | 0.403 | 0 |
| binary-combined | 1,097,496 | 14,348 | 0.596 | 115,200 |
| freeze | 1,083,148 | 0 | 0.000 | 0 |
**Legend.** Arm names the condition. Resident and Trainable count neural scalars per model. Mean fit seconds averages test fitting time across worlds and excludes parent training, scoring and replay verification. Replay payload bytes is peak stored tensor data per fit for the training buffer. The frozen parent performs zero updates.

Full world records include parent checkpoint hashes and sizes, fit times, prediction vectors, feedback and replay digests, and per-stratum counts. Every restored prediction matched the frozen original-route prediction.

- Combined exceeds adaptor only by paired interval **failed**
- Combined exceeds hindsight only by paired interval **failed**
- Combined gains at least five points over neither **failed**
- Combined exceeds frozen **passed**
- Combined novel return reaches 90% **passed**

Combined novel accuracy 40.00%, passed False

## Execution and review

The design and code were frozen at commit `61aa946`, and the development choice at `35e9919`. GPT-6.2 Sol Medium independently reviewed the development decision and the final evidence. AutoResearch passed all 46 unit tests, rechecked the decision, audited direct labels and feedback provenance, and replayed all 50 test fits. A separate direct-simulation review recomputed all 180 test arm-by-stratum records and the primary comparisons. No Astra agent was used for this study or review.

The cumulative managed phase time was 204.11 seconds, with 130,822,379 bytes recorded at completion before archive copies and this report. The ceilings were 1,800 seconds and 1,000,000,000 bytes. Each of ten fresh test parents received 480 batches of 128. Development used 100 adaptive fits; test and verification used 50 each, with 80 batches of 64 updates per adaptive fit. At most two CPU workers with two threads each ran. Preserve `runs/P05` and `runs/P06`, including parents and receipts, and both AutoResearch run folders. Git does not contain the checkpoints. No checkpoint was promoted.
