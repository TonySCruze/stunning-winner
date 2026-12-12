# Research queue

This is a historical research queue, not the current order of work. The active handoff is [species releases and independent individual creation](species-and-individuals.md); the initial longitudinal loop and gallery are implemented. Several items below have since been studied. See [development priorities](development-priorities.md) for standing guidance and [LM-N08](LM-N08-report.md) for the latest archived protection pilot. Preserve the original plans as context, not as automatic next tasks.

## 01 · Replicate H4 before changing the model

Completed in [H4-R01](H4-R01-report.md). [H4-I01 and H4-I02](H4-I01-report.md) tested the internal bottleneck and controls. [H4-A01](H4-A01-report.md) isolated channel adaptation and tested the shared block at each call. Later studies include [H4-P02](H4-P02-report.md) and [H4-P03](H4-P03-report.md). The original plan follows.

Freeze a new protocol with ten unused worlds, a second evaluator written from the task definition and a different held-out pairing rule. Lock model and optimizer choices before opening the results. Use paired world-level differences and report uncertainty, acquisition and runtime. Compare against a lookup table with stated fallback and a conventional feed-forward network under matched capacity. Track the storage and computation of each control separately.

Probe whether the first hidden state represents the intermediate destination. Fit probes only on training pairs. Compare against a random network and intervene by swapping hidden states between examples sharing a destination. Test mismatched swaps as a negative control. A decodable state alone cannot establish causal use.

## Learned plasticity

[H4-P02](H4-P02-report.md) evaluated a learned selector under reduced channel capacity and other changes. [H4-P03](H4-P03-report.md) passed the combined test with fixed output names. Avoiding harmful updates accounted for the advantage. [H4-P04](H4-P04-report.md) subsequently studied context switching and reported a negative result.

## 02 · Separate immediate transfer from consolidation

Reserve disjoint adaptation and final test cases. Clone each frozen checkpoint. Compare zero updates, a small fixed dose of new examples and equal-cost replay of earlier examples. Measure new transfer and old-skill loss. Keep those updates out of the original zero-shot result.

## 03 · Establish the reference track

The original Base reference is installed and underwent a limited reconstruction check; see [reference setup](smollm2-reference.md). The owner selected SmolLM2-135M-Instruct for subsequent work, and it too has undergone a limited reconstruction check; see [instruction diagnostics](instruct-diagnostic-report.md). Preserve both original models, their reference evidence and their separate budgets. See [development priorities](development-priorities.md).

## 04 · Extend development incrementally

Run the A and B interventions described in addenda.md. Compare adaptive connectivity against dense and static-mask controls. Count inactive weights and measure real time and memory. Introduce experience provenance, SIMS and Dream candidates with an immediate Wake validation and rollback gate. Compare against equal-cost continued training. Test recall with external storage disconnected.

Build AutoResearch around versioned hypotheses, a fixed evaluator and an append-only ledger. Keep development and final tests separate. Preserve failed variants. Require fresh independent confirmation for promotion. Benchmark checkpoint recovery, retention, storage and cycle cost at short milestones before considering the 3,600-cycle target. No extended job is scheduled.
