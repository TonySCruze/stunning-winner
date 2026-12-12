# Persistent practice and the living organism gallery

This records the completed engineering implementation of persistent practice and the gallery, not a new learning experiment or a claim of eventual mastery. Rehearsal is part of learning. A bounded session can end with a lesson still queued. Long-living is a curator designation and an intention to preserve the identity, not evidence that the organism has already lived for years.

## Living archive

Run from the EvoMind repository root:

```powershell
python -m organism_gallery seed
python -m organism_gallery list
python -m organism_gallery serve --port 8765
```

Open http://127.0.0.1:8765 for the gallery. Choose an organism and version, power it up, chat, or run a development capability check. Power-up loads the pinned native model; it does not train. The first load takes longer than subsequent messages. The server retains one model instance and serializes checkpoint access. It binds to localhost. Stop with Ctrl+C.

The first curated entry, historically named Evo-001 / Calendar Learner, is the founding Calendar Learner individual of the Evo-001 species, copied from the accepted N10 lineage. The existing `evo-001` key is a legacy individual storage path; it is not a shared identity for every member of the species. See [species definitions and the current implementation handoff](species-and-individuals.md). It includes all N10 accepted generations and the two N12 rejected style candidates as historical specimens. The original study folders are unchanged.

The gallery preserves stable organism and lineage identities, descriptions, provenance, accepted generations, rejected/reference snapshots, conversation transcripts and capability checks. A conversation remains pinned to its starting checkpoint even if the organism subsequently learns. Starting a new conversation visits the selected current or historical version. Chat is external experience history; it is not automatically verified teaching data.

```powershell
python -m organism_gallery chat evo-001 --interactive
python -m organism_gallery chat evo-001 "Where is the Orchid festival held?"
python -m organism_gallery test evo-001
python -m organism_gallery chat evo-001 "Explain this process" --snapshot style-80
```

A rejected snapshot is a historical specimen, not an accepted active organism. Saved capability checks use development probes and preserve unresolved semantic judgments; they are not protected research results. The active native evaluator permits natural sentences and uses a 128-token cap. It is still a bounded grammar with explicit review, not a general semantic oracle. Conversation responses have a 128-token cap (maximum 256 through the backend) and 2048-token input limit; cap hits are recorded. No hidden one-word instruction is added.

## Verified experience and adaptive practice

```powershell
python -m lineage organisms/evo-001 remember my-verified-experience.json
python -m lineage.practice_cli organisms/evo-001 plan
python -m lineage.practice_cli organisms/evo-001 run session-001 --steps 16
python -m lineage.practice_cli organisms/evo-001 status
```

Use the existing experience schema: immutable ID, verified source, teaching question/answer and distinct development probe. Marked protected data is rejected. Never feed protected study feedback into this queue. Verified new or weak lessons receive priority; accepted lessons are rehearsed alongside them. Default replay includes at most six accepted lessons, bounded by the step count. Repeated successful checks extend the rehearsal interval to 2, 4, 8 then 16 logical session ticks; they do not establish permanent mastery. `tick` advances the logical session clock when nothing is due. This is session-based scheduling, not a calendar daemon.

Each `run` performs one bounded candidate cycle, at most 128 updates. No endless background training is started. Reusing its session ID resumes/reconciles without training twice. At most one pending scheduler session per organism; unresolved scoring keeps the parent active until the existing recorded-review flow resolves it. Re-run the same scheduler command to reconcile after review. Interrupted model fits use existing recovery, and a crash after candidate commit does not cause another fit.

On a retention failure the next attempt lowers the learning rate; on acquisition failure it increases exposure within the cap. After three failed attempts a lesson is deferred until an explicit revised-approach note resets its attempts. Successes and failures remain recorded. `observe LESSON false "verified feedback"` prioritizes a known weakness; `unknown` holds it for review. `revise LESSON "what changed"` resumes a deferred lesson. `cancel SESSION "reason"` clears a stale or unstarted reservation, but cannot cancel an active or already accepted candidate. Recover/reconcile those first.

Unfinished lessons carry across sessions. Accepted lessons may receive refresh training with a zero-new-gain requirement, while new lessons require a new gain. Refresh still must pass retention gates; it is not automatically a new capability. Every selected training exposure and cost is preserved in the candidate history.

## Cumulative retention

The loop keeps each capability's first demonstrated correct development answer and source checkpoint as a reference. Candidates are checked against both the immediate parent and all those references. The loss budget therefore applies to cumulative losses as well as the current step; a succession of small allowed losses cannot grow unnoticed. For older imported lineages these references begin when the new evaluator first observes a correct answer, not from an invented retrospective baseline. Existing research decisions remain unchanged. Broader capability coverage still requires additional probes and suitable meaning review.

## Preservation beyond this machine

Metadata is versioned under organisms. Runtime checkpoints, conversation/test records and backup bundles live there but are excluded from Git; a source-code commit alone does not preserve their bytes. Export includes them:

```powershell
python -m organism_gallery export evo-001 organisms/backups/evo-001-first.zip
python -m organism_gallery verify-bundle organisms/backups/evo-001-first.zip
python -m organism_gallery --root restored-organisms restore organisms/backups/evo-001-first.zip evo-001-copy
```

This export is an individual backup. Restore preserves that individual identity; an alternate destination key such as `evo-001-copy` is a restored copy, not a newborn individual. Species-only distribution and fresh individual creation are separate planned operations.

The default bundle includes the organism, all locally preserved checkpoint files, conversations and checks, pinned baseline model/tokenizer files, reference verification artifacts, vendored local dependencies, Python/package version information, exact Git source archive and checksums. `--lean` omits baseline/runtime artifacts and requires those to be retained separately. Restore refuses overwrites and verifies the member roster and all hashes before extracting the organism. The source/runtime files remain in the portable bundle: on another machine restore the archived source and runtime paths into a compatible workspace before loading the organism. Python and compatible dependencies are still required; this is not a full operating-system image. Copy a verified bundle to independent storage for protection from loss of this machine. No remote backup is claimed.

Run `python -m lineage ROOT upgrade-evaluator` or `python -m organism_gallery upgrade ID` explicitly when adopting this compatible backend update. It verifies model identity and accepted checkpoints and preserves the old fingerprint event. Historical research folders are not silently migrated.

## Completion and verification

Completion requires queue persistence, bounded retries/rehearsal, recovery/idempotency, cumulative loss protection, gallery chat/checkpoint integrity, portable archive verification/restore and tests. A real-model smoke verifies loading, a short refresh and recorded interaction without claiming a new scientific learning result. The original study lineage/checkpoints remain untouched; the gallery works on a copied lineage. See the recorded implementation verification for actual outcomes.

## Recorded implementation verification

The full AutoResearch check passed 117 tests (runs/autoresearch/20261211-225945-414919). Twelve focused queue/gallery regressions passed again after adding two recognized inherited paraphrases and live generation listings. JavaScript syntax and HTTP gallery/chat routes passed. The fixture archive roundtrip retained identity, checkpoints and hash validation, rejected unsafe members and refused overwrites.

Evo-001 was registered from the N10 lineage. A real-model three-update refresh rehearsed Copper, CopperB and Falcon, then exercised the review path on two previously unrecognized correct answers: a Shakespeare byline and an annotated oxygen symbol. Recorded source review resolved these without retraining; the scheduler reconciled the accepted refresh and saved twelve cumulative capability references. The source N10 study manifest remained unchanged. The actual conversation answered Orchid with Lisbon, and its transcript is pinned to the N10-grown snapshot. This verifies operation, not a new scientific learning gain. [Raw verification and review evidence](organism-loop-verification.json).

A verified correction for the unfinished source-grounded list behavior from LM-N12 development D1 is queued as grounded-art-list, with earlier lessons available for rehearsal. It has not been trained by this implementation. Its natural-response rubric permits equivalent wording and separately requires source-grounded bullet structure; unfamiliar outputs remain available for recorded review. No protected study examples were added.

If a new lesson was already correctly answered by the accepted parent, record existing competence rather than failed acquisition. Keep the rejected candidate rejected, preserve the parent and source evidence, and add that known capability to future rehearsal/retention coverage without claiming a neural learning gain. Harmful refresh attempts on previously known lessons still count toward the three-attempt limit.

Final integration check: 119 unit tests passed after the pre-existing-competence handling and harmful-refresh retry regression were added (runs/autoresearch/20261211-231016-166900). No further neural fits were run.

A full portable archive was created and verified at organisms/backups/evo-001-preserved.zip, including the vendored runtime dependencies needed by the model fingerprint. [Preservation receipt](organism-preservation.json) records its hash, source commit, member count and environment. It is a local backup; no independent/off-machine copy is claimed.

The persistent gallery process started and reported its localhost URL. A separate sandbox-shell connection timed out, although the in-process HTTP route tests passed. Start the documented serve command from your normal terminal for interactive use; no browser-visible deployment is claimed by this verification. The temporary verification server was stopped.
