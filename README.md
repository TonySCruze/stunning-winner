# EvoMind

**[Current Qwen candidate](research/GENESIS-04-report.md)** — Qwen3.5-0.8B in direct mode. The founder stays frozen. Isolated GENESIS-05 training is authorized. The two historical SmolLM2 base comparisons require re-downloading their pinned files.

**[Evo-002 developmental milestone](research/Evo-002.md)** — Willow and Alder at `rc01-recovery` are the current references for goal-directed behavior. Select that snapshot explicitly. Both retain Evo-001 ancestry. Rowan is an unused starter.

A local CPU laboratory for studying how much a finite neural network can learn and reuse. The project began by asking whether a network could apply two familiar actions together when it had never seen that ordered pair.

The original language-model studies used SmolLM2-135M Base. Earlier developmental work used SmolLM2-135M-Instruct; the pinned instruction model is installed and reference-verified. See the [development diagnostics](research/instruct-diagnostic-report.md). [Development priorities](research/development-priorities.md) describe the goal of improving useful combined-system capabilities through experience within finite neural capacity, including learning supported by tools and memory.

The cumulative-learning study, [LM-N05](research/LM-N05-report.md), extended learning to four lessons in three fresh worlds at a fixed 134,515,008 parameters. Replay-trained final unaided scores were 6/8, 8/8 and 6/8; current-only scored 6/8, 8/8 and 8/8. All worlds met the prospective net-growth criterion, but replay lost two earlier answers in one world and unrelated replies degraded. All arms reached 8/8 with identical retrieval. [LM-N04](research/LM-N04-report.md) supplied the earlier two-lesson acquisition result and [LM-N03](research/LM-N03-report.md) established the matched-retrieval control. These are native-model last-layer fine-tuning studies, without LoRA or Sculpt architecture. An earlier protected language study is [LM-I01](research/LM-I01-report.md). The subsequent [LM-N01 natural-response study](research/LM-N01-report.md) stopped at development review because its scoring-feasibility rule failed; its protected evaluation was not run. Its small measured gain did not meet its frozen gate, and its arithmetic tasks and yes/no response instruction limit interpretation. Later [response-format diagnostics](research/format-diagnostic-150-report.md) are exploratory development evidence, not a new protected learning result. Future work should return to the broader goal in the development priorities rather than defaulting to these narrow tasks or formats.

## Species, individuals and the gallery

**Evo-001 is our first species. Calendar Learner is its founding individual.** [Definitions and current implementation handoff](research/species-and-individuals.md) distinguish creating a new individual from restoring an existing one. Use [release, creation and restoration commands](research/species-and-individuals.md#using-evo-001-v1) to start an independent individual or recover an existing one.

Run `python -m organism_gallery serve --port 8765` and open http://127.0.0.1:8765 to revisit preserved organisms, select historical versions, chat and check capabilities. `python -m lineage.practice_cli organisms/evo-001 plan` shows the bounded practice/rehearsal queue. [Usage, recovery and portable backups](research/organism-gallery-and-practice.md).

## Longitudinal learning foundation

[The longitudinal plan](research/immediate-testing-goal.md) led to the completed LM-N09/N10 studies and the persistent practice/gallery implementation. LM-N11/N12 examined response presentation. Follow the [current species/individual handoff](research/species-and-individuals.md) rather than restarting completed work or following historical next-test suggestions. Keep the current model and final-block update configuration fixed.

## Persistent lineage

The local lineage loop records verified experiences, trains candidate descendants and checks new gains against earlier-answer losses before advancing its accepted checkpoint. Candidate rejection, failure and process interruption preserve the accepted parent. Checkpoints, responses, costs and decisions remain available for review.

Run `python -m lineage --help` from this repository. [CLI examples, acceptance limits and recovery behavior](research/lineage-loop.md) describe the implementation and its verification. The default CPU backend uses the pinned SmolLM2 model with native final-block updates. [LM-N08](research/LM-N08-report.md) is the latest archived protection pilot, following the rule-transfer and extra-practice results in [LM-N06](research/LM-N06-report.md) and [LM-N07](research/LM-N07-report.md).

## AutoResearch v0.1

Run `python -m autoresearch check` for routine testing. Run `python -m autoresearch verify H4-P03` to reproduce the archived analysis and generate a compact report. Repeating fits requires the explicit `--replay` option. Prefer lower-cost available research models under the user's current preference. The local runner pauses between development and held-out evaluation for review.

[Workflow, recovery and registration for new studies](research/autoresearch.md)

## Context switching · H4-P04

External switching preserved all original predictions. Sculpt-1 answered both rules correctly on 9.32% of conflicts averaged across ten worlds, below the 50% target. [Report](research/H4-P04-report.md) · [Handoff](research/H4-P04-handoff.md)

## Combined disruptions · H4-P03

On unseen combinations, the selector retained 97.1% of original answers and solved 39.8% of changed cases. Its advantage over channel updates came from avoiding damage when both inputs and dynamics changed with the channel intact.

[Study and limitations](research/H4-P03-report.md) · [Handoff](research/H4-P03-handoff.md)

## Learned update choices · H4-P02

A 326-parameter selector learned to switch between six update strategies. It beat a fixed channel-only strategy on a weighted adaptation and retention score, largely through output renaming. It lost access to the old names and did not beat channel-only updates on reduced widths.

[Read the decision study, retention results and replay instructions](research/H4-P02-report.md)

## Selective adaptation · H4-A01

After replacing the communication channel, updating both channel matrices alone restored 95.4% accuracy on the hardest held-out cases. Unrestricted updates reached 80.0%. When only one side could change, the output side transferred better.

[Read the component comparisons and rollback evidence](research/H4-A01-report.md)

## Internal filtering · H4-I01

With binary outcome feedback and no single-move training, a learned 16-value channel solved 94.4% of unseen cases. A fixed random channel reached 96.5%. The network learned to use the narrow channel, but the experiment found no clear benefit from training the filter itself.

[Read the internal filtering study and replacement checks](research/H4-I01-report.md)

## Replication · H4-R01

Across ten new worlds, staged input solved 58.2% of withheld pairs versus 23.8% for joint input. Interventions found that the network used a shared signal for the first move's destination. An exploratory external filter raised performance to 76.9%. That figure measures assisted performance.

[Read the evidence, limitations and reproduction steps](research/H4-R01-report.md)

## First result · H4-P01

Each world has twelve locations and six actions. Each action consistently rearranges the locations. The network sees a starting location and two action IDs and predicts the destination. The simulator keeps the intermediate location hidden.

| Input schedule | Single moves | Trained pairs | Unseen pairs | Mean training time |
| --- | ---: | ---: | ---: | ---: |
| Both actions up front | 98.6% | 97.0% | 27.3% | 3.45 s |
| Second action delayed | 96.3% | 96.9% | 60.6% | 3.49 s |

Legend: Input schedule describes when the two action IDs are provided. The three accuracy columns are percentages on single moves, trained pairs and unseen pairs, respectively, averaged across three worlds after training. Mean training time is seconds per run, excluding checkpoint I/O and evaluation.

Both networks used 1,066,764 parameters under a 1.1M ceiling, two passes through the same learned block and 220 optimizer steps. The staged model solved 34, 59 and 38 of 72 withheld cases across the three seeds. The joint model solved 15, 30 and 14. The mean advantage was **33.3 percentage points**. Single-action accuracy declined slightly. Timing covers training steps and excludes checkpoint I/O and evaluation.

The staged design supplies a useful ordering cue. Its advantage warrants replication. This experiment cannot tell us whether the network discovered a reusable procedure. The 216 cases share three worlds, so treating them as independent replications would overstate the evidence.

[Protocol](research/protocol.md) · [Raw results](research/H4-P01.json) · [Research ledger](research/research_ledger.jsonl) · [Historical research queue](research/roadmap.md)

## Run locally

From this folder in PowerShell, using Python with PyTorch installed, run

~~~powershell
python -m unittest discover -s tests -v
python -m evomind.lab runs/reproduction
~~~

On a fresh machine create a virtual environment and install requirements.txt first. The synthetic pilot used Python 3.13.2 and PyTorch 2.10.0+cu126 on CPU with two threads, an Intel i7-10750H, 12 logical processors, 15.87 GiB of RAM, AVX2 and oneDNN available. That pilot needs no GPU, teacher, external retrieval, downloaded weights or API key. Language-model studies require their separately pinned model files and dependencies.

Repeat the same command to resume from the last complete checkpoint. Completed arms are rescored. Each folder holds a manifest, append-only events, final results and six local checkpoints of about 12.8 MB each. The original run is in runs/pilot. Checkpoints are excluded from Git. Use a fresh directory for new code or settings. After an error, inspect events.jsonl before retrying. A machine interruption may leave a temporary file. Only complete checkpoints are loaded.

### EvoRoom guided practice

Run `python -m evoroom --port 8765` and open http://127.0.0.1:8765. Choose a model arm before the episode, optionally enter a mentor tip below Goal, reset to a practice room, then use **Auto Run**. The model arm is fixed until reset. Research arms load hash-verified checkpoints. `genesis20-lineage-trained` maps GENESIS-20's text-trained heuristic adapter onto the GENESIS-21 multimodal lineage base; it was not vision-trained. GENESIS-21 `08-lineage-trained` uses the GENESIS-06 final MLP, GENESIS-15 adapter and its continued vision LoRA. GENESIS-22's experimental arms use the pinned GENESIS-15 lineage and return a concise visible Observation/Next/Action self-report; the three-frame arm sees the current view and two prior views, while the matched single-frame arm sees only the current view. Browser Auto Run also supplies chronological prior actions and simulator feedback. First model load may take longer; only one arm is held in memory at a time. Mentor tips are included in each prompt and recorded in the replay. Prompted practice does not train or update lineage weights. These research arms are not promoted baselines; keep guided runs separate from frozen protected evaluations.

## Project scope

[Foundation v1.0](research/foundation.txt) is the original supplied file. [Addenda A–C](research/addenda.md) translate the extensions into research questions. [AGENTS.md](AGENTS.md) gives future Codex sessions the research rules.

This repository began with an isolated composition study. The staged network is an early Sculpt-1 candidate. Base and instruction-model references have since been locally verified through limited reconstruction checks. Adaptive connectivity, SIMS, autonomous research and the full Dream–Wake lifecycle remain open work.

## Compact local checks

Run `python check_lab.py` from this folder for the full unit suite. Add `--p03` to audit the original local files, refit the selector and compare the entire recomputed archive with the published one. Add `--p03 --replay` for the full check including all 80 selected actions. The latter two modes need the [original checkpoints and episode files](research/H4-P03-replay.md).

Each invocation writes separate logs under runs/checks. A failed stage stops the command with a nonzero exit and a short diagnostic. A negative scientific finding is a valid result. The command keeps that decision separate from verification success. It makes no model API calls. New studies need their own frozen scoring and audit steps.

## Answer, Calculate or Ask

From this checkout in the original Python environment run

~~~powershell
python -m organism_gallery serve --port 8765
~~~

Visit [Willow](http://127.0.0.1:8765/#willow) or [Alder](http://127.0.0.1:8765/#alder). Choose a version and Power up. Conversation continues a chat. For an isolated prompt choose Independent task with the calculator enabled or disconnected. Try “Use the calculator for 31 times 22” and inspect Observation record. Each task starts fresh. A request can fail or terminate without an answer. View history shows raw turns, tool observations, termination, version and developmental events. Check capabilities runs public probes. View practice plan shows eligible lessons without fitting. Rejected snapshots are for inspection only.

Read the [developmental curriculum](research/developmental-curriculum.md) and [MC-01 design](research/MC-01-protocol.md). Keep protected study questions out of chats and lessons.

Current handoff is [MC-01](research/MC-01-report.md). Willow and Alder passed native development gates but failed protected completion. Preserve inherited snapshots and reviewed evidence. MC-02 is a proposal only.

### Structured task interfaces

[MC-02 report](research/MC-02-report.md). With Pydantic 2.12.5 installed, run python -m organism_gallery serve --port 8765. Select Independent task, then choose A for original output, B for schema validation with one retry, C for joint constrained decoding or D for staged generation. Inspect the turns for the actual generated text. D assembles the typed request from separate generations. The calculator toggle controls execution independently of interface selection.
See [MC-03 isolated cognitive skills and composition](research/MC-03-report.md). Run python -m autoresearch verify MC-03 with the original runs/MC-03 files for archive comparison.
See [MC-04 operation encodings](research/MC-04-report.md) and [PA-01 prompt audit](research/PA-01-report.md). Recheck the archives with python -m autoresearch verify MC-04 and python -m autoresearch verify PA-01 in the original checkout.

## Natural messages and calculator use

New conversations include the selected individual's name and actual tool permissions. A conversation is text only. For a separate question, open Independent task in the gallery. Natural request lets the model choose whether to invoke the calculator. Calculator exercise explicitly supplies the tool choice. The expression still comes from the model. Read the recorded execution status and expression before trusting a claimed answer. The model can give a wrong expression, claim tool use without a call or misreport a result.

~~~powershell
python -m organism_gallery serve --port 8765
python -m organism_gallery task willow "How many wheels are on 18 tricycles?"
python -m organism_gallery task willow "What color is the sky on a clear day?" --calculator off
python -m organism_gallery task willow "Use the calculator for 37 times 24." --calculator directed --snapshot inherited
python -m organism_gallery history willow
~~~

The server runs until stopped. Use a second terminal for CLI examples. Tasks create interaction records and do not train the checkpoint. [Prompt quality and review requirements](research/prompt-quality.md) explain the supplied prefixes, native chat roles, validation and experimental limits.
See [PA-02 results and live prompt version](research/PA-02-report.md). Verify with python -m autoresearch verify PA-02.
See [RC-01 partial recovery](research/RC-01-report.md). In the gallery compare Willow or Alder at Current accepted organism versus rc01-recovery. For a clean starter select Rowan. Verify with python -m autoresearch verify RC-01.

## Persistent dispatch

See [LIFE-01 results and launch instructions](research/LIFE-01-report.md) and the [lifelong learning specification](research/lifelong.md). Run `python -m organism_gallery serve --port 8765` and open [the journal](http://127.0.0.1:8765/life).

See [LIFE-02 recovery results](research/LIFE-02-report.md) and the [side-by-side recovery journal](http://127.0.0.1:8765/recovery).

[Daily learning results](research/LIFE-03-report.md) and [gallery journal](http://127.0.0.1:8765/daily).

[LIFE-04 probability audit](research/LIFE-04-report.md) and [interactive prompt explorer](research/LIFE-04-explorer.html).

[LIFE-05 structured dispatch prompts](research/LIFE-05-report.md)

[LIFE-06 checkpoint comparison](research/LIFE-06-report.md) and [paired responses](research/LIFE-06-viewer.html)

[LIFE-07 memory comparison](research/LIFE-07-report.md) and [history viewer](research/LIFE-07-viewer.html)

[LIFE-08 calendar, tools and episodic memory](research/LIFE-08-report.md) · [Depot calendar](http://127.0.0.1:8765/calendar)
[LIFE-09 dated recall and changed destinations](research/LIFE-09-report.md)
[LIFE-10 on-demand recall and customer questions](research/LIFE-10-report.md)
[LIFE-11 feedback formats](research/LIFE-11-report.md) and [LIFE-11B worked examples](research/LIFE-11B-report.md)
[LIFE-12 foundational training](research/LIFE-12-report.md) · [Decision journal](research/LIFE-12-journal.md)
[LIFE-13 independent library retrieval](research/LIFE-13-report.md) · [Decision journal](research/LIFE-13-journal.md)
[LIFE-14 campus learning](research/LIFE-14-report.md) · [Daily and overnight journal](research/LIFE-14-journal.md)
[LIFE-15 rehearsal and greenhouse transfer](research/LIFE-15-report.md) · [Action and credit journal](research/LIFE-15-journal.md)
[LIFE-16 simulated practice](research/LIFE-16-report.md) · [Feedback journal](research/LIFE-16-journal.md)
See [LIFE-17](research/LIFE-17-report.md) for the controlled Alder replay and transfer results.
See [LIFE-18](research/LIFE-18-report.md) for days 65–68 and graduated feedback.
See [LIFE-19](research/LIFE-19-report.md) for progress credit and recovery tests.
The owner lifted the training hold. LIFE-19 remains archived at day 72. See [pipeline validation](research/PA-04-report.md) and [paired observation comparison](research/PA-05-report.md).
See [GENESIS-01](research/GENESIS-01-report.md) for the clean day-zero research founder and [curriculum](research/GENESIS-curriculum.md).
See [GENESIS-02](research/GENESIS-02-report.md) for the first instruction-training branch.
See [GENESIS-03](research/GENESIS-03-report.md) for the matched underperformance diagnosis.
