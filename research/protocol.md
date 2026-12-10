# H4-P01 · Frozen pilot design

Does delaying the second action until the second use of a shared residual block improve exact final-location accuracy on unseen ordered action pairs?

For each seed, draw six random permutations of twelve locations. Action 0 is the identity. Train on all 72 single moves, then sample from those plus 360 two-move examples. Withhold the six cyclic successor pairs at every starting location. Each action appears in both positions during training. No intermediate location is supplied. Score all 72 unseen cases after the last update. Uniform guessing has expected accuracy 1/12. Measure single and seen accuracy separately to detect acquisition failure.

Compare joint input against staged input under identical initialization, minibatches, parameter count, optimizer, update count and block calls. Alternate execution order across seeds. The primary statistic is the mean paired difference in novel accuracy, staged minus joint. Publish all seeds and training times. A positive mean with both arms averaging at least 90% on singles and seen pairs warrants replication only. Otherwise record a negative or inconclusive result. Three worlds cannot establish generality. Never tune on these test pairs and call a repeat confirmatory.

The simulator generates labels, the curriculum and action timing are software, and the neural network supplies every prediction. Both arms share weights across depth. This isolates input timing. It cannot establish spontaneous composition, a benefit of weight sharing, independent skill formation, or the full Sculpt-1 hypothesis. Evaluation is separate code using a shared world generator. Independent replication and causal interventions remain necessary.
