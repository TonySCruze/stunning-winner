# LIFE-11B | Did a worked example change the first action?

**The prediction failed.** Each day 52 copy went straight to delivery on all eight scored cases per condition. No lookup or question occurred, so neither reached the second step. Both filled four orders by guessing in each condition. Each condition had four distinct prompts, each scored against two opposite hidden targets. One helped example per prompt showed a different item and a completed sequence using the relevant tool. It explicitly cued which tool to use.

Without an example both shipped east. With an example both shipped ink east after seeing paper east, and paper west after seeing ink west. Every shipment matched the example room. This is consistent with copying, though room and demonstration item were coupled. Vary the example room independently before attributing the effect.

## Changes below the decision threshold

The following percentages are the conditional share of probability at the first tool branch, normalized over the four allowed tokens. Values give ink then paper. These are post hoc descriptive measurements. Decoding always took the highest ranked option.

- Willow recall rose from 0.145% and 0.121% to 14.236% and 12.574%. Asking rose from 0.458% and 1.344% to 16.913% and 20.603%.
- Alder recall rose from 0.093% and 0.073% to 9.977% and 8.907%. Asking rose from 0.365% and 1.020% to 19.365% and 23.141%.

A demonstration can affect token rankings through prompt content, repetition and length. It did not establish lasting learning. [LIFE-11](LIFE-11-report.md) tested applying supplied results separately. Keep demonstrated execution, independent initiation and retention as separate capabilities requiring verification.

## Evidence and continuation

CPU SmolLM2-135M-Instruct, 134,515,008 parameters, no training or sampling seeds. Per copy four development and eight unique assessment decisions used 2,613 input and 216 output tokens. Willow took 22.27 seconds and Alder 22.09 excluding setup. Run storage 204,459 bytes and archive 142,225 bytes. 164 tests passed. AutoResearch scoring, audit and logged replay passed. [Protocol](LIFE-11B-protocol.md) and [examples](LIFE-11B-prompts.json) at eb5be67, [review](LIFE-11B-review.md) and [locks](LIFE-11B-choices.json) at d0ff64a, [results](LIFE-11B.json) at 71b4266. Evidence folders 20261212-173721-204385, 20261212-173859-652731 and 20261212-174016-870606.

Both live individuals remain at day 52 in runs/LIFE-10. Next ordinary day is February 22, 2031. A future study could compare environmental teaching on copies with unaided experience, then remove demonstrations and test new orders. Keep all current assessment cases outside practice.
