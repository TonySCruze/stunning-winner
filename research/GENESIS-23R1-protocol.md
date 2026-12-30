# GENESIS-23R1 | Establishing a 3D spatial reference

## Revision history

GENESIS-23 was started after its protocol and code were committed. Parent
verification and the unit suite passed, but its first development inference
failed while packaging a tokenizer result because a plain mapping was accessed
as an attribute. The attempt produced no scored development record or choices.
Subsequent attempts were stopped by the retained budget lock and the runner's
immutable-input guard. Preserve all three technical attempts and their manifests
under `runs/autoresearch/20261230-142800-768302`,
`runs/autoresearch/20261230-143101-758808`, and
`runs/autoresearch/20261230-143300-965095`.

Commit `2292815` fixes the mapping access and adds a regression test. R1 uses a
fresh study ID and folder as required by AutoResearch; the scientific question,
parent, prompts, seeds, scoring, and gates below are unchanged. The original
GENESIS-23 attempts remain technical failures, not behavioral results.

## Question and handoff

What can the already visually trained GENESIS-21 lineage do in fresh EvoRoom
tasks when given the current view, two preceding views, action/feedback history,
and a short visible Observation/Next/Action format? This establishes a
spatial-specific behavioral reference before another training round; it does
not replace the general GENESIS-15 research baseline.

GENESIS-21's lineage-trained branch had 1/4 exact development actions before
and after its visual fit, completed 0/1 full development rollouts, and selected
`move_forward` on all 20 rollout steps. It retained 6/6 GENESIS-14 development
actions. The branch is an empirical continuation point, not a successful
spatial model. See [the development review](GENESIS-21-development-review.md).

Do not resume the interrupted GENESIS-22 run or evaluate an untrained
GENESIS-15 arm. Keep the general `research/research-baseline.json` unchanged.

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
  structured response prompt. This measures the current browser spatial
  interface, not a reproduction of GENESIS-21's original single-frame prompt.
- **Environment control:** the procedural teacher must complete every
  development and protected room within the 24-action cap. Teacher actions
  never become model inputs.
- Preserve the GENESIS-15 general baseline, all earlier identities, and the
  original GENESIS-23 failure record.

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
prompt review, or selection. R1 performs inference only and writes protected
results to the research archive, never routine EvoRoom replay storage. The
development-only reviewed fixtures are in
[GENESIS-23R1-prompts.json](GENESIS-23R1-prompts.json).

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
text token counts, CPU wall time, peak working set, and study storage. Report
the technical GENESIS-23 attempts and their compute separately from R1's
behavioral outcomes.

## Limits and review gates

- CPU is the default. CUDA is opt-in through `EVOMIND_DEVICE=cuda`; the device
  is pinned in run metadata and must remain the same across phases. Do not
  combine CPU and CUDA results as one condition.
- Use native float32 on both devices; do not silently enable reduced precision.
- Three PyTorch CPU threads. Host working set is capped at 10.5 GiB and
  accelerator reserved memory at 13 GiB.
- Maximum cumulative runtime is 3,600 seconds and storage is 1 GB, shared with
  the preserved GENESIS-23 technical attempts. Their ledger records 59.515
  seconds and 212,943 bytes before R1's protocol and prompt fixture were added.
  Do not reset their ledger.
- No fitting, optimizer updates, checkpoint selection, promotion, or species
  identity changes.
- AutoResearch streams stage output and writes heartbeat/last-output status to
  its manifest. Inference emits a callback before and after every model action
  or probe. A long inference must remain visibly active.
- Commit this revision's protocol, code, tests, and reviewed development
  fixtures before `develop`. Review and commit the parent-only choices before
  any `evaluate` phase. After audit, record the spatial reference separately
  from the general research baseline.
