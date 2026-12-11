from ruletransfer.design import WORLDS, TOTAL, TRAINABLE, PAIRS, ITEMS, training as original, scene, probes as old_probes
ARMS=("target","related")
STEPS=64

def training(world, arm, stage):
    return [row for lesson in (1,2) for row in original(world,arm,lesson)]

def probes(world, arm):
    for q,a in training(world,arm,3):
        yield "exact",q,a
    for box,room in PAIRS:
        group=(box+world)%4
        first,second=ITEMS[group*2:group*2+2]
        for v in range(8):
            q,a=scene(group,box,room,"target",v)
            yield "familiar", q.replace(f"contains the {first}?", f"contains the {second}?"),1-a
    for box in range(4):
        for v in range(8):
            yield "transfer",*scene((box+world)%4,box,box^3,"target",v)
    yield from (row for row in old_probes(world) if row[0]=="control")
