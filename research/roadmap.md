# Research queue

## 01 · Replicate H4 before changing the model

Completed in [H4-R01](H4-R01-report.md). [H4-I01 and H4-I02](H4-I01-report.md) tested the internal bottleneck and controls. [H4-A01](H4-A01-report.md) isolated channel adaptation and tested the shared block at each call. Next, test first-call protection prospectively and compare channel replacement with reduced width. The original plan follows.

Freeze a new protocol with ten unused worlds, a second evaluator written from the task definition and a different held-out pairing rule. Lock model and optimizer choices before opening the results. Use paired world-level differences and report uncertainty, acquisition and runtime. Compare against a lookup table with stated fallback and a conventional feed-forward network under matched capacity. Track the storage and computation of each control separately.

Probe whether the first hidden state represents the intermediate destination. Fit probes only on training pairs. Compare against a random network and intervene by swapping hidden states between examples sharing a destination. Test mismatched swaps as a negative control. A decodable state alone cannot establish causal use.

## Learned plasticity

[H4-P02](H4-P02-report.md) evaluated a learned selector under reduced channel capacity and other changes. [H4-P03](H4-P03-report.md) passed the combined test with fixed output names. Avoiding harmful updates accounted for the advantage. Next, separate incompatible mappings with a context cue, include a sham cue and test against freezing and a channel-loss rule on fresh worlds.

## 02 · Separate immediate transfer from consolidation

Reserve disjoint adaptation and final test cases. Clone each frozen checkpoint. Compare zero updates, a small fixed dose of new examples and equal-cost replay of earlier examples. Measure new transfer and old-skill loss. Keep those updates out of the original zero-shot result.

## 03 · Establish the reference track

The selected reference is HuggingFaceTB/SmolLM2-135M Base. It has not yet been installed or verified. Record its revision, licensing and hashes, and preserve the original. Verify an EvoMind-controlled replica against frozen logits and numerical tolerances before modifying it. Keep its larger budget separate from the small CPU studies. See [development priorities](development-priorities.md).

## 04 · Extend development incrementally

Run the A and B interventions described in addenda.md. Compare adaptive connectivity against dense and static-mask controls. Count inactive weights and measure real time and memory. Introduce experience provenance, SIMS and Dream candidates with an immediate Wake validation and rollback gate. Compare against equal-cost continued training. Test recall with external storage disconnected.

Build AutoResearch around versioned hypotheses, a fixed evaluator and an append-only ledger. Keep development and final tests separate. Preserve failed variants. Require fresh independent confirmation for promotion. Benchmark checkpoint recovery, retention, storage and cycle cost at short milestones before considering the 3,600-cycle target. No extended job is scheduled.
