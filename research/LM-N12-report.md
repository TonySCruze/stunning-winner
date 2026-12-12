# LM-N12 | Structured-answer training with earlier-lesson rehearsal

**Useful formatting gains, with one known development failure.** The final diagnostic candidate improved three of four fresh protected formatting tasks while keeping all six measured factual answers correct. It produced correct numbered steps, separate-item bullets and a concise source-bound explanation. However, neither candidate passed the prospective development gate: both added an unsupported collage claim in a development list answer. The overall registered prediction is therefore false. Preserve the positive gains separately from acceptance status.

## What improved

Both arms used the same N11 response guidance and no retrieval. Training, rather than an extra prompt advantage, distinguishes them. Parent and candidate shared the pinned SmolLM2 architecture: 134,515,008 total parameters, 3,540,096 eligible final-block parameters. No LoRA or extra neural parameters.

On the protected parcel procedure, the parent gave a single sentence. The candidate answered:

> 1. Put the item in the box.
> 2. Close the box.
> 3. Attach the address label.

On the protected hiking checklist, the parent gave a single sentence. The candidate answered:

> - Hiker needs a hat.
> - Hiker needs a map.
> - Hiker needs a bottle.

For reusable versus single-use passes, the parent produced a long explanation with unsupported rental/hotel examples and confusing trip restrictions. The candidate accurately stated the supplied contrast in two short sentences. The simple timetable answer remained correct and clear. Presentation improved with correct content on 3/4 protected formatting tasks; none regressed. Source-bound content scores were 3/4 for the parent and 4/4 for the candidate.

The three learned festival facts remained Lisbon, Dublin and Vienna. Berlin, Shakespeare and Au were also correct in both protected arms. Thus 6/6 protected factual checks stayed correct with no measured losses. This is one wording per capability and one small trajectory, not broad preservation.

## Why the candidate was not accepted

Development came first and determined acceptance. The 48-update candidate improved the numbered procedure but its list grouped items in one bullet and added a claim that the supplies were needed for a collage. The original source supplied no such purpose. The 80-update retry started from the original N10 parent and improved the concise explanation as well, but retained the same unsupported list claim. Both failed the zero-content-loss development gate on D1.

The final failed candidate was locked for the protected diagnostic comparison before protected outputs were opened, as prospectively specified. The later successful protected list answer does not remove the saved development counterexample. Neither checkpoint was promoted and the existing N10 lineage was not modified. The retained final candidate is 5e831ff59eca178d83d0d2d12653dc2839b4342cc59ff85f67b1317b5eb6502c; the earlier rejected candidate is 9d13054ed40e6c38373172bc673c4a478e17706c97fb14f5b187c88aa2c7ed76.

All three taught facts and two initially correct unrelated development answers survived both candidates. The development gold-symbol wording was already wrong in the parent (gold rather than Au) and stayed wrong; it is a baseline floor, not a new loss. A different fresh protected wording elicited Au correctly from both. Preserve this wording sensitivity rather than reporting universal gold-symbol competence.

## Method and limits

Ten verified style examples and six accepted earlier teaching examples were interleaved. First fit: 48 updates at .00012; retry: 80 updates at .00012 from the same original parent, with fresh AdamW. The 16-example roster gave 30 style and 18 rehearsal updates in the first fit, 50 style and 30 rehearsal updates in the second. Rehearsal is an accepted part of EvoMind learning. This study does not isolate its contribution or compare against equal-dose ordinary continued training. Improvements support this combined training recipe on these tasks; no claim about style examples alone follows.

Seed 12, two CPU threads, deterministic greedy evaluation capped at 160 new tokens and 512 input tokens. Neither model saw protected questions during teaching, replay, retry selection or development. There was no prompt sweep and no additional fitting after choices. Both arms received identical guidance; performance without that guidance was not tested here. No external inference/teacher API. Operator curation and target-visible Codex review are external contributions; no blinded or independent second rater. Content and presentation labels, reasons and raw prompts/answers are archived. Out-of-run operator costs were not metered.

The 105-test suite passed. Protocol/code committed before development (e251ebb), development review and choices committed before protected evaluation (b365897). AutoResearch re-derived the choice and audited parent/candidate hashes, frozen model checks, training roster, held-out prompts, local evidence and recorded decisions. The original N10 source checkpoint hash stayed unchanged. Audit success is separate from the false scientific pass flag.

## Decision

This provides evidence that example training can improve presentation beyond the fixed prompt while retaining measured earlier facts. It is a useful partial gain, not a demonstrated universally reliable response style. Keep the known development failure and both recoverable candidates. Leave the current N10 organism active. Future work can target grounded separate-item lists and test broader wording coverage; no additional study is started here.

[Protocol](LM-N12-protocol.md), [development review](LM-N12-development-review.md), [full evidence](LM-N12.json), [locked choices](LM-N12-choices.json).

Measured costs: 128 total training updates across two fits, 15,800 training tokens and 116.76 seconds including candidate save. Of those updates, 48 revisited earlier lessons. 50 generated responses used 5,374 input tokens and 870 output tokens in 186.45 generation seconds. No cap hits. Peak recorded development process working set was 1,473,593,344 bytes; the protected phase did not separately record peak process memory. Generation times exclude startup, checkpoint validation and review waits.
