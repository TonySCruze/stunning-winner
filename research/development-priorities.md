# EvoMind development priorities

## Current research lineage

GENESIS-15 candidate two is the current research baseline after its successful protected comparison. Use [the baseline record](research-baseline.json) to restore the inherited model, adapter and optimizer. GENESIS-14 candidate two is its parent and recovery reference. GENESIS-12 language-only remains in the lineage. JEPA remains shelved.

Advance the research baseline for the next round when a candidate demonstrates stronger alignment with useful behavior goals under the study's prospective criteria, with acceptable losses and costs. Review and record the evidence, checkpoint hash and ancestry without waiting for another owner decision. Preserve earlier checkpoints and scientific verdicts. Species releases and individual identities remain separate decisions.


[GENESIS-16R1](GENESIS-16R1-report.md) assessed the unchanged baseline in scheduling and record reconciliation. It completed 0/6 jobs in each world. Keep GENESIS-15 as baseline. Use the findings to design GENESIS-17 training across fresh worlds, with protected transfer tasks kept separate.


[GENESIS-17](GENESIS-17-report.md) improved practice completion from 10/18 to 13/18 but completed 0/6 held-out audit jobs versus 5/6 for GENESIS-15. Retain GENESIS-15 as the baseline. The candidate reached five confirmed audit outcomes and repeated the marking action instead of acknowledging completion. Future practice should vary successful terminal states and verify actual completion across fresh worlds.

## Task judgment and sufficient progress

Follow the [refined task judgment heuristics](task-judgment-heuristics.md). GENESIS-18 development and the [18R1 frozen comparison](GENESIS-18R1-report.md) completed no record jobs in the measured sets. Keep GENESIS-15 as baseline. The selected GENESIS-18 checkpoint gathered some relevant evidence but did not turn it into completed records. The study used structured terminal decisions and did not train a separate reflection stage.

A future matched comparison of the original pretrained initialization and the continued lineage could measure useful acquisition and interference. Preserve the existing lineage and evaluate both on fresh tasks with comparable resources.

## Self-directed learning

Developers may provide foundational examples and training. The long-term goal is for each organism to identify gaps, decide when to recall experiences or seek examples, acquire knowledge from available sources, apply it and retry after feedback. Preserve the ability to act without an instructor. Verify tool choice, use of returned information and retention separately. Attribute every demonstration and distinguish guided practice from self-initiated behavior.

## Development handoff

The current handoff is [Evo-002](Evo-002.md). The goal is for an organism to understand its environment well enough to act on it, use feedback and improve its ability to achieve goals through experience. Start reports with what changed in that ability. Preserving every inherited SmolLM2 fact is optional. Judge tradeoffs by their effect on useful behavior. Define mission-relevant retention criteria prospectively.

These decisions guide future studies. The original foundation and historical protocols and results remain intact.

EvoMind starts with inherited abilities. The original language-model baseline was HuggingFaceTB/SmolLM2-135M Base. The project owner has now selected HuggingFaceTB/SmolLM2-135M-Instruct for the next studies. Preserve the Base reference and its findings; pin and verify the instruction model separately and follow its developer-supplied chat format and generation example. Record its exact revision, license and hashes, preserve the original and verify an EvoMind-controlled replica before modifying it. Its budget is separate from the small synthetic studies.

The primary goal is progressively improving useful capabilities through experience within a finite neural parameter limit, while managing loss of capabilities that remain valuable. An EvoMind system may use established architectures, pretrained models, training methods and external tools. Sustained, demonstrable development at fixed neural capacity with managed losses would be valuable even without a novel transformer replacement; claims about the scale or duration of an achievement must follow its evidence. Perfect retention is not required. Measure learning, generalization, retention and tradeoffs over time, alongside parameter count, experience, compute and memory costs. Evaluate the combined system and compare it with appropriate resource-matched alternatives. Do not assume that forgetting establishes reclaimed neural capacity.

Experience can include external information, tools, instruction and the organism's own memories. A useful improvement after research and Dream is positive even when those sources contributed. Attribute contributions and report resources to understand the system. External assistance is not itself a failure or penalty. Evaluate behavior without retrieval or teachers when that answers a specific scientific question. Emergence and internalization are valuable measurements when relevant, not prerequisites for developmental progress. Retain falsifiable predictions, protected evaluation and negative results, and distinguish failure of a particular prediction from the system's overall progress.

Language may help an organism describe experience, compare expectations with outcomes and guide subsequent learning. Coherent explanations do not establish that learning or self-refinement occurred. This is a hypothesis for future investigation.

## Human experience as motivation

The project owner described an automotive door-manufacturing line operating at roughly one door every 30 seconds, with monitors identifying components and supervisors assisting when needed. New workers were generally expected to reach workstation competence within two hours. The owner observed some tasks becoming understandable in 20–30 minutes, many in roughly one to one-and-a-half hours, and more variable tasks taking two hours or longer. These are personal observations, not controlled measurements. The count of opportunities is approximate, and comprehension, independent performance, safety, sustained production competence and later retention may differ. Monitors, prior skills, coworkers and supervisor assistance were part of the learning environment.

This experience motivates studying how a finite system acquires an unfamiliar task with support while preserving useful existing functions. It does not establish a quantitative retention rate, unchanged neural connections or representations, a universal two-hour threshold, or an equivalent number of digital training cycles. Measure retained behavior directly and separately investigate representations or connections when relevant.

## Measurement priorities after LM-I01

The project owner questioned the generic five-percentage-point gate used in LM-P01, LM-P02 and LM-I01. It was an exploratory operational target, not a validated minimum for useful development. Retain those studies' original gates and findings, but do not carry a five-point threshold forward by default. Prospectively justify any future decision threshold from a concrete intended use, measurement resolution and resources. Report effect sizes, per-task and per-class outcomes, losses, uncertainty and costs even when a particular target is missed; a small change may be meaningful or noise depending on the evidence.

Avoid assuming that low scores on arithmetic represent a general development failure. The SmolLM2-135M-Instruct model card reports 1.4% on five-shot GSM8K, which is a different task from our arithmetic probes. Select a broader range of tasks and establish usable starting performance, validity and retention probes on development examples before freezing a protected study. Explicitly investigate prompts and response constraints; the exploratory yes-bias diagnostics suggest that the instruction to begin with yes/no can change outputs substantially. They do not establish a general solution or exclude other causes. Preserve diagnostics and avoid using their examples as protected data.

## Current model guidance and uncertainty

For models currently used or being considered, consult current publisher documentation and relevant community observations online when planning tests or implementation, checking revision, dates and applicability. Distinguish publisher instructions, informal community reports and our own measurements; use sound applicable guidance without silently changing locked protocols. Preserve pinned artifacts and record relevant source links and model revisions. The owner regards Markdown as an exploratory one-off, not a standing requirement.

The owner proposes that internally conflicting information may help reveal uncertain self-knowledge. Treat this as a falsifiable hypothesis, not a finding: a parser failing to recognize an answer does not establish model uncertainty or contradiction awareness. Future work may separately measure explicit uncertainty or abstention, externally detected contradiction, calibration and intervention effects against correctness, and may use external tools and memory legitimately. Predefine scoring, retain raw outputs and use fresh protected data.

## Recorded small win: fixed-size cumulative fact learning (2026-12-11)

The owner recognizes LM-N05 as a small win toward EvoMind's goal: native SmolLM2-135M-Instruct continued acquiring facts across four lessons in three fresh worlds while remaining at 134,515,008 neural parameters. Replay-trained unaided final scores were 6/8, 8/8 and 6/8; all seven facts newly correct by lesson two remained correct at the end. This is evidence of bounded cumulative learning, with its actual scale preserved.

Retain the accompanying losses: two later-acquired answers were lost in one world, unrelated replies degraded, and current-only training matched or exceeded final replay accuracy. Lexical label credits do not establish full response quality. The method directly fine-tuned the existing final transformer block (3,540,096 parameters); it used no LoRA, Sculpt architecture or added neural parameters. See [the report](LM-N05-report.md), [handoff](LM-N05-handoff.md) and [evidence](LM-N05.json). Research code, tests, protocols, decisions and results are archived in Git; original local checkpoints/caches remain preserved under runs/LM-N05.

The owner previously proposed discussing a parameter-pruning system; that discussion is deferred behind the current longitudinal testing goal. Its mechanism and experiment design are pending that proposal. This milestone does not establish pruning efficacy, reclaimed capacity or capacity saturation. Preserve the current findings and original models as references for that discussion.

## Candidate direction: shared meaning and protected learning

The owner proposes considering Platonic Representation Hypothesis/JEPA findings alongside an analogy of older knowledge becoming shielded as new experience accumulates. Keep this as a future implementation hypothesis, without replacing the current model or starting another experiment. Separate better semantic training pairs from explicit protection of useful earlier functions; representation alignment alone does not establish continual-learning retention or pruning safety. Age and transformer depth are not interchangeable. See [source review and candidate tests](representation-consolidation-direction.md). Any subsequent study must preserve the measured gains/losses, strengthen unrelated-behavior scoring, account for all resources and use fresh protected data. The original geological pruning proposal remains only partially specified; no deletion mechanism is assumed.

## Supporting design considerations: multitask pressure and simplicity bias

The owner identified these as practical takeaways for fixed-capacity study design. They support, rather than replace, the current longitudinal testing goal. Prefer tasks that constrain a genuinely shared world state or reusable relation, and evaluate transfer to held-out combinations alongside new acquisition, prior loss and unrelated behavior. Test for easy shortcuts and negative transfer. Distinguish task diversity from curriculum effects with appropriate resource/coverage controls. Simplicity bias is not guaranteed useful compactness, and a fixed neural parameter count does not prove representation compression. Keep behavioral success separate from any mechanistic compactness claim; define additional evidence before making the latter. See [the candidate design requirements](representation-consolidation-direction.md). This updates study-design priorities without starting another run or changing the archived LM studies.


## Owner progress criterion after LM-N07

The owner accepts small or large learning gains and variable numbers of exposures, provided losses of useful abilities remain acceptably small. A modest gain can justify continued development even when a particular generalization hypothesis fails. Evaluate progress using acquisition, retained useful behavior, exposure and compute, rather than requiring an immediate breakthrough. Human learning variability is motivation for this criterion, not a measured equivalence between human and model learning.

Assess individual answer losses alongside net scores. An unchanged aggregate can conceal newly correct and newly incorrect answers. Define acceptable losses prospectively with task importance and measurement resolution, and retain every study's original frozen decision. LM-N07's related arm gained 21 exact-prompt credits and lost 13, giving net +8. Its familiar probes gained/lost 20 each, and fresh probes gained/lost 14 each. It retained all six baseline-correct control credits across three assignments sharing four control prompts. These narrow forced-choice observations do not establish near-zero general degradation. Chance-level rule scores also limit interpreting every lost credit as forgetting a learned rule.

The owner authorizes continuing developmental work under this gains-with-managed-losses criterion. Established retention methods such as EWC remain candidate baselines for subsequent work, with explicit acquisition and retention measurements.

## Implemented foundation: persistent lineage

The owner selected the persistent lineage plus candidate acceptance/recovery loop, and its initial implementation is complete. The local `lineage` package connects recorded verified experiences, CPU training, paired capability evaluation, explicit acceptance/loss budgets and durable recovery. Each accepted descendant becomes the next parent. Use [the implementation guide](lineage-loop.md) for commands and verification. The chosen first default requires one new probe gain and zero earlier/control losses, with explicit per-cycle overrides for the owner's preferred tradeoff. Engineering smoke outcomes do not replace protected developmental studies.

EWC, DER and SI remain experimental candidates after LM-N08. Continue with ordinary native-block training as the initial lineage backend while measuring acquisition and retention. Use this foundation for the [immediate experience-feedback and longitudinal study plan](immediate-testing-goal.md). LM-N09 connected and tested the initial feedback loop; LM-N10 demonstrated bounded learning with meaningful preservation checks. The adaptive practice queue and gallery subsequently added persistent scheduling and interaction history. These bounded results do not establish indefinite development.

## Evaluator validity after owner correction

The owner identified that known scoring gaps can misattribute evaluator failures to organism performance and cause avoidable candidate rejection. Address known correct paraphrases and relevant elaboration before interpreting acceptance outcomes. The persistent loop now supports factual relation scoring and recorded review of unresolved meanings. An unresolved score must remain distinct from an incorrect answer. Validate both equivalent correct answers and misleading/contradictory replies in scorer regressions. Preserve earlier raw evidence and record corrections without replacing archived experimental outcomes. The saved lineage smoke control answer was a real exact-match false negative; its correction removes the apparent control gain while leaving the true location-loss rejection supported.

## LM-N10: natural responses and meaningful preservation

Follow the [owner correction and immediate plan](immediate-testing-goal.md). No one-word restrictions in factual training or evaluation. Preserve LM-N09 unchanged; its strict control floor missed semantic damage. Establish meaningful baseline control competence, validate paraphrase/contradiction scoring, and check multiple development wordings before promotion. Unresolved meanings require recorded review. Compare trained and unchanged weights with identical retrieved history and unaided prompts. [LM-N10 completed](LM-N10-report.md) with three accepted lessons and no measured factual losses. Unchanged weights with notes matched all six final city answers. Broader preservation and specificity on unfamiliar inputs remain open.

## Owner decision: rehearsal is part of learning

The owner considers rehearsal a critical part of EvoMind learning. Revisiting verified earlier experience during subsequent training is an accepted learning mechanism, not a handicap or a reason to discount progress. Learning without rehearsal is not required for a successful developmental result. Apply this decision to future protocols, acceptance criteria and summaries.

Judge progress by useful new acquisition, retained earlier abilities, unrelated behavior and acceptable resource costs at fixed neural capacity. Record rehearsal selection, frequency, exposure, compute and external storage so the method and its scaling are visible. Keep protected evaluation examples out of rehearsal. Unaided evaluation means no retrieval or teacher information during inference; it does not mean the model was trained without rehearsal.

LM-N10 is a successful bounded example: three successive lessons learned with rehearsal at fixed neural capacity, with no measured factual losses on its protected probes. Preserve its response-quality and unfamiliar-input limitations. A no-rehearsal comparison is optional when it answers a specific causal or efficiency question, not a prerequisite for progress or promotion. Do not claim rehearsal's isolated contribution without that comparison. This decision does not change archived protocols or scores.

## Current-organism presentation check: LM-N11

[LM-N11](LM-N11-report.md) tested a single formatting instruction on the unchanged final N10 descendant. All six measured retention answers stayed correct, but the instruction failed the protected presentation criterion: no numbered procedures or bullet lists and continuing explanation repetition. Isolated content/clarity benefits do not establish reliable formatting improvement. The default organism and prompting remain unchanged. Example-based style training with rehearsal is a candidate subsequent step, not an executed result.

## Structured-response training: LM-N12

[LM-N12](LM-N12-report.md) trained recoverable candidates with verified style examples and earlier-fact rehearsal. The final candidate improved three of four fresh protected formatting tasks and preserved all six measured factual answers. Both candidates nevertheless failed the prospective development gate due to an unsupported claim in a list answer. Record this as useful partial improvement without automatic promotion. The active N10 lineage remains unchanged; do not infer that a false overall prediction erases measured gains. No subsequent study has started.

## Implemented: adaptive practice and long-living organisms

The owner selected a persistent verified-experience queue, bounded adaptive practice with rehearsal, cumulative retention checks and a gallery of organisms that can be loaded for conversation or testing over years. See [implementation and usage](organism-gallery-and-practice.md). Unfinished lessons persist across sessions, but eventual learning of every concept is not assumed. Preserve useful partial gains, costs and stubborn failures. The gallery preserves identity, accepted and rejected checkpoints and interactions; rejected snapshots do not become accepted by being exhibited. No additional research study is automatically launched.

## Owner decision: species and individual identity

Evo-001 designates the species; Calendar Learner is the founding individual. Starting an individual from a species release must create fresh individual and lineage identities while recording inherited weights/configuration. Restoring a backup preserves the existing individual and its history. The current backup is the founding source, but still contains individual history; the separate v1 species package and creation workflow now use its pinned founding weights. See [definitions, pinned founding source and acceptance requirements](species-and-individuals.md). Do not rename existing UUIDs, rewrite old archives or credit inherited capabilities as new learning.


## Interface design principle

Delegate deterministic responsibilities such as serialization, type checking, permission enforcement and arithmetic to software. Reserve neural decisions for choosing resources, supplying arguments, asking meaningful questions, interpreting evidence and communicating. Attribute any syntax guaranteed by a grammar to that grammar. Compare the same weights with and without assistance, count inference cost and test practical completion independently of protocol compliance. Never infer that a structurally valid call expresses a correct plan.

## Direction for GENESIS-11

The owner prioritizes sustained useful learning within finite capacity and the ability to adapt beyond the developer's simulated world. Selective loss of old information and behavior is acceptable. Start with multi-layer LoRA and add the LLM-JEPA training objective to one matched arm. Use the same continuing adapter over successive cycles. Direct full fine-tuning is outside the available development resources. See the [proposed GENESIS-11 plan](GENESIS-11-plan.md) for the comparison, experience pairing, costs and stopping rules. No GENESIS-11 training has started. Keep historical results and GENESIS-10 work intact.

The immediate evidence sought is whether the added representation objective improves later acquisition or transfer at acceptable cost. The harness can supply observations, feedback and selective rehearsal. Distinguish supplied information from independent decisions and report meaningful losses alongside gains. Broader world adaptation remains an open question.
