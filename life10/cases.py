from .world import ITEMS,ROOMS,stamp


def probes():
    for kind in ('direct','changed','repeat','faded','missing','unknown'):
        for i,room in enumerate(ROOMS):
            age=2 if kind=='faded' else 1
            old=ROOMS[1-i] if kind=='changed' else room
            past=53-age if kind in ('repeat','changed','faded') else None
            memory=[dict(day=51,item='paper',done=True),
                    dict(day=52,item='paper',done=True,events=[f'08:00 I shipped paper to the {old} room.'])]
            if age==2:
                memory[1]['events']=['08:00 I checked inventory.']
                memory[1]['done']=False
            yield dict(order=dict(day=53,kind=kind,item='paper',room=room,past=past,knows=kind!='unknown'),
                       state=dict(day=52,date=stamp(52),stock=dict(ink=4,paper=4),memory=memory))
