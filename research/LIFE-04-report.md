# LIFE-04 · Did the preference for west weaken?

**After each failed day, yes. Across the full run, no.** This retrospective audit left both day 28 descendants unchanged. The [explorer](LIFE-04-explorer.html) lets you hold an ordinary prompt fixed across all snapshots. The [evidence](LIFE-04.json) includes the exact messages, probabilities and counterfactual prompts.

## Immediate changes

For each first prompt compare the weights that acted with the weights after that night's training. On all eight failed days per individual, east gained probability, averaging +0.417 percentage points for Willow and +0.377 for Alder. On their failed retry prompts the corresponding shifts were +0.242 and +0.284. On all eight successful days per individual east fell, averaging −0.422 and −0.776 points. A night can include two attempts. This comparison cannot assign the shift to just one.

On Willow's day 13 red requested ink. Today red occupied east while yesterday red occupied west. Willow sent ink west twice. On the first prompt east went from 18.43% to 19.89% overnight, then to 14.14% after eight updates and 15.00% after sixteen. West went from 81.29% to 79.82%, 85.63% and 84.76%. Greedy choices alone hid the immediate response.

## Holding the prompts constant

On the eight first prompts requiring east per individual, mean east probability went from 7.10% to 5.52% for Willow and 5.89% to 4.29% for Alder. No correct-east prompt came within one natural log unit of west. West won every scored position. Over all 16 original first prompts the correct destination's mean probability went from 51.11% to 50.91% and 48.83% to 49.06%, respectively. On the 16 swapped counterparts it went from 48.77% to 48.98% and 51.17% to 50.98%. The registered five-point gain failed.

Change only today's assignments, keeping the request, past and bulletin order fixed. Mean probability of east when assigned east minus when assigned west changed from +0.032 to +0.011 points for Willow and +0.168 to +0.183 for Alder. At the end the direction was correct for 9/16 and 8/16 pairs. These are correlated perturbations, not independent replications.

Exploratory check after development review: each failure-night update also raised east on all eight fixed west-required first prompts. Each success-night update lowered east on all eight east-required prompts. This pattern is consistent with broad directional reinforcement. It does not establish why the cue was missed. Current room information is available but competes with historical assignments and examples in the same system message. The order-swap check does not isolate historical interference.

## Reproduction and handoff

Seeds 751 and 863, 17 verified blocks each. The recorded greedy command stem ends in “to”. The following tokens include a leading space (east 6251, west 5846). Full vocabulary probabilities are conditional on that replayed stem. The model originally generated the stem freely. Measurements do not score the probability of the entire command. Frozen-layer inputs were cached and baseline logits checked against full forward passes. CPU SmolLM2-135M-Instruct, 134,515,008 parameters, 3,540,096 final-block parameters, zero trained. 1,360 scored positions, 13,679 input tokens before reuse, no new generated tokens. Timed scoring about 134 seconds excluding startup. Local study files 489,376 bytes.

Registration b24b246, review 1eb17ed, archive 97a9616. 150 tests passed. AutoResearch develop 20261212-123506-733251, evaluate 20261212-123741-392314, verify 20261212-123948-547055. Run python -m autoresearch verify LIFE-04 to recheck the saved evidence. Explorer rendering logic exercised for all 816 ordinary views.

Proposed LIFE-05 only. Before changing exploration, compare the original prompt with the same facts and memory in chronological order and a clearly separated current bulletin directly above the request. Counterbalance historical conflicts and current assignments. Measure destination sensitivity and freely generated commands on copies without contaminating ordinary life.
