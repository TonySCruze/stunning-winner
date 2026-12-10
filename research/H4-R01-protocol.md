# H4-R01 | Replication and mechanism tests

Frozen before training. The pilot's network and optimizer settings remain fixed. This is a same-lab replication with independently constructed scoring, not external verification.

## Behavior

Use worlds 101 through 110 inclusive. Hold out the reverse action mapping 1→6, 2→5, 3→4, 4→3, 5→2, 6→1 at all twelve starts. Each action occurs five times in each position among trained pairs. Generate training data from the original permutation world. Independently enumerate the test by composing one-hot transition matrices, without calling the training split or label implementation. Verify all 432 allowed rows and no overlap. Score after all fits finish. No selection, teaching, adaptation, retrieval or optional stopping.

Use pilot settings (60 singles then 160 mixed steps, AdamW 0.001, batch 96, clip 1, CPU two threads, 1.1M ceiling each). Alternate joint and staged order and match their initial weights and sample sequences. Add an untied joint residual MLP with two 383-wide hidden blocks at similar parameter count but lower compute. Compare with exact tuple lookup on the complete allowed data, falling back to location zero. Report times and serialized bytes. All ten worlds count. A missing run blocks inference.

Primary test: mean paired staged minus joint accuracy on 72 novel cases per world. Require lower endpoint of a two-sided 95% paired t interval above zero (9 df, critical value 2.262157) and both arms averaging at least 90% on singles and seen pairs. Also report exact two-sided paired sign-flip p over 1024 assignments. Worlds are the units. Controls are descriptive.

## Mechanism

Inspect the staged residual state immediately after block one, before action two. Compare to the same network at initialization. Use six leave-one-first-action-out folds per world. Build twelve destination centroids from the five other actions' single-move states only. Decode each excluded action's twelve starts by nearest Euclidean centroid. Require a positive lower paired 95% bound for trained minus random accuracy. This tests cross-action alignment without letting the probe memorize a start/action tuple.

For each excluded action, retain its withheld second action. For each start and every alternative destination, add the difference between the other actions' alternative and original destination centroids to the original state. Score whether the output follows the proposed destination through the unchanged second action. Compare with the same increment permuted by a fixed 137-coordinate circular shift (equal norm). Require a positive lower paired 95% bound for targeted minus shifted accuracy and for the trained effect minus the initialization effect. Report unedited counterfactual accuracy. Labels guide the intervention only.

Test necessity by removing the centered centroid span (11 directions) from centered states and comparing original-label accuracy with a shifted orthonormal basis of equal rank. Require a positive lower paired 95% bound for shifted minus targeted accuracy. Describe whole-state swaps using every other first action, matched and mismatched by destination. These swaps recreate seen pairs and cannot alone establish reuse. Require all mechanism gates plus behavioral replication for a narrow claim of causal reuse. Report failures without changing thresholds. Diagnostics share data and do not constitute independent replications. No claims of unique encoding, autonomous discovery or general intelligence.
