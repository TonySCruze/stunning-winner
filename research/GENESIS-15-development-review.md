# GENESIS-15 development review

The unchanged GENESIS-14 baseline scored 10/10 goal actions and 6/6 on both retention sets. All three candidates also scored 10/10, 6/6 and 6/6, with no premature stops. All passed the continuation limits. The frozen rule selected candidate two.

All six wake jobs completed. The model made no incorrect wake decisions in these jobs. The guided examples still supplied failed-call histories and corrected actions. The development goal has a ceiling, so the protected recovery rollouts carry the main comparison.

The development-only batching check found identical responses, prompts, token counts and outcomes. Batch four took 43.90 seconds for eight probes versus 53.78 seconds at batch two. Batched rollouts took 34.32 seconds versus 39.30 seconds serially on two jobs. These are small-sample timings. The study uses batch four for both arms.

Development used 1,365.33 seconds and 97,233,656 bytes of recorded incremental storage. Peak working set was 9,777,352,704 bytes. The 240-test suite passed. The cumulative limits remain 5,400 seconds and 1 GB.

Proceed to the locked protected comparison after committing the choices. Preserve the checkpoints and species identities.
