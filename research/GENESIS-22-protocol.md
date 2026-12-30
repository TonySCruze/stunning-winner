# GENESIS-22 | Spatial search, visual continuity, and grounded self-report

## Question

Can a continuing GENESIS-15 lineage learn to search a 3D room, retain useful
visual evidence across turns, and find and place a colored block without being
told which direction or action to choose? Does a short visual sequence improve
that ability beyond the same training with only the current frame?

The browser currently supplies the current RGB frame plus action and simulator
feedback history. Text history does not establish that the agent can compare
successive views. GENESIS-21 trained from single frames and its lineage-trained
arm completed 0/1 development rollouts, repeatedly selecting `move_forward`.
GENESIS-20's text-trained heuristic adapter produced `look` in a browser smoke
test, which is not a valid EvoRoom action. Neither outcome establishes useful
spatial control.

## Prediction and failure criterion

Predict that the three-frame arm will complete at least 4 of 8 fresh protected
EvoRoom tasks and at least 2 more tasks than the matched single-frame arm. It
must also make fewer repeated rejected actions than the single-frame arm.
Its brief self-reports must correctly distinguish a target not yet observed
from a target observed in an earlier view on at least 7 of 8 frozen search and
visual-memory probes.

The prediction fails if any of those three behavioral requirements is missed.
Report all outcomes regardless. Do not tune prompts, training examples,
thresholds, or model choices against protected results.

## Comparison arms

All arms use the same multimodal Qwen3.5-0.8B model, frozen vision encoder,
native float32 CPU inference, rank-8 LoRA on the existing 72 text-MLP
projections, and the exact pinned GENESIS-15 candidate-two adapter plus
GENESIS-06 epoch-three MLP as the inherited lineage.

1. `lineage-base`: inherited lineage, no GENESIS-22 training.
2. `single-frame`: trained continuation using the current frame, prior action
   and simulator feedback text, and a concise observation/plan/action response.
3. `three-frame`: matched continuation using the same examples, targets,
   optimization, and response format, with the current and two immediately
   preceding RGB frames.

The study creates one continuing adapter per trained arm. Initialize each
optimizer afresh; keep the inherited parent unchanged. Count all multimodal
parameters and trainable adapter parameters.

## Training experience and prompt behavior

Generate training episodes only from procedural practice layouts and fixed
development episodes from disjoint layout seeds. Vary start pose, object
positions, target colors, target visibility, and distractors; keep the objective
fixed to block-in-bin placement.
Include targets initially outside the camera view, turns that reveal them,
approach and interaction stages, terminal verification, and bounded rejected
attempts followed by simulator feedback. The simulator teacher may label
training actions from state, but no target direction, coordinate, teacher
action, or answer is inserted into the agent's input.

Use eight practice seeds and 32 selected supervised states spanning search,
approach, pickup, carrying, placement, completion, and four rejected-action
recovery examples. Each arm receives one AdamW update per selected state and
one uniformly sampled earlier-state rehearsal after the first update: 63 total
exposures per arm. Use seed 4022, learning rate `1e-4`, dropout `0.05`, and
gradient clipping at `1.0`; preserve all 32 examples and selection metadata.
The inherited adapter initialization remains the pinned GENESIS-15 state.
Training seeds are 100-107; development seeds are 201-204; protected rollout
seeds are 500-507. Four development probes use the initial search view and four
use prior-view memory. Use separate protected probe seeds 520-527: seeds
520-523 are search probes and 524-527 are prior-view memory probes. Keeping
probe layouts separate from protected rollout layouts prevents counting the
same initial state as two independent protected outcomes.
The visibility classifier uses a target-bounding-radius camera-frustum check.
Additionally, all frozen probe labels are checked against target-colored pixels
inside the target's projected renderer footprint: search frames contain no
target pixels, while memory probes show target pixels in an earlier frame and
none in the current frame.

At inference the agent receives only the task, current holding/feedback,
recorded prior actions and outcomes, and the permitted RGB frame window. It
must emit exactly:

~~~
Observation: <brief visible evidence or uncertainty>
Next: <brief intended strategy>
Action: <one legal action>
~~~

For example, when the target has not appeared in the available views, a
report could say it has not found the target and should inspect another view;
the model, not the prompt, must choose the direction. This is an observable
explanation, not evidence of private chain of thought. Preserve the complete
response and parsed action in traces. Reject malformed or non-action outputs
rather than silently substituting an action.

Protected layouts, frames, answers, replays, and reports are not used in
training, rehearsal, prompt construction, or candidate selection. Protected
episodes remain outside routine browser replay storage.

## Frozen evaluation

Freeze eight protected procedurally generated layouts before training. They
must be disjoint from training and development seeds and include both
previously unseen targets and targets seen in an earlier view but not the
current view. Use equal task difficulty across arms and a 24-action episode
cap. Also freeze eight supplied-state probes: four search/visibility probes
and four prior-view memory probes.

Primary outcomes are completed episodes (8), repeated rejected actions, invalid
responses, steps to completion, and successful recovery after feedback.
Score the self-report separately against renderer/simulator ground truth for
whether the target was visible in the current frame, only in an earlier frame,
or not yet observed. Report each task and probe, not just aggregate totals.
Report exact model and adapter hashes, all seeds, exposure and rehearsal
counts, CPU time, peak working set, storage, and inference-time frame/context
costs.

Also measure the six established GENESIS-14 text-retention probes on
development and protected splits. Report these as incidental-skill diagnostics;
they do not veto spatial progress by themselves.

## Resources, stopping, and preservation

- CPU only; three PyTorch threads; no CUDA.
- Maximum cumulative study runtime: 3,600 seconds.
- Peak working-set guard: 10.5 GiB.
- Incremental study storage limit: 1 GB.
- Use one fixed seed and one development round; no 3,600-cycle training.
- Stop on integrity, split-isolation, invalid-state, or resource-limit failure.
- Preserve GENESIS-15, GENESIS-06, GENESIS-20, GENESIS-21, all earlier
  checkpoints, original verdicts, and species/individual identities.
- This simulation study does not qualify the model for home-caregiver or
  physical-robot deployment.

## Required pre-training gate

Register a fresh AutoResearch adapter and tests, bind reviewed development
prompt fixtures to the actual single-frame and three-frame builders, and
complete prompt-family review before `develop`. Review rendered transcripts
including empty, shortest, and longest histories and verify that neither
teacher actions nor protected information can enter prompts. Run development,
inspect the locked choices, and commit the choices before any protected
evaluation. Do not promote a research checkpoint automatically outside the
standing research-baseline rule.
