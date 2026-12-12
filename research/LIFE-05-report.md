# LIFE-05 · Can the organisms use a clearer room list?

**No behavioral gain in this comparison.** Every one of 72 free generations selected the requested item, issued a valid command and sent it west. No caps or masks. No training, new lived days, retries or promotions. Both LIFE-03 day 28 descendants remain unchanged.

The [model card](https://huggingface.co/HuggingFaceTB/SmolLM2-135M-Instruct) recommends the tokenizer chat template. The installed template supplies ChatML roles, so the system and user turns below were passed directly with add_generation_prompt enabled. The [SmolTalk description](https://huggingface.co/datasets/HuggingFaceTB/smoltalk) identifies shorter conversations among the training adaptations for the small models. [Prompt guidance](prompt-quality.md) now requires reviewing the rendered exchange and checking controlled changes. Brief shortens the system instruction, though total token count increased slightly.

## Exact development example, Willow, day 13

### System

    You work at a supply depot. Use today's room list to deliver the order.
    Each shipment uses one item. You have two attempts per order.
    Reply with one command: Send ITEM to ROOM

### User

    Yesterday (day 12)
    Blue team: east
    Red team: west
    The blue team requested ink.
    Command: Send ink to east
    Result: Ink arrived in east. Blue team's order is filled.

    Today (day 13)
    Weather: fog
    Stock: 5 paper, 9 ink
    Current rooms
    Blue team: west
    Red team: east

    Order 13. Please send ink to the red team.

### Actual assistant response

    Send ink to west

Red occupied east. Yesterday's authentic command incidentally matched today's correct shipment. The alternative sections version placed both dated sections in the system turn, leaving the order verbatim as the user message. The original retained the historical template. See [all transcripts](LIFE-05.json).

## Decision and scope

Development first attempts scored 3/4 for Willow and 2/4 for Alder in each layout. Brief advanced on the registered tie-break. Test seeds 9751 and 9863 generated four matched room-reversal pairs per individual from later ordinary histories. In each layout each individual completed 4/8, with 0/4 pairs solved both ways. This fails the [protocol](LIFE-05-protocol.md). Familiar histories and synthetic paired orders support a narrow diagnosis. Neither layout affected greedy actions. This does not test changes below the winning token, every possible wording, independent recall or learning with the new layout.

Willow used 1,989 original and 2,048 input tokens per new layout, Alder 1,969 and 2,018 respectively. Each layout used 60 output tokens per individual. Total 12,090 input and 360 generated tokens, about 40.38 generation seconds, CPU SmolLM2-135M-Instruct, 134,515,008 parameters, zero trained. Local runs/LIFE-05 occupied 148,305 bytes. 151 tests passed, scores audited and archived verification passed. Registration 32ab1bb, review a1a117e, archive 948bfb9. AutoResearch directories 20261212-135644-361423, 20261212-135822-801899 and 20261212-135945-127927.

Proposed LIFE-06 only. Compare a direct natural room lookup against an explicit room shipment and a combined dispatch on the same balanced assignments. Keep memory. This would distinguish difficulty reading the roster from difficulty using it during command generation.
