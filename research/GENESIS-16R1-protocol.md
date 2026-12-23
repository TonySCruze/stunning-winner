# GENESIS-16R1 | Measure transfer into unfamiliar worlds

## Question and prediction

Can the unchanged GENESIS-15 baseline carry useful evidence gathering, feedback handling and completion behavior into two unfamiliar environments? Evaluate the frozen model without training or updating its memory. GENESIS-17 can use these findings to design subsequent training.

Predict that in each world the model will choose at least 18/24 correct next actions and complete at least 4/6 jobs within eight turns, with at most one premature probe and one premature job. All conditions must hold in both worlds for the bounded prediction to pass. Preserve the individual world results if it fails.

## Environments

Event scheduling requires reading an event brief, checking room availability and features, reserving a suitable room and acknowledging confirmation. Some reservations encounter a real availability change. The model must refresh the information and revise its choice.

Record reconciliation requires reading a register, a draft and the applicable policy, resolving the discrepancy using the named source, and acknowledging confirmation. Tool names, arguments and feedback differ across worlds. The simulator accepts any order of necessary information requests.

The tools supply facts and feedback. The model selects actions. A lucky guess without the required evidence is rejected. A valid reservation that encounters an unexpected availability change receives credit for the action and feedback to refresh. Done before confirmation is premature.

## Design and isolation

Use Qwen3.5-0.8B with the inherited GENESIS-06 final MLP and GENESIS-15 candidate two's multi-layer LoRA. Pin the checkpoint hash and seed 4016. Restore weights for inference only, freeze all parameters, and use no optimizer, updates, training examples or memory writes. Preserve the existing research baseline.

Two development jobs per world check the interface and resource use. The development phase records the unchanged model's behavior and locks the checkpoint and protocol. It performs no candidate selection. Review the development evidence and commit the choices before protected evaluation.

Each world has six protected jobs. Four supplied states per job measure the initial choice, a partial-information state, a rejected action and a confirmed state. Separately, full rollouts start from the original request and may receive feedback and retry for up to eight turns. Supplied probe histories and actual rollouts are reported separately. Protected tasks and traces stay out of training and memory.

Use greedy decoding, a 64-token output limit, batches of four and three CPU threads. Batch independent rollouts while retaining each job's history and termination. Record actions, errors, premature stops, changed availability, completions, time and peak memory.

## Resources and stopping

The planning estimate is 1.5 times the GENESIS-15 cumulative runtime plus 600 seconds, about 4,359 seconds including the initial development assessment. This is an unmeasured estimate for GENESIS-16R1. Cap cumulative wall time at 5,400 seconds and incremental storage at 1 GB. Stop on integrity failure or budget exhaustion. Preserve partial evidence. No new checkpoint is expected.

## Interpretation

Success shows bounded behavioral transfer with tools available. It does not identify how much came from pretrained abilities or earlier GENESIS training, establish autonomous curriculum selection, or demonstrate learning new weights. Compare observed failures and costs when planning GENESIS-17. Keep species identities and prior checkpoints unchanged.

## Revision R1

The initial development assessment exposed a scoring defect. Slot arguments such as "Monday Morning" and "monday-morning" referred to the same slot. R1 accepts equivalent whitespace, underscore and hyphen separators. No protected assessment ran under GENESIS-16. The cumulative budget includes its development cost. All other study rules remain unchanged.
