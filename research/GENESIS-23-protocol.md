# GENESIS-23 | Establishing a 3D spatial reference

## Question and handoff

What can the already visually trained GENESIS-21 lineage do in fresh EvoRoom
tasks when given the current view, two preceding views, action/feedback history,
and a short visible Observation/Next/Action format? This establishes a
spatial-specific behavioral reference before another training round; it does
not replace the general GENESIS-15 research baseline.

GENESIS-21's lineage-trained branch had 1/4 exact development actions before
and after its visual fit, completed 0/1 full development rollouts, and selected
`move_forward` on all 20 rollout steps. It retained 6/6 GENESIS-14 development
actions. These results show visual experience was added, but do not demonstrate
successful 3D navigation. The branch is an empirical continuation point, not a
successful spatial model. See [the development review](GENESIS-21-development-review.md).

The GENESIS-22 attempt began an unnecessary untrained GENESIS-15 spatial
baseline and was stopped by the owner after 1,409 seconds, before baseline
evaluation completed. It produced no training updates, choices, or model
checkpoints. Preserve that interrupted run; do not resume it.

## Prediction and failure criterion

Predict that the GENESIS-21 lineage-trained checkpoint will complete at least
one of four fresh protected block-in-bin episodes and correctly distinguish
not-yet-seen from earlier-view evidence on at least three of four frozen
supplied-state probes. The prediction fails if either threshold is missed.
This small baseline estimates the current starting point; it does not establish
broad spatial competence or qualify any model for deployment.

## Frozen reference and environmental control

- **Model reference:** exact `runs/GENESIS-21/08-lineage-trained.pt`, loaded
  over the pinned GENESIS-15 candidate-two adapter and GENESIS-06 epoch-three
  MLP. No weights are updated.
- **Inference condition:** current RGB view plus at most two immediately
  preceding frames, episode action/feedback history, and the GENESIS-22
  structured response prompt. This deliberately measures the current browser
  spatial interface, not a reproduction of GENESIS-21's original single-frame
  prompt.
- **Environment control:** the procedural teacher must complete every
  development and protected room within the 24-action cap. This checks task
  solvability; teacher actions are never model inputs.
- Do not evaluate an untrained GENESIS-15 arm. Keep the general
  `research/research-baseline.json` unchanged. GENESIS-21 is retained as the
  spatial reference regardless of whether the prediction passes.

## Tasks and data isolation

Use deterministic block-in-bin rooms with varied target colors, start poses,
object positions, and one distractor. Keep the action budget at 24.

- Development rollouts: seeds 2301-2302.
- Development probes: search seeds 2311-2312 and earlier-view memory seeds
  2313-2314.
- Protected rollouts: seeds 2401-2404.
- Protected probes: search seeds 2411-2412 and earlier-view memory seeds
  2413-2414.

All rosters are disjoint. The four protected probes are separate from the four
protected rollout rooms. The renderer verifies that search probes contain no
target-colored pixels in the target's projected footprint and memory probes
show the target in an earlier frame but not the current frame.

Protected layouts, answers, and traces are not used in development, training,
prompt review, or selection. The study performs inference only and writes
protected results to the research archive, never routine EvoRoom replay storage.

The model must return exactly:

~~~
Observation: <brief visible evidence or uncertainty>
Next: <brief strategy>
Action: <one legal action>
~~~

This observable self-report is not evidence of private chain of thought.
Malformed or non-action responses remain invalid; never substitute a guessed
action.

## Outcomes and costs

Report every rollout and probe, completed episodes, steps, invalid responses,
repeated rejected actions, successful recovery after feedback, action accuracy,
and renderer-verified visibility-report accuracy. Record exact checkpoint and
ancestor hashes, all seeds, model parameter counts, frame counts, visual and
text token counts, CPU wall time, peak working set, and study storage.

## Limits and review gates

- CPU is the default. Set `EVOMIND_DEVICE=cuda` explicitly to use CUDA;
  supported CUDA devices are pinned into the run metadata. Keep the same
  device selection for development and protected evaluation. Do not combine
  CPU and CUDA results as one condition.
- Use native float32 on both devices; do not silently enable reduced precision.
- Three PyTorch CPU threads. Host working set is capped at 10.5 GiB and
  accelerator reserved memory at 13 GiB.
- Maximum cumulative AutoResearch runtime: 3,600 seconds.
- Incremental study storage limit: 1 GB.
- No fitting, optimizer updates, checkpoint selection, promotion, or species
  identity changes.
- AutoResearch streams stage output and writes heartbeat/last-output status to
  its manifest. Inference emits a callback before and after every model action
  or probe. A long inference must remain visibly active.
- Commit protocol, code, tests, and development-only reviewed prompt fixtures
  before `develop`. Inspect and commit the parent-only choices before
  `evaluate`. After audit, record the spatial reference separately from the
  general research baseline.
