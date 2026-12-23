# GENESIS-19R4 | Bounded native action comparison

## Rationale

GENESIS-19R3 exceeded its cumulative runtime cap before saving its full native trained-adapter evaluation. No results were recovered. Preserve that attempt. This smaller diagnostic addresses the user's native 2B comparison with eight held-out review decision states.

## Design

Apply the fixed GENESIS-19R2 2B adapter to the native BF16 backbone. Compare its next actions with the archived native stock outputs on the same eight review states. Include every review probe, in original order. No new training, checkpoint selection or prompt changes occur. The states were already evaluated and are exploratory evidence.

Predict at least five of eight correct actions and more than native stock. Record all outcomes and costs. Full-episode native trained performance remains unmeasured.

## Resources

Carry the 7,200-second GENESIS-19R3 reservation forward. Allow 900 additional seconds for this eight-probe diagnostic, for a cumulative cap of 8,100 seconds. Keep the 9.5 GiB working-set guard and 1 GB incremental storage limit. Save each probe as it completes. Release temporary sleep inhibition after archiving. Preserve all original checkpoints.
