# Working in EvoMind

Use research/foundation.txt and research/addenda.md as architectural research context, research/protocol.md for the original H4 pilot, and the ledger and relevant reports for completed studies. Read the sources relevant to the task rather than rereading every historical document for routine changes. Preserve the original foundation file. Keep aspirations, engineering controls and empirical findings distinct.

Follow [species, individual identities and the current development handoff](research/species-and-individuals.md). Evo-001 is the species; Calendar Learner is its founding individual. The [adaptive practice loop and gallery](research/organism-gallery-and-practice.md) are implemented. The gallery separates versioned species releases and fresh individual creation from identity-preserving restore. Preserve existing identities, checkpoints and historical evidence; retain the current model and final-block scope. Chat is not automatically verified training data.

Read [development priorities](research/development-priorities.md) for the selected inherited language-model baseline and the user's current goals. Judge overall progress by useful developmental capability under finite capacity and acceptable tradeoffs. External tools, memories and instruction are legitimate sources of experience and are not intrinsically penalized. Attribute their contributions and costs. Emergence is not a prerequisite for progress. Rehearsal of verified earlier experience during training is an accepted core learning mechanism, not a handicap. Do not require learning without rehearsal for progress or promotion. Report its exposure, compute and storage costs, protect evaluation data, and distinguish training rehearsal from inference-time retrieval.

Start each study with a falsifiable prediction, frozen evaluation, resource limits, comparison arms and a failure criterion. Give revisions new IDs. Protect test examples from training, replay, selection and teachers. Keep negative results. Report every seed, model size, external storage and compute. Use CPU by default. Count all neural parameters including learned routers, gates and auxiliary heads. Run checks appropriate to the work and any required study phase; do not rerun an already completed unit suite or fit merely to repeat verification.

## Stay focused and finish

At the start of substantive work, connect the immediate objective to the project's overall goal and identify the outcome and verification needed to complete this round. Complete and record the current objective when its defined implementation and verification requirements are met. Investigate a new issue immediately when it blocks that objective or materially undermines the result; otherwise record it for later and continue. Bound investigations by their purpose and the study's resources. Do not expand testing merely because further uncertainty is possible. Preserve and report meaningful findings, including limited gains and losses, with their actual scope and limitations. Once the work is complete, save the result and relate the next action to EvoMind's overall development goal rather than automatically starting another investigation.

Attribute each capability to its source. Check behavior with memory and teachers disconnected when that answers the study question. Require independent replication and causal tests before claiming neural emergence. Do not equate confidence with certainty of truth, connectivity masks with runtime savings, or deleting a record with neural forgetting. Preserve validated checkpoints and test recovery before pruning. Benchmark short runs before considering 3,600 cycles.

Prefer lower-cost available models for research and review under the user's current preference. Follow any model choice specified for a study. The runner does not switch models.

In reports, handoffs and chat recaps, put a legend directly below every table. Define each column in plain language, including units, evaluation set, timing and any score formula or penalty.

Use [AutoResearch v0.1](research/autoresearch.md) for routine work. Run `python -m autoresearch check` for compact unit checks. Register each new study and use develop, then review and commit choices before evaluate. Use verify for explicit archive checks. Read compact summaries first, retaining full logs and investigating anomalies. Preserve negative findings and scientific review gates.

Current handoff is [MC-01](research/MC-01-report.md). Willow and Alder passed native development gates but failed protected completion. Preserve inherited snapshots and reviewed evidence. MC-02 is a proposal only.
Current handoff is [MC-02](research/MC-02-report.md). Inference-only comparison closed. Preserve all checkpoints. Further studies require new registration.
Current handoff is [MC-03](research/MC-03-report.md). Independent probes and composition complete. MC-04 is a proposal only.
Current handoff is [PA-01 prompt pipeline audit](research/PA-01-report.md) following [MC-04](research/MC-04-report.md). Preserve frozen results. Check role boundaries, unrestricted outputs, caps, order and allowed mass before interpreting constrained choices.
