# GENESIS-19R1 | Loading stopped at memory guard

The CPU-efficient revision loaded and packed Qwen3.5-2B but recorded a peak working set of 9,433,772,032 bytes, about 8.79 GiB. This exceeded the study's 8 GiB guard. The 264-test suite passed. No training update, checkpoint or protected evaluation completed.

The cumulative ledger records 960 seconds for the original attempt and this loading attempt, including recovery allowances. GENESIS-19R2 carries the cost forward and uses a 9.5 GiB guard based on the measured peak and available system memory. Preserve both attempts and the pinned model.

[Protocol](GENESIS-19R1-protocol.md) · [Revised protocol](GENESIS-19R2-protocol.md)
