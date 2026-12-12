# Species, individual organisms and lineages

Owner decision: use **Evo-001** as the species designation. A person can start an individual of that species from its founding release, then let that individual accumulate its own experiences and evolve independently. This is EvoMind's software classification.

[Evo-002](Evo-002.md) labels the current developmental milestone shared by Willow and Alder. The founding release remains Evo-001 v1.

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

The existing archive also contains the first individual's memories, interactions, practice state and historical snapshots, including rejected style candidates. It remains an intact individual preservation archive and the source for the founding species release. Keep it separate from the species-only distribution. When creating an individual, select the founding checkpoint explicitly; never select a rejected candidate merely because it is included in the archive. Preserve [the original archive receipt](organism-preservation.json) and all earlier research findings.

## Two distinct operations

**Restore an individual** recovers that same individual's identity, lineage, experiences, conversations, queue and checkpoint state. Changing a storage folder or gallery key does not create a new individual. The current `organism_gallery restore` command implements restoration and preserves the identity.

**Create an individual from a species** must assign a fresh individual identity and lineage identity, record the species ID, release, founding checkpoint and birth time, and begin a separate development history. It inherits the designated weights and learning configuration. Personal conversation logs, retry records and private episodic memory from the founder must not silently become the newborn's own experiences. Any deliberately shared public curriculum must be identified separately. Inherited capabilities count as the new individual's baseline, not new learning achievements.

An explicit fork of an existing individual would also need fresh identities and a recorded parent identity/checkpoint. It must state which memories were intentionally inherited. It is distinct from restoring that individual.

## Using Evo-001 v1

Run from the EvoMind root with the pinned runtime installed. The local package is already built. To rebuild in a fresh checkout with the original preservation archive, use the export command once. Existing files are refused.

```powershell
python -m organism_gallery releases
python -m organism_gallery export-species evo-001-v1 organisms/releases/evo-001-v1.zip
python -m organism_gallery verify-species organisms/releases/evo-001-v1.zip
```

Start an individual in an unused folder. Creation checks the package and model, copies the founding block, evaluates the inherited baseline on CPU and registers the individual after success.

```powershell
python -m organism_gallery create organisms/releases/evo-001-v1.zip willow "Willow"
python -m organism_gallery wake willow
python -m organism_gallery chat willow "Which city hosts the Orchid festival?"
python -m organism_gallery test willow
python -m organism_gallery history willow
python -m lineage.practice_cli organisms/willow status
python -m organism_gallery serve --port 8765
```

The local gallery offers releases present at `organisms/releases/<release>.zip`. Choose a release, enter an unused lowercase key and a display name, then select Create individual. Power up, chat, inspect history or check capabilities. History includes private transcripts. Keep personal gallery files out of public commits.

To recover an individual, use an individual backup. The optional display name and new key leave identity, birth time and lineage intact.

```powershell
python -m organism_gallery export willow organisms/backups/willow.zip
python -m organism_gallery --root recovered restore organisms/backups/willow.zip willow-copy --name "Willow"
python -m organism_gallery --root recovered show willow-copy
```

## Release contract

The trusted [registry](../organism_gallery/releases.json) binds the release ID to the SHA-256 of the exact species.json bytes. This manifest inventories every other ZIP member by SHA-256. ZIP timestamps and compression can differ between exports. Reject duplicate registry keys, extra files, unsafe paths and changed payloads. Publish changes under a new ID after reviewing the contents and recording a new manifest digest. Keep the registry in a trusted checkout. Individual backups carry integrity checks but do not authenticate their origin.

The builder reads only the pinned archive. It packages the original model and tokenizer, reference reconstruction files, vendored dependencies, native lineage code, minimal model and tensor hash helpers, and one accepted final block. The public development material comprises the six general controls and two probes per N10 festival. No teaching rows are distributed. These questions become retention controls. Correct inherited answers seed cumulative references, unresolved answers remain unresolved and the existing candidate review gates apply. The new queue is empty. Rehearsal uses the individual's own verified accepted experience. Learning advances its lineage while keeping its species attribution.

For another compatible Windows machine, retain this gallery checkout, Python 3.13.2 and compatible PyTorch (tested with 2.10.0+cu126 on CPU). Verify the ZIP first. In a fresh directory extract the runtime folder, copy the checkout's organism_gallery folder beside lineage inside runtime, and run creation there with the absolute ZIP path. The reduced runtime supports the model and practice without research study modules. Use a full Git checkout for individual export, which archives Git source. The archive is neither a Python installation nor an off-machine backup.

## Engineering evidence

[Smoke receipt](species-smoke.json) records the local ZIP hash, size, 3,841 members including the manifest, and both births. The packaged runtime loaded Fern and Ash in runs/species-smoke/gallery with separate checkpoint files and fresh sessions. Both answered the Orchid question with Lisbon and established 12 correct development references. These are inherited observations. No neural updates or protected evaluations ran in this smoke. The checkout also powered up Ash. The original archive restored to runs/species-smoke/restored/calendar-copy with unchanged UUIDs and all 12 non-metadata organism files byte-identical. Both style snapshots remained rejected.

The unfinished source-grounded list lesson stays with Calendar Learner. Any future protected learning claim requires a new prospective study.

AutoResearch passed 122 tests (runs/autoresearch/20261211-234234-644032). A deterministic fixture exercised independent candidate acceptance, queue state, conversation isolation and renamed backup recovery. The gallery script passed a Node syntax check. Browser interaction was not manually tested.
