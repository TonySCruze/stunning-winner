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
