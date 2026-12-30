# AutoResearch v0.1

The researcher leads scientific design, reviews decisions, interprets results and approves the research record. Prefer lower-cost available models under the user's current preference and follow any study-specific model instruction. Local Python handles repetitive work. The runner does not select a Codex model, call an API, modify Git history, promote a checkpoint or start another study.

## Everyday use

Run from the EvoMind root in the original Python environment.

~~~powershell
python -m autoresearch check
python -m autoresearch verify H4-P03
~~~

The first command runs the full verbose unittest suite and returns a compact result. The second refits the selector, compares the rescored archive and audits records and parent hashes. It requires [the original local evidence](H4-P03-replay.md). H4-P03 is closed to development and evaluation. Routine evaluation and verification do not rerun fits or the unit suite automatically. Add `--replay` only when a particular concern or request warrants repeating fits, and `--checks` when a fresh unit-suite run is warranted. Development and `check` still run the suite.

## CPU and CUDA

The GENESIS-21 multimodal loader and engine functions accept an explicit device
and default to CPU. The frozen GENESIS-21 and GENESIS-22 study entrypoints stay
bound to their existing protocols; setting an environment variable does not
change those conditions. GENESIS-23 is inference-only and reads
`EVOMIND_DEVICE` (default `cpu`); use the same value for development and
evaluation because the device and GPU identity are pinned in run metadata. On
Windows PowerShell, set `$env:EVOMIND_DEVICE = "cuda"` before invoking that
study. Future training studies must explicitly select and pin their device.
Do not enable CUDA for a protocol that does not allow it, or combine CPU and
CUDA results as one condition.

GENESIS-23's first development attempt stopped before a scored result because
of a tokenizer mapping bug. GENESIS-23R1 is the fresh-ID correction with the
same inference-only criteria; it preserves the earlier runs and shares their
cumulative resource ledger.

LoRA adapter checkpoints are saved as CPU tensors and can be restored onto
either CPU or CUDA model weights. EvoRoom browser practice explicitly loads
models on CPU, so a CUDA-trained adapter remains usable there without CUDA.
The matching base model, adapter architecture, and tokenizer are still
required. Device-specific arithmetic can cause small output differences, so
pin the device for each comparison and verify the CPU behavior before using a
new adapter in browser practice.

Each invocation prints a unique local folder under runs/autoresearch. Read the short output first. For a verified study, report.md contains tables with legends and review flags. summary.json gives machine-readable decisions, results.json holds full evidence, and manifest.json records the stage commands, durations, execution status and study inputs. Stage logs retain details. The original study files stay in place. The generated review report does not replace the signed-off scientific interpretation.

A nonzero exit means stop and inspect the failed stage. An interrupted process may leave a running manifest. Check that the process has exited before retrying. Use the same phase to resume with intact underlying checkpoints and episode records. The runner rechecks earlier stages and the study package owns checkpoint validation. Keep failed attempts. A verified run can have scientific_pass set to false. Record that outcome without tuning on the test set.

Define what completes the current study and keep investigations proportionate to it. Investigate issues that block a required phase or materially undermine the result; record other questions for later. Once the locked evaluation and required checks are complete, preserve the result and its limitations, including any measured gain or loss, and return to the current project objective. Do not turn every uncertainty into another test or silently change a frozen gate.

## Registering the next study

H4-P03 and H4-P04 have archived adapters. H4-P04 exercised both live phases. See [its handoff](H4-P04-handoff.md). A new scientific question needs its own reviewed adapter. Never repurpose an archived ID or use the H4-P03 thresholds by default.

1. The researcher writes a new research/<ID>-protocol.md with hypothesis, controls, allowed data, failure criteria, seeds, resource limits, stopping rule and evaluation design. Implement the study in a separate package and register a Study in autoresearch/profiles.py with archived=False, a fresh runs subfolder and a study-specific summary callback. Commit the protocol, code, tests and configuration before development.
2. Run `python -m autoresearch develop ID` with the registered ID. This runs tests, prepares parents, evaluates development arms and generates research/<ID>-choices.json. The process ends there. Review the protocol, split protections and decision file and commit the choices before proceeding.
3. Run `python -m autoresearch evaluate ID`. The runner checks the committed inputs and receipt, refits choices before test adaptation, runs the locked evaluation, scores, audits and generates the review package. Replay is opt-in using `--replay` when warranted. A changed receipt, code, configuration, runtime or decision file blocks evaluation. Review any mismatch before restarting. Avoid concurrent runs on the same study.
4. Review anomalies and negative findings, check resources and independent evidence, and record the approved archive, interpretation, ledger and handoff. Mark the profile archived and commit. Use verify for later reproductions.

## Adapter contract

Follow the existing combined package command signatures. Each module receives the run folder first. prepare creates or validates parent checkpoints. study accepts dev, test or verify as the second argument. choose receives a destination for deterministic JSON decisions. It may read development outcomes and permitted diagnostic features only. score writes complete JSON evidence to its second argument. audit reads that evidence as its second argument. Return a nonzero exit on integrity failure. All modules must run locally and respect the protocol's resource budget. Keep timing out of decision files.

The summary callback receives the evidence and the committed decisions. Return a JSON-compatible dictionary containing passed and brief plus a Markdown report string. Independently check the decision rule, capacity, roster, controls and uncertainty. Put a legend immediately below each table. The runner cannot establish scientific validity merely by checking filenames or hashes. The study code and tests must enforce split isolation, resource accounting, checkpoint recovery and independent evaluation. Git checks cover the protocol, choices, tracked Python sources, configs and requirements. Include any additional dependencies or data fingerprints in the study audit.

For efficient chats, refer to the latest handoff and the short report. Bring in detailed logs for discrepancies and source code for scientific changes. No usage reduction is assumed until measured.

## Prompt review for live studies

Follow [prompt quality](prompt-quality.md). Before develop, commit research/<ID>-prompts.json using the PA-02 example. Both live phases validate the review before tests or model stages and bind its revision in the receipt. Historical verify requires no retroactive review. The runner does not contact a reference model. Obtain and attribute independent input where available and disclose any unblinded in-session reference assessment. Never send protected examples to a reference model.
