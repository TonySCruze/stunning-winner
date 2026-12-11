"""Frozen retrieval and update schedules independent of protected queries."""
ARMS = ('frozen', 'combined', 'continued')
def schedule(arm,stage):
    if arm=='frozen' or stage==0: return []
    return [index for pair in range(4) for index in (2*(stage-1)+pair%2, pair%2 if stage==2 and arm=='combined' else 2*(stage-1)+pair%2)]
def memory_for(rows,i,stage):
    if i>=2*stage: return []
    return [dict(role='user',content=rows[i][0]),dict(role='assistant',content=rows[i][1])]
