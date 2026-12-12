# MC-04 · Code preference and order effects

The joint prediction failed. Changing the output mask from abbreviations to full names under identical logits changed only 0, 2 and 2 of twelve scenario choices for parent, Willow and Alder. Six were required. Stable letter preference met the second criterion on all three. No checkpoint met the separate utility criterion. This diagnoses the interface under these prompts, not a general inability to reason.

[Protocol](MC-04-protocol.md) 4922a59 and [review](MC-04-review.md) dfb16c4. AutoResearch development 20261212-030627-978886 passed 131 tests. Evaluation 20261212-030742-265624 reproduced choices and completed inference but scoring stopped on a missing roster import. The sole scoring repair imports that existing function. [Recovery record](MC-04-recovery.json) preserves original input hashes. No changes to receipt, prompts, decisions, scoring rules or raw predictions. Scored and audited the saved trials directly, then used archived verification. See [complete evidence](MC-04.json).

| Checkpoint | Direct names | Symbols | Letters | Scenario names | Symbols | Letters |
|---|---:|---:|---:|---:|---:|---:|
| Inherited | 7/16 | 5/16 | 15/64 | 13/48 | 15/48 | 48/192 |
| Willow | 6/16 | 4/16 | 16/64 | 14/48 | 14/48 | 48/192 |
| Alder | 6/16 | 4/16 | 16/64 | 14/48 | 14/48 | 48/192 |

Legend — Direct columns measure four named-operation controls, scenario columns twelve arithmetic word problems. Each fraction counts correct decoded operations across four display orders, additionally four mappings for letters. Rotations repeat items. Constant-choice reference 25 percent. Scores are descriptive.

On direct controls, the parent chose the first name 12/16 times. Both descendants chose C for every coded direct control. Legacy and both mask-only variants each got 1/4 direct on every checkpoint. Direct failures undermine interpretation of scenario performance.

For scenarios, parent picked the first displayed name 38/48 times. Willow and Alder chose subtract 40 and 38 times with explicit name menus. Each picked C 192/192 times across code trials, regardless of the correct answer or mapping. Parent chose A 163/192 times. In 31, 48 and 48 of 48 order-by-item groups the token stayed fixed across mappings. Meaning stayed fixed in zero groups. Legacy scenario scores 3, 2 and 2 out of 12. Mask-only names 3, 4 and 4 and mask-only symbols 3 each. Symbols changed 11, 1 and 1 decisions relative to legacy.

Mean conditional probability on the correct explicit name was 28.13%, 28.12%, 28.12% respectively. For symbols 26.24%, 26.68%, 26.73%. For codes 24.90%, 24.98%, 24.99%. No legal choice was the unrestricted top token. Median original mass across the four legal scenario name tokens was 0.00000773, 0.0000397 and 0.0000390. All full-name, symbol and code tokens included leading whitespace immediately after an assistant newline. This boundary and prompt order need separate testing. Conditional probabilities do not establish calibrated confidence.

CPU, 400 unique prompts per checkpoint, 28,599 unpadded input tokens and 432 one-token decisions including shared masks. Inference 37.90, 39.01 and 38.53 seconds. Archive 1,354,712 bytes locally. No training or rehearsal. Same SmolLM2-135M-Instruct, 134,515,008 frozen parameters including 3,540,096 eligible final-block parameters. Parent and MC-01 siblings with previous order seeds 17 and 43. No new checkpoint. Audit the actual rendered prompt, output boundary, model lineage, scoring, and unrestricted responses before attributing failures to capability.
