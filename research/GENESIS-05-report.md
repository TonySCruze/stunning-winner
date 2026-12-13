# GENESIS-05 | Completing a task versus choosing when to search

The owner lifted the training hold. The isolated Qwen descendant sorted 12/12 fresh parcels in 16 attempts. The parent sorted 9/12 in 38. No prompt demonstrations, grammar masks or persistent memories during evaluation. The [prediction](GENESIS-05-protocol.md) failed. Efficient pairs increased from zero to two of six, below four required. Preserve the branch without promoting it.

The parent looked up all twelve assignments and often described an action without executing it. The descendant executed a valid tool call every turn. It acted immediately on all four visible labels. It also placed first on every blank label, missing all four necessary lookups. It chose the first listed bin on every blank or prior rejection trial, including two where that bin had already been explicitly rejected. After four actual wrong placements it switched successfully every time. With only two bins a fixed first choice followed by switching can explain that recovery. The same wording and only two held-out parcels limit transfer claims. [Action evidence](GENESIS-05.json)

Teach the next branch to distinguish missing from available facts using balanced first decisions. Only eight of 40 targets here were lookups. Include more than two bins, variable orders and non-destructive information requests. Retain direct placement when the answer is known. Use fresh teaching and evaluation cases. No protected traces as lessons.

## Checkpoint and verification

Qwen3.5-0.8B text, 752,393,024 parameters. Load the [pinned parent](GENESIS-04-candidate.json) as in genesis05/study.py and restore only model.model.layers[-1].mlp from runs/GENESIS-05/epoch3.pt with weights_only=True after checking the [locked hashes](GENESIS-05-choices.json). Retain epochs one and two. Seed 3505, CPU float32 three threads. Trained 11,010,048 parameters over 30 updates, 1,050 supervised tokens per pass for three passes, 207.66 seconds including prefix caching. Failed actions supplied context only. No online reinforcement. Parent and trained held-out generation respectively took 266.37 and 98.25 seconds, 17,127 and 6,624 input tokens and 949 and 421 output tokens. Local run 132,514,510 bytes excluding shared weights and runner logs.

210 tests passed. AutoResearch development 20261213-125326-630774, evaluation 20261213-130053-200388 and logged verification 20261213-130747-220181. Replay rescores saved actions and checks environment outcomes and hashes without refitting or regenerating.
