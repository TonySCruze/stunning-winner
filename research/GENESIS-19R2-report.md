# GENESIS-19R2 | The action interface limited the comparison

The registered prediction failed. Quantized 2B completed 0/4 held-out review jobs before and after training. Every quantized 0.8B arm also completed 0/4. The native BF16 2B reference completed 0/4 review jobs and one of three practice jobs.

| Arm | Review | Practice | Probes |
|---|---:|---:|---:|
| 2B stock, quantized | 0/4 | 0/3 | 0/13 |
| 2B trained, quantized | 0/4 | 0/3 | 0/13 |
| 0.8B stock | 0/4 | 0/3 | 0/13 |
| 0.8B freshly trained | 0/4 | 0/3 | 0/13 |
| 0.8B GENESIS-15 | 0/4 | 0/3 | 0/13 |
| 0.8B continued | 0/4 | 0/3 | 0/13 |
| 2B native BF16 | 0/4 | 1/3 | 6/13 |

Legend: Review counts four held-out jobs. Practice counts one job per practice world. Probes count correct next actions on 13 supplied states. All arms used the same locked jobs and probes. All rows except native 2B used dynamic int8 frozen linears with float32 final MLP and adapters.

## Interpretation

Most outputs were invalid under the short action interface. They included explanations, repeated requests and incomplete responses at the 16-token limit. The native 2B model produced six correct probe actions, while its quantized version produced none. Precision and execution changed together, so the difference cannot be attributed to quantization alone.

The 0.8B fresh and continued arms both reached the score floor. This experiment cannot establish whether prior training interfered with learning. The training loss fell, but the evaluated behavior did not improve under this scoring contract.

The 2B trained adapter was fitted on a quantized backbone. A separate fixed-checkpoint native inference comparison is registered in GENESIS-19R3. It uses the same evaluation jobs and is exploratory.

## Resources and decision

The cumulative ledger recorded 4,411.63 seconds, about 73.5 minutes, including the earlier stopped attempts. The 2B fit and development checks took 129.9 seconds. The native 2B evaluation took 1,635 seconds. Peak recorded working set was 8.82 GiB. All 265 tests passed. The official 2B download was 4.57 GB, separate from incremental study storage.

Keep GENESIS-15 as the research baseline. Preserve all trained checkpoints and protected traces. Species and identities remain unchanged.

[Protocol](GENESIS-19R2-protocol.md) · [Development review](GENESIS-19R2-development-review.md) · [Scores](GENESIS-19R2.json) · [Training evidence](GENESIS-19R2-training-evidence.json) · [Protected traces](GENESIS-19R2-protected-traces.json) · [Resources](GENESIS-19R2-resources.json)
