# GENESIS-24 | Search before action

## Question

Can a small supervised continuation of the experienced GENESIS-21 visual
lineage improve the habit of inspecting a 3D room before moving or interacting
when the requested object is outside the current view? Does that improvement
transfer to fresh EvoRoom tasks without a direction-specific prompt?

GENESIS-21's lineage-trained arm had zero completed development rollouts and
repeated `move_forward` on its only rollout. That is the motivating result,
not evidence that the parent already has useful visual control. GENESIS-22
provides prior art for procedural rooms, three-frame context, and simulator
feedback recovery, but its interrupted study is not resumed and its results
are not treated as GENESIS-24 evidence.

This study tests learned behavior from practice examples. It does not add a
user tip to the inference prompt or implement the browser's voice-of-god
interface.

## Prediction and failure criterion

Predict that the continuing GENESIS-21 candidate will:

1. complete at least 4 of 8 protected room tasks and at least 2 more than the
   unchanged GENESIS-21 parent and current official research baseline;
2. choose either `turn_left` or `turn_right` on at least 6 of 8 protected
   search probes where the target is not visible in the current frame; and
3. produce fewer repeated rejected actions than the parent and correctly
   classify target visibility on at least 6 of 8 protected probes.

The prospective prediction fails if any condition is missed. Report all
outcomes regardless. Exact teacher-direction accuracy is reported separately:
either scan direction is useful for the search-action criterion, and no
prompt or score requires looking left.

## Comparison arms

All arms use the same pinned multimodal Qwen3.5-0.8B model, float32 runtime,
frozen vision encoder, three-frame window, task prompts, simulator, and
protected examples:

1. `research-baseline`: current official GENESIS-15 candidate-two adapter
   with the GENESIS-06 epoch-three MLP, unchanged.
2. `genesis21-parent`: unchanged GENESIS-21 `08-lineage-trained.pt`.
3. `search-trained`: one continuing rank-8 text LoRA initialized from that
   exact GENESIS-21 checkpoint and optimized on GENESIS-24 practice examples.

The model has 852,985,920 total parameters, including a frozen 100,592,896
parameter vision encoder. The continuing LoRA has 2,654,208 trainable
parameters across 72 text-MLP projections. No other learned heads or routers
are added. GENESIS-15, GENESIS-06, and the GENESIS-21 parent remain unchanged.
This branch does not automatically replace the research baseline or change
species releases or individual identities.

## Practice curriculum and prompt behavior

Generate eight fresh practice trajectories from procedural layouts. Their
first states all begin with the requested block outside the first-person view;
the starting yaw varies so that four targets are initially to the left and
four to the right. Later states cover search, approach, pickup, carrying,
placement, completion, and simulator-rejected attempts followed by feedback.

Select and preserve 32 supervised states: all eight initial hidden-target
search states, eight feedback-recovery states, and 16 stage-balanced states.
Apply one AdamW update per selected state and one uniformly sampled earlier
state rehearsal after the first update: 32 updates and 63 total exposures.
Use seed 4024, learning rate `1e-4`, dropout `0.05`, and gradient clipping
at `1.0`. Start a fresh optimizer; keep one continuing adapter.

The simulator teacher may inspect the world state to label practice actions.
The agent input contains only the task, current RGB frame, up to two preceding
frames, prior actions and simulator feedback. No object coordinates, target
bearing, teacher label, protected trace, or user tip is inserted into the
agent prompt. When the target is absent from the available views, practice
labels inspect the room with a turn before approaching or interacting. The
turn direction varies with the procedural scene; evaluation accepts either
turn as a valid search action.

The reviewed system prompt is unchanged from GENESIS-22. It asks the model to
use only visible evidence and feedback, report uncertainty, choose a direction
itself, and produce the fixed `Observation` / `Next` / `Action` response.
Review and bind the exact development-only search and prior-view prompt
families in `GENESIS-24-prompts.json` before development.

## Frozen data and evaluation

| Split | Seeds | Use |
|---|---|---|
| Practice | 930001-930008 | Teacher-generated supervised training states only |
| Development rooms | 930011-930014 | Four full rollouts before and after training |
| Development probes | 930021-930024, 930025-930028 | Four hidden-target search probes and four prior-view probes |
| Protected rooms | 930031-930038 | Eight frozen full rollouts; 24 actions maximum |
| Protected probes | 930041-930044, 930045-930048 | Four hidden-target search probes and four prior-view probes |

Legend: **Split** names the role in the study. **Seeds** are deterministic,
disjoint procedural-layout identifiers, inclusive at both ends. **Use**
states which phase may access the data; protected examples are not available
to training, prompt construction, or candidate selection.

Measure both unchanged controls on the same development rooms and eight
development probes, then measure the trained candidate on those identical
development examples. Commit the development choices before any protected
inference. During evaluation, run all three arms on the same eight protected
rooms and eight separately seeded probes. Record each action,
response, feedback, completion, repeated rejection, visibility report,
inference token count, elapsed time, host working set, and CUDA peak.

The six established GENESIS-14 text probes are retention diagnostics. Report
their losses but do not use them as a universal veto on spatial improvement.
Protected frames, answers, replays, and reports remain research evidence only
and never enter training, rehearsal, prompt review, or selection.

## Resources and preservation

- Run on the connected NVIDIA Tesla T4 with CUDA; do not fit on local CPU.
- Float32 model and LoRA; frozen vision encoder; three CPU threads.
- Maximum cumulative study runtime: 3,600 seconds.
- Peak host working-set guard: 10.5 GiB.
- Peak CUDA-reserved guard: 13 GiB (the connected T4 reports 14.56 GiB).
- Incremental study storage limit: 1 GB.
- One development round, one 32-update training pass, and no long-cycle fit.
- Stop on lineage/hash, split-isolation, nonfinite-loss, invalid-state, or
  resource-limit failure.
- Preserve GENESIS-15, GENESIS-06, GENESIS-21, the GENESIS-22 interrupted
  study, all historical checkpoints, original verdicts, and identities.

This simulation result does not qualify the model for physical robotics or
unattended deployment.
