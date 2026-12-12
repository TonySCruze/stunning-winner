# Species, individual organisms and lineages

Owner decision: use **Evo-001** as the species designation. A person can start an individual of that species from its founding release, then let that individual accumulate its own experiences and evolve independently. This is EvoMind's software classification.

## Identity and inheritance

- **Species:** the shared inherited architecture, founding weights and learning configuration, identified by a species ID and an immutable release version.
- **Individual organism:** a separately identified instance born from a species release. It has its own experiences, memories, practice queue, interactions and development history.
- **Lineage:** the accepted checkpoints tracing one individual's development. Rejected candidates remain research history and do not silently become accepted descendants.

Individuals of Evo-001 may diverge through learning while retaining their founding species attribution. A weight update alone does not automatically declare a new species. Record intentional species/release decisions and ancestry explicitly.

## Evo-001 founding source

The first species is Evo-001. The existing Calendar Learner is its founding individual, not the species itself. The legacy gallery key and folder `organisms/evo-001` currently refer to that individual; they are compatibility paths, not a rule that species and individuals share an identity. Preserve its existing UUIDs and history when the interface gains separate species fields.

Founding source archive: `organisms/backups/evo-001-preserved.zip`.

- Archive SHA-256: `2d0e4b96a1639baef719600fbdbc613c34cfa3c962259b3d4db36cc866cb5090`.
- Selected founding checkpoint: `5d0c7d5a4da02f3fdc6e97f0fd362a39e1c8c11c62f611b293ce2f963c9931ca`.
- Founding individual identity: `ec9e57eb7b9f428fbb67448744e0179f`.
- Founding lineage identity: `791eee3ae1224650af4e88e995d4d90f`.
- Architecture: pinned native SmolLM2-135M-Instruct, 134,515,008 total parameters, with 3,540,096 existing final-block parameters eligible for training.
- Learning configuration: verified experience, bounded native-block updates, rehearsal, capability checks, candidate acceptance/recovery and a persistent practice queue. Record exact defaults and code/runtime fingerprints per release.

The existing archive also contains the first individual's memories, interactions, practice state and historical snapshots, including rejected style candidates. It remains an intact individual preservation archive and the source for the founding species release. It is not yet a dedicated species-only distribution. When creating an individual, select the founding checkpoint explicitly; never select a rejected candidate merely because it is included in the archive. Preserve [the original archive receipt](organism-preservation.json) and all earlier research findings.

## Two distinct operations

**Restore an individual** recovers that same individual's identity, lineage, experiences, conversations, queue and checkpoint state. Changing a storage folder or gallery key does not create a new individual. The current `organism_gallery restore` command implements restoration and preserves the identity.

**Create an individual from a species** must assign a fresh individual identity and lineage identity, record the species ID, release, founding checkpoint and birth time, and begin a separate development history. It inherits the designated weights and learning configuration. Personal conversation logs, retry records and private episodic memory from the founder must not silently become the newborn's own experiences. Any deliberately shared public curriculum must be identified separately. Inherited capabilities count as the new individual's baseline, not new learning achievements.

An explicit fork of an existing individual would also need fresh identities and a recorded parent identity/checkpoint. It must state which memories were intentionally inherited. It is distinct from restoring that individual.

## Immediate development handoff

The persistent practice queue and gallery are implemented. The next implementation target is the species release and individual creation workflow:

1. Add explicit species/release metadata to the gallery while preserving current individual IDs and compatibility paths.
2. Produce a versioned, verified species package from the pinned founding checkpoint, model files, configuration and code/runtime reference. Keep individual backups as a separate artifact type.
3. Add a separate creation command that assigns fresh individual and lineage identities. Do not repurpose the existing restore command.
4. Verify two individuals can start with identical inherited weights while their experiences, queues, conversations and later descendants remain independent. Check restoration still preserves identity and rejected snapshots remain rejected.
5. Resume bounded adaptive practice on the unfinished source-grounded list lesson, retaining rehearsal and cumulative preservation checks. Register a new prospective study before making new protected learning claims.

These are implementation requirements, not claims that species export or individual creation already exist. This documentation update changes no weights, runtime identities, source archives or frozen research decisions, and starts no training. Keep the current parameter count and final-block training scope.
