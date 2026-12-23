# GENESIS-19R2 | Development review

All three fixed training arms completed 21 updates and 41 exposures. The 2B arm trained 196,608 final-MLP LoRA parameters. Both 0.8B trained arms updated 110,592 parameters. The inherited 0.8B arm retained its earlier adapters frozen.

On six development first-action probes, trained 2B produced six invalid responses, often explanatory text or a repeated request. Freshly trained 0.8B produced four invalid and two wrong responses. The continued 0.8B produced three wrong, two premature and one invalid response. Training loss decreased across the sampled first and last examples, though these examples differ.

The protocol fixes the final checkpoint for each arm. No protected result was used for selection. The short-action failures are material to interpretation and will be reported with full-episode outcomes. The 265-test suite passed. Cumulative runtime to this point is about 1,190 seconds including prior attempts.

Proceed with the registered seven-arm comparison, including native BF16 2B. Preserve all checkpoints and keep the baseline unchanged.
