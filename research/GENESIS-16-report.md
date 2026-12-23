# GENESIS-16 | Development assessment retired

The frozen baseline was assessed on development examples only. No protected evaluation ran. All 244 unit tests passed, but development revealed that the simulator rejected equivalent slot spellings such as “Monday Morning” and “monday-morning”. This materially affected the interpretation of scheduling behavior.

Preserve the original [choices](GENESIS-16-choices.json), [development evidence](GENESIS-16-development-evidence.json), and [resource ledger](GENESIS-16-development-resources.json). The initial assessment used 422.89 seconds. The original implementation is in commit fcd25db.

The corrected study is [GENESIS-16R1](GENESIS-16R1-protocol.md). It accepts equivalent slot separators and carries the initial runtime into the cumulative budget. The baseline remains GENESIS-15.
