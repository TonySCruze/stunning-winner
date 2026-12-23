# GENESIS-13 direction

GENESIS-13 started from GENESIS-12 language-only, with JEPA shelved. The inherited model was Qwen3.5-0.8B with GENESIS-06 epoch three's final MLP and the GENESIS-12 language adapter at `runs/GENESIS-12/language-2.pt`. Its SHA-256 is `316b6cc19739edd5cd76889750ab0571d2e516b8ebc5f7879c9569c18a00627d`. The file also contains the optimizer state. GENESIS-13 candidate two became the baseline for GENESIS-14. GENESIS-14 candidate two is now the research baseline. See [the baseline record](research-baseline.json). Preserve all prior branches and checkpoints. Species releases and individual identities remain unchanged.

## Brainstorm

A promising next direction is to teach the organism to acquire a new working rule, apply it across a multi-step job, and use feedback to revise its next action. Continue the existing adapter at fixed rank and capacity. Start with the depot and library skills that GENESIS-12 acquired, including stopping after confirmation and avoiding premature stops.

Consider a receiving and dispatch environment in which a rule changes by destination or shipment type. Provide a short demonstration or a reference card when a new rule is introduced. Let the organism inspect the request, seek the rule when needed, apply it, check the actual result and retry after rejection. Include situations where the rule is already visible or was retrieved earlier. Record which information was supplied and which actions the organism selected.

Across successive cycles, introduce a related rule or a new combination of previously learned steps. Rehearse useful earlier experiences and assess fresh combinations, recovery and retention. Track help and lookup use, completed jobs, premature stops, actions per completion, exposure and compute. The aim is useful cumulative development at fixed capacity.

This is a discussion direction. A future protocol should freeze the exact experience roster, budget, comparison and acceptance limits before training. No GENESIS-13 run or promotion has started.

The direction was subsequently implemented and evaluated. See the [GENESIS-13 report](GENESIS-13-report.md) for the locked protocol, results and costs.
