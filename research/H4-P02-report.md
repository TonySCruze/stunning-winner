# Sculpt-1 learned when to switch update strategies

**H4-P02 · December 10, 2026** | [Protocol](H4-P02-protocol.md) · [Committed decisions and weights](H4-P02-choices.json) · [All episode measurements](H4-P02.json)

A 326-parameter neural selector learned to update the readout when output names changed and the channel when communication was severely constrained. It passed the prespecified comparison with a fixed strategy. **The entire average advantage over channel-only updates came from the naming task.** The study offers limited evidence for selecting among strategies at different channel widths.

## How the decision was learned

The experiment reused ten A01 parents for development and pretrained ten independent networks for testing. Each episode began from a fresh copy of its parent. In development, each of six actions was tried on each of five conditions in every world. A small neural network learned to predict six scores from 13 measurements of feedback, activations and gradient strength before adaptation. The selector saw neither the condition name nor the number of remaining coordinates.

A score gave 75% weight to accuracy in the changed environment and 25% to accuracy when the original environment returned. The latter test removed the disruption without undoing weight updates. The weighting is a research choice. It favors adaptation over retention. Development used exact aggregate outcomes from previously seen inputs, providing offline supervision for the selector. Individual network updates received binary outcome feedback. Software supplied the measurements, the six allowed actions and their optimizer settings. The selector learned which action to take once per episode. It did not discover arbitrary masks or learn continuously across episodes.

The 60 choices were committed at 0c0c49f before test adaptation. Each chosen action ran first. Alternative runs were used only for comparisons. The diagnostic pass reused the first 256 trials without changing weights. Each active strategy then received 40 updates with 64 trials each. The readout-only strategy used learning rate .01 and the others .001, so a comparison includes the learning rate. All adaptation data excluded first actions 5 and 6. The evaluation used 24 unseen combinations beginning with those two actions per world per condition.

## Primary result

| Strategy | Changed task | Original task on return | Weighted score |
|---|---:|---:|---:|
| Learned selector | 80.5% | 76.3% | 79.5% |
| Always channel | 66.9% | 86.5% | 71.8% |
| Always shared block | 63.1% | 79.1% | 67.1% |
| Always readout | 67.8% | 51.8% | 63.8% |
| Always adjust second stage | 53.7% | 87.8% | 62.2% |
| Always freeze | 46.3% | 96.7% | 58.9% |
| Always update everything | 55.3% | 60.8% | 56.7% |
| Same choices shuffled within worlds, expectation | 64.3% | 78.0% | 67.7% |
| Uniform random choice, expectation | 58.9% | 77.1% | 63.4% |
| Best of six with hindsight | 81.6% | 76.7% | 80.4% |

The learned policy beat the development-selected constant, channel-only, in all ten worlds. The mean paired score advantage was 7.65 points (95% t interval 6.89 to 8.41), versus 22.77 points over unrestricted updates (20.15 to 25.39) and 11.75 over shuffled decisions (10.13 to 13.37). These intervals use ten paired world means, with equal weight for the five familiar conditions. The six-coordinate stress case is excluded. Removing the naming task in a post hoc check gave 84.64% for the selector versus 85.16% for channel-only.

## What the policy selected

Each row covers ten worlds and 240 predictions. The stress case uses an unseen width between two familiar widths. It tests interpolation within the same disturbance family.

| Condition | Choices in ten worlds | Frozen | Selector | Channel only | All weights | Selector on return |
|---|---|---:|---:|---:|---:|---:|
| Unchanged | 4 freeze, 3 readout, 2 channel, 1 second stage | 96.7% | 97.5% | 97.5% | 90.8% | 97.5% |
| Signed permutation | 10 channel | 8.3% | 63.3% | 63.3% | 40.0% | 92.5% |
| 8 of 16 coordinates | 4 channel, 4 shared block, 2 second stage | 77.9% | 92.9% | 95.4% | 87.5% | 95.4% |
| 4 of 16 coordinates | 10 channel | 48.3% | 70.4% | 70.4% | 47.5% | 96.3% |
| Renamed outputs | 10 readout | 0.4% | 78.3% | 7.9% | 10.8% | 0.0% |
| 6 of 16, stress only | 10 channel | 68.3% | 91.3% | 91.3% | 77.5% | 95.8% |

**Communication capacity.** At four coordinates the selector protected the rest of the network and recovered 22.1 points over freezing. At six it recovered 22.9 points. Channel-only did equally well in both. At eight, varying the decision cost 2.5 points versus always updating the channel. The selector also made updates in six unchanged worlds. This does not show reliable detection of when no update is needed.

**Retention failure.** The naming task deliberately changed every output name. For a given input the original and changed output are mutually exclusive, and the network has no context signal at prediction time. After readout adaptation it answered zero of 240 original-name cases correctly. This demonstrates loss of access to the old mapping under the current readout. It does not show erasure of the underlying intermediate representation, whose weights were frozen. A context signal or reversible mapping would change the problem.

## Reproduction and limits

The largest tested combination used 1,091,692 stored neural scalars, counting the optional 8,192-parameter adjustment, the 326 learned selector weights and 26 standardization values. The ceiling was 1.1 million. CPU fits used at most two concurrent workers with two threads each. Summed fit times were 114.9 seconds for new parents, 103.5 for development actions and 136.2 for all test actions including alternatives. The chosen test actions accounted for 15.8 seconds of that total. The diagnostic pass took another 3.5 seconds over 60 test episodes. Meta-training took about 0.51 seconds.

The ten new parents are in runs/P02. Development requires the preserved runs/A01 parents. Individual episode records include timing, fingerprints and measured scores. Adapted models are regenerated from parent checkpoints and seeds. All 60 chosen actions were independently replayed with identical final tensor hashes and scores. All 23 tests passed. These are same-lab synthetic results.

~~~powershell
python -m unittest discover -s tests -v
New-Item -ItemType Directory -Force runs/repeat-P02 | Out-Null
Copy-Item runs/P02/*-fixed.pt runs/repeat-P02/
python -m plasticity.prepare runs/repeat-P02
python -m plasticity.study runs/repeat-P02 dev
python -m plasticity.choose runs/repeat-P02 runs/repeat-P02/choices.json
python -m plasticity.study runs/repeat-P02 test
python -m plasticity.score runs/repeat-P02
python -m plasticity.verify runs/repeat-P02
~~~

The test runner deliberately reads the committed decisions. Scoring refits the selector and verifies its weights and choices. To reuse the exact parent file hashes on a fresh replay, copy the ten original parent files into the repeat folder before running prepare. A newly serialized parent can differ in file hash even with identical tensors.

## Next discriminating experiment

Hold the output vocabulary fixed. Test channel loss, input corruption and changed action dynamics in separate and combined episodes. Compare with channel-only updates and a simple threshold rule using identical feedback. Include a cost for unnecessary updates and require a minimum retention score. This would test whether the selector can learn a broader policy than switching to the readout when names change.
