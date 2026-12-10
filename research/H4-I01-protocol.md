# H4-I01 | Can a learned bottleneck isolate useful state?

Frozen design, ten new worlds 201–210. Withhold the same reverse action mapping as R01 at all starts. Train on the remaining 360 two-action inputs only. Never supply a one-move example, transition table, destination ID, probe, teacher, external memory or prior weights to the learner. The environment answers one binary question per sampled episode: does the endpoint belong to a fresh, uniformly drawn set of six locations? Optimize negative log probability mass on the compatible half. This is indirect supervision. Repeated answers can identify endpoints. With no supervision for the identity action, single-move predictions are exploratory only.

## Fixed comparison

Four networks per seed share initialized backbone weights and exactly the same examples and questions. Use two CPU threads per fit, at most two concurrent fits, 480 AdamW updates at 0.001, clip 1, batch 128. Checkpoint every 120 steps. Keep the 1,100,000 ceiling including all fixed matrices. Vary only the signal passed from the first residual block to the second, before adding the second action.

- Staged passes the unchanged 512-vector.
- Norm gives it Euclidean length sqrt(512).
- Fixed applies a frozen random orthogonal 16-dimensional projection, then the same length normalization.
- Learned starts with that same pair of matrices, trains both end-to-end and uses identical output normalization. No skip path or input-dependent scalar bypass. The width is imposed. No destination directions are supplied.

No test scores until all fits finish. Score by independent matrix composition. No selection, threshold changes or retuning. Use means across ten worlds and paired two-sided 95% t intervals (9 df). Compare learned against each other arm on 72 withheld rows per world. Require all three lower bounds above zero plus learned seen accuracy at least 90% and no more than three points below staged for an improvement claim. Report each comparison even on failure.

## Internal evidence

Evaluate only after training. Decode intermediate destination by nearest centroid with each first action excluded from its own references. Compare the transmitted state with initialization and with the trained prefilter state. Also report first-action decodability with each destination excluded and the fraction of centered state variance between destinations. These diagnostics never enter training. For each held-out input add the reference centroid difference to each alternative destination, renormalizing to original length. Compare alternative endpoint accuracy against shifting the same difference by 137 feature coordinates before renormalizing. Also report the effect at initialization. Reset only the learned filter to its initial matrices at inference, holding the trained backbone fixed.

Evidence of an internally learned useful code requires learned seen accuracy at least 90%, and positive lower paired bounds for novel accuracy over chance (1/12), decoding over initialization, targeted redirection over shifted redirection, and novel performance over reset. Additional evidence of refinement by the filter requires positive lower bounds for post-minus-pre decoding and between-destination variance share. A reset can disrupt co-adaptation. Controls and contrasts are related. No claim of superior learned filtering without the behavioral comparison. Preserve null results and individual worlds.
