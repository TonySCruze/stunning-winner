# Longitudinal experience-feedback plan and completed rounds

Status: retained planning history. LM-N09/N10 and the adaptive practice/gallery implementation completed the initial rounds below. Follow [the current species/individual development handoff](species-and-individuals.md); do not automatically restart this plan or its old follow-up suggestions. Original findings and protocols remain unchanged.

> Move from “Can a fresh model learn this lesson?” to “Can this same organism keep learning from its accumulated experience?”

## Original implementation and testing directive (historical)

Continue EvoMind’s development by implementing and testing one persistent organism that learns from accumulated experience across a sequence of lessons.

First read AGENTS.md, inspect the working tree and recent commits, and review the existing implementation and research history. Relevant starting points include development-priorities.md, lineage-loop.md, lineage-scoring-correction.json, the lineage package, and LM-N05 through LM-N08 protocols, reports and results.

Build on the existing persistent lineage and candidate acceptance/recovery loop. Do not recreate completed functionality. Keep the current SmolLM2 model and final-transformer-block training configuration: 134,515,008 total parameters and 3,540,096 eligible for updates. Do not expand trainable layers or add parameters in this experiment.

Goal: sustained learning from accumulated experience at fixed neural capacity, with acceptable losses. Reading memory changes available context; training changes weights. Neither alone establishes useful reflection or generalization.

## Experience feedback loop

1. Record task attempts, responses, verified outcomes and feedback.
2. Make relevant past experiences available through retrieval.
3. Allow an explicit review step that proposes explanations or better approaches. Treat reflections as hypotheses, not verified facts.
4. Curate training examples from verified experience.
5. Train candidates from the current accepted descendant.
6. Evaluate new learning, earlier lessons and unrelated behavior before accepting a candidate.
7. Preserve rejected attempts and their explanations in external history. A rejected candidate must never silently become the parent.
8. Permit bounded retries informed by earlier failures, with explicit compute and retry limits.

A saved checkpoint does not reflect independently between runs. Implement review explicitly and distinguish model-generated reflection from agent/operator curation. Failed attempts can inform later development through external history without accepting their weights.

## Evaluation integrity

- Validate scoring against correct paraphrases, wrong answers, contradictions and ambiguous responses before relying on it.
- Use multiple independent probes where practical.
- Resolve uncertain scoring without automatically recording an organism failure.
- Keep protected evaluation questions and answers out of retrieval, reflection and training. Development feedback may guide retries; protected results must not become retry feedback or influence candidate selection.
- Preserve original results and record scoring corrections separately.

## Bounded longitudinal study

Use a fresh research ID, falsifiable prediction, prospective protocol and explicit resource/failure limits. Compare an unchanged baseline with the same retrieved history against the continuing trained lineage with that history. Include unaided evaluations of both to measure learning that persists without retrieval. Keep retrieval content/settings and exposure accounting explicit; do not give the trained arm privileged evaluation information.

Track per lesson and cumulatively:

- New gains.
- Earlier losses and recoveries, including individual answer transitions.
- Unrelated behavior changes.
- Accepted and rejected candidates.
- Training time, peak memory, and retrieval/training costs.

Inspect existing evaluation and recovery gaps first, implement what is necessary, run appropriate checks, then execute the bounded study through AutoResearch development, committed review choices and protected evaluation. Preserve checkpoints, raw responses, protocols, code, tests, costs, failures and results. Update research documentation and commit completed work.

Modest gains are useful if losses remain acceptably small. Choose loss budgets prospectively and report individual gains and losses, not just net accuracy. Do not infer indefinite learning or broad retention from a small study. Finish with what was implemented, what the evidence supports, what remains uncertain and the commit ID.

## Scope and completion

The immediate objective is this feedback loop and its bounded longitudinal demonstration. Evaluator validation and capability coverage support that objective rather than forming an unrelated research detour. Related-task pressure and simplicity bias remain optional design considerations; PRH/JEPA, pruning, additional protection-method comparisons and multi-block fine-tuning are deferred.

This round is complete when the necessary implementation and checks, bounded study (or documented development stop), archived evidence, updated docs and commit are finished. Do not automatically launch another study. Historical protocols, frozen decisions and empirical findings remain unchanged.

## Completed round

[LM-N09](LM-N09-report.md) implemented and tested the loop. The zero-loss prediction failed despite final acquisition. Its evaluation concerns were addressed prospectively in LM-N10; this is not an instruction to rerun LM-N09.

## Owner correction after LM-N09

LM-N09 explicitly appended Answer in one word to training, development and protected prompts. Its unchanged controls had a strict-format floor that hid semantic damage. Do not reuse journey9 prompt builders for the next study. Preserve journey9 and the locked LM-N09 evidence as historical artifacts.

LM-N10 was selected next and has since completed: natural-response longitudinal learning with meaning-based acceptance, multiple development wordings, and unrelated controls with demonstrated initial competence. The correction itself started no training. Keep protected feedback out of retries. Validate the evaluator before development training, then use bounded training adjustments and rehearsal to seek acquisition without the observed unrelated-answer spillover. A better gate detects damage; training must still demonstrate that it can avoid it.

The active lineage intake, cycle and native backend now reject common one-word/only-answer instructions by default, including inherited records and adapter replay rows. Separate intentional format tests must explicitly declare response_mode=format_test. This opt-in is not appropriate for LM-N10 knowledge/retention probes. The original journey9 adapter remains frozen; reproducing its original execution requires its archived code revision, rather than silently relaxing the new default. Existing lineage source fingerprints require the documented explicit compatibility upgrade. The 48-token generation cap remains a resource limit, not a one-word constraint; inspect truncation and select a sufficient prospective cap before locking LM-N10.

## LM-N10 completed

[LM-N10](LM-N10-report.md) passed on three calendar lessons. All six final unaided answers and all three protected controls were correct. Retrieval alone matched city accuracy. Keep the limited task range, shorter explanations and projection of the last taught city onto new festivals in view. No follow-on run has started.

## Standing rehearsal guidance

The owner accepts rehearsal as a critical part of learning. Continuing learning with rehearsal counts as progress; no-rehearsal learning is not an acceptance requirement. Unaided testing removes inference-time notes, not earlier training exposure. Track rehearsal costs and preserve protected-data isolation. See [the standing development decision](development-priorities.md#owner-decision-rehearsal-is-part-of-learning).

## Current handoff

The owner subsequently selected species-based distribution and independent individual identities. Evo-001 is the species, not the UUID of every organism created from it. Follow [species and individual identity](species-and-individuals.md) and [the implemented gallery/practice guide](organism-gallery-and-practice.md). Rehearsal remains an accepted learning mechanism. No old follow-up in this planning history overrides that handoff.
