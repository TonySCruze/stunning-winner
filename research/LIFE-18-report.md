# LIFE-18 | More time to recover

The preregistered prediction failed. Willow and Alder each completed five of eight waking jobs during March 6–9, 2031. All ten completions occurred before any scored mistake. Six jobs exhausted ten calls. No waking recovery occurred with or without assistance. The [journal](LIFE-18-journal.md) lists every waking and practice call. [Choices](LIFE-18-choices.json) records exact parent and endpoint hashes.

Willow set all four lights correctly on her first action without checking the plant or lighting record. She completed one delivery. Alder completed three plant and two depot jobs. His blue team lookup and delivery on day 66 was the only clean waking completion with the required records across both individuals. This lowered depot assistance from explicit comparisons to reminders. A failed stamp job returned it to full. Neither reached unaided waking work. Track individual skills separately next time. The evidence requirement cannot distinguish memorized solutions from guesses. First means completed with no negatively scored action. Clean also requires the relevant records. Recovery measures physical completion after an error within one job, independent of the evidence measure.

Willow repeated the wrong shipment ten times each on days 67 and 68. Alder set low ten times on day 65 despite unsuitable readings. Repetition consumed real simulated stock. Willow ended with 19 paper and 15 ink, Alder with 12 paper and 27 ink. Each completed three of eight separate simulated trials including two within-trial physical recoveries each. None of those six successes had the required relevant evidence. Practice state and prior simulation tag observations never entered waking memory.

## Unaided comparison

Eight fixed jobs each on campus 2477, day 101. Willow completed 3 then 5, with one evidenced completion each. Alder completed 4 then 5, with one then two evidenced. Both endpoints completed two plants without the full record sequence. Neither recovered after a mistake in the final probes. Alder's parent recovered once by delivering after two unsuccessful questions. On green stamp the parent searched for a team and repeatedly tried west. The endpoint retrieved the stamp example and delivered east. All other evidenced completions were direct requests. No guidance or learning during probes. Both parent and endpoint used revised prompts. The design cannot isolate prompt effects or attribute gains to a single training change.

## Interpretation and continuity

The training algorithm gives positive tool credit for setting a light on a plant or delivering a parcel for a depot job even when the value is wrong or evidence is missing. A repeated failed shipment can reinforce the tool and item on every attempt. This is a plausible contributor to repetition. It remains untested. Separate execution from progress and teach corrective sequences before expecting reliable recovery. No changes to archived signals. Continue day 69 from runs/LIFE-18 per-individual active.json including location levels, stock, lights and fading memories. Preserve original day 64 references.

## Costs and audit

CPU SmolLM2-135M-Instruct 134,515,008 parameters, 3,540,096 trainable. Seeds 2111 Willow and 2131 Alder plus day for sampling and shuffle, plus 100 times day for trial two. Developer examples use campuses 2511–2513. Each night includes four earlier calls and eight examples. Willow trained on 35 waking and 55 simulated calls plus 48 replay/example rows, Alder 36 and 55 plus 48. Three passes, simulation coefficient 0.25. Training tokens 203,163 and 203,112. Feature and fit seconds respectively 155.12 and 63.31 for Willow, 216.27 and 75.79 for Alder. Protected processed tokens parent then final 25,088 and 16,666 for Willow, 22,169 and 17,165 for Alder. Local run files total 143,560,127 bytes excluding archives and runner logs.

184 tests passed. AutoResearch development 20261212-234151-660470, evaluation 20261212-235716-548656 and verification 20261213-000317-943459. Logged environmental replay, training receipt checks and archive equality passed.
