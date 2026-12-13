# Prompt quality and live communication

## Delivery contract

New gallery conversations get the individual name and current capabilities in a system message. Existing sessions retain their history, checkpoint and original template. Independent tasks have fresh context. The user's request is its own user turn, preserved without menu entries, sample solutions or action labels. Natural replies and clarification questions have no forced first token. Provide enough room for a complete response and record truncation separately.

In natural mode an enabled calculator is available. Only a model-generated Calculator: at the start of the response initiates an expression. A statement about a tool is not a request or evidence of execution. In the separate directed exercise the operator explicitly chooses the tool. The recorded assistant prefix is supplied by the runtime. The model chooses the operator, both integers and their order. A token grammar bounds the expression, then a strict Pydantic schema validates the request and the local calculator executes at most once. No arbitrary evaluation. A tool-role message carries the result or failure. The template serializes this role as a separate ChatML turn. This does not imply native tool training. Only successful execution supplies the assistant prefix “The result is”. Judge the continuation separately. The structured observation remains visible regardless of what the model says.

The disabled mode changes the capability description and prevents execution. Gallery history keeps the checkpoint, turns, prefixes, tool observations, generation limits and per-step allowed probability mass for constrained steps. Historical A–D experiments retain their original prompts and limits for reproduction. Do not use those outputs as the default measure of native understanding.

## Preflight for new studies

Commit research/<ID>-prompts.json alongside the protocol before AutoResearch development. Use [PA-02](PA-02-prompts.json) as the example. Include only development prompts. A named reviewer and a more capable reference model must examine each prompt family. Record how responses were obtained, assistance and limitations. Reference outputs stay outside evaluated messages, labels, protected questions and learning material. The gate checks completeness and approval, embeds the committed review revision in the phase receipt and rejects changes before evaluation. It cannot judge the truth of an approval. Each adapter must bind its reviewed development strings to the actual prompt builder, as in naturalio.prepare. Nonlinguistic studies declare scope no-language-prompts with a reason. Archived verification retains the original phase contract.

Every family needs an affirmative judgment on all seven checks. Rewrite failures and review again before compute.

1. **Intent** — Is there one clear request a human can understand?
2. **Information** — Is it answerable, or is a specific omission intentional for clarification?
3. **Leakage** — Is the target withheld except in explicit copying or instruction-following controls?
4. **Consistency** — Are there conflicting or redundant directions across roles?
5. **Format** — Is each restriction necessary for the skill measured?
6. **Naturalness** — Would someone plausibly make this request in the stated setting?
7. **Scoring** — Can equivalent wording receive credit, with contradictions, ambiguity and caps retained for review?

## Measurement

Before interpreting forced decisions, inspect unrestricted text and verify the tokenizer boundary at the exact assistant position. Record pre-mask probability mass, prompt order, task termination, cost, tool provenance and any supplied prefix. Use counterbalanced orders for unavoidable menus. Separate direct knowledge, calculation, tool execution and result communication. Keep unresolved answers for recorded semantic review. Reject false tool claims even when fluent. Never silently retrain from chat, a verifier response or an unreviewed extracted label.

## Structured communication for new EvoMind work

Before introducing a task, inspect the actual model card, training examples and installed tokenizer template. Use the native chat template with an assistant generation boundary. Read the rendered transcript end to end. Do not invent unsupported roles. Keep stable behavior and terminal rules short. Use a dated section for previous experience, then a distinct current observation, then the incoming request. Within the current observation, separate any failed attempt and consequence from the active facts. Use readable entries instead of dumping Python objects. Preserve authentic mistakes and avoid invented examples that answer the order. Separate the actual requester from runtime-inserted material in logs. For dispatch the LIFE-05 sections layout keeps the incoming request intact, while brief tests grouping the context and question in one turn.

Record an exact worked development transcript and the model's unrestricted output. Change only one relevant fact and check whether the resulting action changes appropriately. Compare command validity, item choice, room choice and execution. Check contradictions, salience of stale information, spurious copying and both listing orders. Evaluate with weights held fixed before attributing failure to the learner. A structurally clear prompt can still be ineffective. Preserve historical templates for reproducibility.

Model-specific references include the [SmolLM2-135M-Instruct card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct), [Smol-SmolTalk samples](https://huggingface.co/datasets/HuggingFaceTB/smol-smoltalk) and [Transformers chat templates](https://huggingface.co/docs/transformers/en/chat_templating). [Anthropic's context guidance](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) motivates distinct sections as a general design heuristic. It provides no performance guarantee for this checkpoint.

## Campus training and evaluation after PA-03

Treat prompt quality as a condition of both training and testing. Review the exact native rendered messages for each waking, practice, retry, rehearsal, demonstration and evaluation family using development-only equivalents. Bind fixtures to actual builders. Check the shortest and longest legal histories, empty memory and recalled outcomes. Preserve the request verbatim and show each failed call and consequence once, with counts for identical repetitions. Prefer the current request last unless evidence supports a different choice. No fixed token target guarantees good behavior.

Before a live LIFE run, AutoResearch checks development families whose system text includes search_knowledge and set_light. Supply the exact task string as task, a simulation boolean and an in-grammar reference_response. The manifest needs contrast_review describing frozen development behavior when only a relevant fact changes. Document any retained structural warning under structure_rationale. Use autoresearch.campus_review.inspect_prompt on actual training and inference rows and require_ready for the strict layout. The manifest gate checks fixtures, not unseen generated states. Keep legacy controls identified and never edit archived prompts.

Compare matched original and candidate prompts with the same weights. Count useful lookups, irrelevant defaults, repeated failures, actual completion and raw allowed probability mass. A changed action alone is insufficient. Change entity, destination and current state independently to catch copying or default colors. See [PA-03](PA-03-report.md).
