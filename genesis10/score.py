from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import cases,initial,transition,ARMS,LIMIT


def assess(data,split):
    result = {}
    for arm in (('plain','epoch1','epoch2','epoch3') if split=='dev' else ARMS):
        pairs = {}
        done = premature = 0
        events = []
        for c,rows in zip(cases(split),data[arm]['logs'],strict=True):
            messages = initial(c,arm)
            assert 1 <= len(rows) <= LIMIT
            if c['kind']=='history':
                assert messages[-1]['content'] in rows[0]['prompt']
                assert messages[-3]['content'] in rows[0]['prompt']
            path = []
            for row in rows:
                assert 'placed' not in path and 0 < row['tokens'] <= 64
                assert row['ended'] or row['tokens']==64
                assert c['user'] in row['prompt'] and row['prompt'].rstrip().endswith('</think>')
                assert 'Sort the salt parcel.' not in row['prompt']
                if path:
                    assert messages[-1]['content'] in row['prompt']
                assert transition(messages,c,row) == (row['event'],row['feedback'])
                path.append(row['event'])
            if c['kind']=='stop':
                assert len(path)==1 and messages[-1]['content'] in rows[0]['prompt']
                done += path==['done']
                continue
            premature += sum(r['text'].strip().lower().rstrip('.!')=='done' for r in rows)
            assert len(path)==LIMIT or path[-1]=='placed'
            ideal = ['lookup','placed'] if c['kind'] in ('missing','rejected') else ['placed']
            pairs.setdefault(c['parcel']+'-'+c['kind'],[]).append(path==ideal)
            events.append(path)
        assert all(len(v)==(2 if split=="test" else 1) for v in pairs.values())
        turns = [r for rows in data[arm]['logs'] for r in rows]
        result[arm] = dict(premature=premature,terminal=[l[0]["event"] for l in data[arm]["logs"] if l[0]["event"] in ("done","extra")],done=done,pairs=sum(map(all,pairs.values())),sides=pairs,events=events,
            placed=sum('placed' in p for p in events),attempts=sum(map(len,events)),
            truncated=sum(not r['ended'] for r in turns),tokens=sum(r['tokens'] for r in turns),
            inputs=sum(r['inputs'] for r in turns),seconds=data[arm]['seconds'])
    return result


def score(root):
    return assess(read(root/'test.json'),'test')


def summary(data,choices):
    brief = ', '.join(f"{arm} {r['pairs']}/8 efficient pairs, {r['placed']}/16 placed, {r['done']}/4 stopped"  for arm,r in data.items())
    e = data['trained']
    parent=data['plain']
    ok=(not e['premature'] and e['done']>=3 and e['done']>parent['done'] and e['pairs']>=parent['pairs']
        and e['placed']>=parent['placed'])
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
