# Persistent lineage implementation

The local `lineage` package records one model lineage, verified experiences, candidate training attempts, paired evaluations and durable acceptance decisions. It uses the existing pinned SmolLM2-135M-Instruct model and native final-block updates. Each accepted checkpoint becomes the parent of the next candidate. A rejected or failed attempt leaves the accepted parent active and preserves its candidate evidence.

This is an engineering component. Its synthetic demonstration and fixture tests establish execution and recovery behavior. Developmental capability continues to be measured through prospectively registered AutoResearch studies.

## Local entry points

Run from the EvoMind repository root in its existing Python environment. The example root is isolated from archived studies.

```powershell
python -m lineage runs/my-organism init --controls lineage/examples/controls.json
python -m lineage runs/my-organism remember lineage/examples/bramble.json
python -m lineage runs/my-organism cycle lesson-1 bramble-location --steps 32
python -m lineage runs/my-organism remember lineage/examples/daffodil.json
python -m lineage runs/my-organism cycle lesson-2 daffodil-location --steps 32
python -m lineage runs/my-organism status
python -m lineage runs/my-organism recover
```

`init --parent PATH` can import a local research checkpoint containing the final `layer` state. Its shapes and optional tensor hash are checked against the pinned model. Register inherited capabilities in the initial control list when starting from a learned checkpoint. All later accepted experience probes automatically become old-capability checks.

Each experience JSON requires an immutable ID, training question, training answer, source, verification flag and a probe containing distinct evaluation wording and expected complete response aliases. Verification is an operator assertion of checked provenance. The implementation validates that assertion and preserves it. Training receives the teaching fields only. Probe questions are excluded from the training backend. Original study test examples must remain protected when constructing new development datasets.

## Acceptance and history

Default policy requires at least one new false-to-true answer change, zero old true-to-false changes and zero control true-to-false changes. Set `--minimum-new-gains`, `--maximum-old-losses` and `--maximum-control-losses` explicitly for a different prospectively chosen tradeoff. These defaults are conservative implementation choices, rather than measured universal thresholds. Every decision records gained, retained and lost probe IDs and the exact policy.

The CPU adapter uses deterministic greedy decoding with a 48-token cap and full-response normalized exact matching against supplied aliases. Normalization removes punctuation and case and standardizes whitespace. Aliases must explicitly cover accepted semantic equivalents. This scorer is transparent but can reject correct paraphrases and elaboration. Empty baseline retention denominators must be reported as unestablished. Probe performance alone has limited scope.

Training defaults to 32 AdamW updates at 3e-4 on the selected new experiences. Steps are bounded to 1..256, learning rate to (0,.001], each input to 512 tokens and training to 30 minutes per candidate. A 1.5-GB disk reserve is checked during training. The optimizer starts fresh for each candidate. A failed or interrupted attempt restarts from the accepted parent under a new request ID. This first loop uses current-experience training with fixed native neural size. Replay and published protection methods remain available in their research adapters for later comparisons.

All 134,515,008 neural parameters are counted. Only the existing final block's 3,540,096 parameters are updated. Frozen parameter content hashes, model/dependency reference fingerprints and backend source fingerprints are checked. Candidate records include raw paired responses, token costs, losses, update histories and checkpoint hashes. Generation and evaluation have no retrieval or teacher calls.

`lineage.json` is the authoritative atomic state record. Its history contains experiences, candidates, event sequence, accepted generations and the active checkpoint. Checkpoints are copied to content-addressed files and retained. Writes use temporary files, file flushing, fsync and atomic replacement. A nonblocking OS writer lock prevents two processes from mutating one lineage simultaneously. Readers can inspect the last complete state during a training attempt.

The acceptance decision, active pointer and generation history are committed together. A repeated request ID with identical inputs returns its previous outcome. A changed request with the same ID is rejected. `recover` checks the accepted checkpoint and marks interrupted candidates failed. The next cycle also performs this recovery. OS locks release on process exit, while orphaned temporary/candidate artifacts remain preserved. Accepted-checkpoint corruption blocks further training so it cannot silently propagate. The implementation supports process-interruption recovery on the local filesystem. It does not promise recovery from loss of every accepted checkpoint or underlying filesystem failure.

## Verification and completion

Run `python -m autoresearch check` for the unit suite. Specific regression tests cover two accepted generations across restart, rejected candidates, training exceptions, durable idempotency, process exit during training, concurrent writer rejection, atomic-write failure, checkpoint corruption, provenance, split isolation and explicit loss budgets. These are deterministic fixture tests. The real-model smoke run separately exercises the public command line and pinned CPU backend.

The first implementation completes when these engineering checks pass, the real-model smoke outcomes are recorded and code, examples and documentation are committed. Independent learning claims remain attached to their archived study evidence. Future work can extend experience selection and capability coverage around this persistent loop.

## Recorded engineering verification

The required AutoResearch unit check passed all 88 tests, including ten new persistent-lineage regressions. Its log is runs/autoresearch/20261211-175651-604551. The full suite includes existing research checks and the new engine tests. A real CPU CLI smoke run completed under runs/lineage-implementation-smoke with two 32-update attempts, no retrieval and the default acceptance policy.

The first candidate answered the new Bramble location correctly and was accepted. The second used that accepted checkpoint as parent, learned the Daffodil location, and incorrectly changed Bramble from attic to cellar. The zero-old-loss gate rejected it. Recovery loaded the first accepted checkpoint, the active fingerprint remained equal to its stored hash, and all three initial/accepted/rejected checkpoint files verified against their content addresses. Both raw candidate evaluations and update histories remain in [the smoke record](lineage-loop-smoke.json). [The verification summary](lineage-loop-verification.json) records the run and costs.

The initial control response was semantically correct but longer than the one allowed complete-response alias. Training shortened it and earned an exact-match credit. That is a response-format effect and cannot establish new control knowledge or broad retention. First-candidate old-retention and control-retention denominators were zero. The second candidate had one credited old fact and one credited control to preserve. This demonstration establishes CLI and recovery behavior on real model checkpoints and keeps that scoring limit visible.

Implementation choices include a fresh optimizer per attempt, current-experience training, greedy decoding, full-response exact aliases, zero default loss budgets and backend/source fingerprint pinning. New code or runtime fingerprints require an explicit compatibility decision before reusing an existing lineage. The active checkpoint is locally accepted under those configured probes and budgets. Long-term capability preservation remains a research measurement.
