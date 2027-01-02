# GENESIS-24 runtime addendum

The first T4 development attempt stopped in unit-test preflight before the
parent or development stages. Its archived test log records 310 tests with
one skip and a GENESIS-03 founder-checkout hash failure. It used 59 seconds;
no model fitting or evaluation occurred.

The next attempt passed 313 tests with two skips and verified the parents.
Development then failed during the GENESIS-14 retention diagnostic: the
GENESIS-15 text-generation helper left tokenizer tensors on CPU while the
model was on CUDA. The error occurred before the practice optimizer was
created. No trained checkpoint, training-progress file, development receipt,
candidate choice, or protected evaluation was produced. This attempt used
183.75 seconds. The traceback and complete stage logs remain in
`runs/autoresearch/20261230-211159-144160`.

The failed attempts' stale budget reservations were audited against their
manifests and process lists, then recovered with 243 seconds charged against
the 3,600-second study limit. Recovery records are stored beside each failed
run. The shared inference helper now transfers its `BatchEncoding` to the
model device. Process-group cleanup now treats an already absent group as
confirmed exit after reaping the child.

Because the runtime fixes changed committed inputs after the original
`start.json` was written, the next attempt uses the fresh directory
`runs/GENESIS-24-retry-01`; the original failed folder and all run evidence
remain unchanged. The protocol, prompt review, parent checkpoints, seeds,
controls, and evaluation gates are unchanged. No protected example was used.

## Development outcome

The fresh-folder Colab run `runs/autoresearch/20261230-212549-837884`
completed on the Tesla T4 at commit `52983e0`. Its suite passed 315 tests with two skips.
Training performed 32 updates and 63 exposures in 163 seconds. The model has
852,985,920 total parameters and 2,654,208 trainable LoRA parameters. Peak
working set was 7.21 GiB host RAM and 10.57 GiB CUDA reserved; both stayed
within the protocol limits. Cumulative GENESIS-24 budget use is 681.39 of
3,600 seconds, including the 243 seconds charged for the earlier attempts.

On the four development rooms and eight development probes, all three arms
were identical: 0/4 room completions, 96/96 invalid responses, 92 repeated
rejections, 0/4 search scans, 0/8 correct probe actions, and 0/8 correct
visibility reports. All arms retained 6/6 GENESIS-14 text probes. The
candidate checkpoint SHA-256 is
`216f57f6a39e3f3935068d568009063330d8255223e9787cf9cdabb9b2537e34`.

This is a negative development result, not the protected verdict. The
development choice record currently names `search-trained` for possible
evaluation but remains uncommitted on Colab. Per the owner's review-only
direction, no protected evaluation or baseline promotion was performed; the
checkpoint and choice record have not yet been transferred to the local
workspace.

## System-prompt mismatch fix (`retry-02`)

Post-run inspection of `genesis24/engine.py` identified an inference-time prompt
mismatch affecting all three arms in `runs/GENESIS-24-retry-01`:

- Training (`genesis22.model.loss`) used `genesis22.model.SYSTEM_PROMPT`, which
  requests the three-line `Observation:` / `Next:` / `Action:` format.
- Inference (`genesis24.engine.predict`) called `genesis21.model.predict_vision`
  without passing `system_prompt`, so it silently fell back to
  `evoroom.vision.SYSTEM_PROMPT` (`"Reply with only the action name."`).
- `genesis22.model.parse_response` then rejected every response as `"invalid"`,
  accounting for the uniform `96/96` invalid responses and `92` repeated
  rejections across all three arms (and `action: 'invalid'`,
  `reported_visibility: 'unknown'` on the search probes), even though
  `search-trained` training loss had already dropped to `0.051` after 32 updates.

Commit `ef29224` passes `genesis22.model.SYSTEM_PROMPT` in
`genesis24.engine.predict` and adds a regression test in
`tests/test_genesis24.py`. Because this changes committed evaluation code, the
next T4 development run uses the fresh folder `runs/GENESIS-24-retry-02`,
preserving `runs/GENESIS-24-retry-01` intact.
