# GENESIS-19 | Full-layer attempt stopped

The official Qwen3.5-2B checkpoint was downloaded and verified against its pinned revision and weight hash. GENESIS-19 started with BF16 frozen backbones and rank-eight LoRA across all text MLPs. The first 2B update had not finished after more than 13 minutes on the workstation's CPU fallback. The identified training child was stopped to avoid exceeding the two-hour budget. No training checkpoint or protected evaluation was produced. The 263-test suite passed.

The AutoResearch ledger includes 878 seconds for the attempt and a conservative recovery allowance. Preserve the run logs. A separately registered [GENESIS-19R1](GENESIS-19R1-protocol.md) uses a smaller trainable scope and CPU quantization. The original prediction remains untested.

[Model manifest](GENESIS-19-model.json) · [Original protocol](GENESIS-19-protocol.md)
