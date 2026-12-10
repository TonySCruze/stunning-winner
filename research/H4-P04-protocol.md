# H4-P04 | Can Sculpt-1 answer the same question under two conflicting rules?

December 10, 2026 · Prospective protocol for AutoResearch v0.1 · Scientific lead GPT-6.2 Astra High

**Prediction.** With a reliable one-bit environment cue and a small reserve of weights, Sculpt-1 will give both correct answers on at least half of conflicting held-out inputs, averaged over ten fresh worlds. It must also learn changed answers beyond freezing and preserve original performance. [H4-P03](H4-P03-report.md) motivated this test because its selector often avoided interference by freezing.

## What the cue controls

Start each episode from the unmodified I01 fixed-channel parent. Copy its location embedding, action embedding and linear readout including bias. Only these copies adapt. Both action positions use the same selected embedding. The block, position transform, channel and original modules stay fixed. Software supplies the cue and switches modules. Each prediction uses one path through a single resident model. No checkpoint reload, optimizer step, teacher, lookup or replay occurs between changed and return scores.

1. **Genuine cue.** Use copies during adaptation and changed evaluation. Select the originals on return.
2. **Sham cue.** Force the cue to “changed” throughout. Reuse the exact same fit and score the copies again on return. This intervention isolates the effect of switching at retrieval. It cannot show faster acquisition from a cue.
3. **Freeze.** Use the unmodified parent throughout.
4. **Channel-loss rule.** Give software privileged knowledge of channel loss. Update only the two channel matrices at learning rate 0.001 if coordinates were lost. Otherwise freeze.

The parent stores 1,083,148 neural scalars. Both cue settings add 15,884 for a total of 1,099,032 under the 1,100,000 ceiling. No learned router or extra neural state is permitted. Preservation by routing is engineered. The empirical question is how much the adapted path learns and transfers within the remaining capacity.

## Data, selection and stopping

Use [P03](H4-P03-protocol.md) disruptions and trial generation unchanged. ID, the primary condition, swaps two pairs of observed location IDs and changes the dynamics of actions 1 and 2 by swapping three pairs of destinations per action. IDC repeats ID with only six of sixteen channel coordinates available as a descriptive stress test. Restore the original observations, dynamics and full channel on return. Output names stay fixed.

Use saved parents 501–510 for development only. Train fresh test parents 601–610 with the I01 fixed recipe, 480 steps of 128 trials each. Adapt only on seen pairs beginning with actions 1–4. Use 40 batches of 64 binary group-membership trials, AdamW and gradient norm clipping at 1. Share trial draws across matched fits. No exact labels enter adaptation.

Develop only the genuine route on ID at learning rates 0.001 and 0.01. Select the higher mean changed accuracy across worlds on the 120 pretraining-seen rows beginning with actions 5–6, breaking ties toward 0.001. Preparing test parents is allowed before selection. Review and commit one rate for both test conditions before any test adaptation, scoring or inspection of conflicts. Refit the choice from development evidence before evaluation.

Use runs/P04 for new evidence and at most two CPU workers with two threads each. Stop after the fixed roster, retaining every seed and failure. Preserve sources, record timings, storage, hashes and counts, and replay the locked fits. Halt on integrity failure. Use a new study ID for scientific revisions. No promotion or tuning on test results.

## Scoring and decision

Use the independent matrix evaluator on withheld pairs (5,2) and (6,1) at all twelve starts. Match by **observed** start and both actions across environments, correcting for the observation permutation. A conflict means the two correct destinations differ. For each world compute the fraction of conflicts solved under both rules, the fraction correct under the changed rule alone on conflicts, and changed and return accuracy across all 24 rows. If a test world has no conflicts, stop as inconclusive without replacing it.

Give each world equal weight. Require **all** of the following on ID.

- Genuine mean accuracy for both answers on conflicts reaches 50%. This is a practical target chosen in advance.
- For that same measure, the lower endpoints of paired two-sided 95% Student t intervals for genuine minus sham and genuine minus channel-loss rule both exceed zero.
- On changed answers to conflicts, the corresponding lower endpoint for genuine minus freeze exceeds zero.
- Genuine mean return accuracy reaches 90% and no original prediction changes relative to the frozen parent.

Use ten world differences and nine degrees of freedom for each interval. Reject the joint prediction if any scientific gate fails. Report all arms and both conditions without a utility penalty. Check that genuine and sham changed predictions match. Under ID the rule duplicates freezing, and any fixed route must score zero for both answers on conflicts. The two joint contrasts therefore share the same structural baseline. Under IDC the channel itself can signal context. Interpret success only as immediate, externally routed performance on two compositions. Autonomous context recognition, durable retention and independent replication remain open.
