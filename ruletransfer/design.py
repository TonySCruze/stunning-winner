import random

ARMS = ("frozen", "target", "related")
WORLDS = {"dev": (600,), "test": (601, 602, 603)}
STEPS = 32
TOTAL = 134515008
TRAINABLE = 3540096
ITEMS = ("key", "coin", "book", "cup", "map", "bell", "ring", "pen")
BOXES = (("oak", "pine"), ("clay", "glass"), ("tin", "steel"), ("silk", "wool"))
ROOMS = (("hall", "porch"), ("loft", "cellar"), ("lobby", "garage"), ("office", "studio"))
PAIRS = ((0, 0), (1, 1), (0, 1), (1, 0), (2, 2), (3, 3), (2, 3), (3, 2))
CONTROLS = (
    "Which animal says meow? A: cat B: cow",
    "Which number is larger? A: 2 B: 8",
    "Follow the instruction: select blue. A: red B: blue",
    "Which is frozen water? A: ice B: steam",
)

def scene(item_group, box_group, room_group, task, variant):
    objects = ITEMS[item_group * 2:item_group * 2 + 2]
    boxes, rooms = BOXES[box_group], ROOMS[room_group]
    swap_box = variant // 4
    swap_room = variant // 2 % 2
    flip = variant % 2
    target = objects[0]
    facts = f"{objects[0]} is in {boxes[swap_box]}. {objects[1]} is in {boxes[1-swap_box]}. {boxes[0]} is in {rooms[swap_room]}. {boxes[1]} is in {rooms[1-swap_room]}."
    if task == "object":
        query, options, index = f"Which box contains the {target}?", boxes, swap_box
    elif task == "box":
        query, options, index = f"Which room contains the {boxes[swap_box]} box?", rooms, swap_box ^ swap_room
    else:
        query, options, index = f"Which room contains the {target}?", rooms, swap_box ^ swap_room
    return f"{facts} {query} A: {options[flip]} B: {options[1-flip]} Answer A or B.", index ^ flip

def training(world, arm, stage):
    rng = random.Random(world + 100 * stage)
    pairs = PAIRS[(stage-1)*4:stage*4]
    # Each eight-update block balances choices and independently varies routes.
    for pair in pairs:
        variants = list(range(8))
        rng.shuffle(variants)
        for i, variant in enumerate(variants):
            task = ("object", "box")[i//2-2] if arm == "related" and i >= 4 else "target"
            box, room = pair
            group = (box + world) % 4
            yield scene(group, box, room, task, variant)

def probes(world):
    # All entities and boxes recur, but these box-room group pairings never train.
    for box in range(4):
        for variant in range(8):
            yield "transfer", *scene((box+world)%4, box, (box+2)%4, "target", variant)
    for stage in (1, 2):
        for box, room in PAIRS[(stage-1)*4:stage*4:2]:
            # Alternate object identity within each modeled pair is conveyed via a
            # new object group, absent for this box in supervised examples.
            for variant in (0, 3, 5, 6):
                yield f"lesson{stage}", *scene((box+world+1)%4, box, room, "target", variant)
    for question, label in zip(CONTROLS, (0, 1, 1, 0)):
        yield "control", question + " Answer A or B.", label
