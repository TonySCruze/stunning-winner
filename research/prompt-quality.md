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
