from pathlib import Path
import sys
from autoresearch.runner import read,save
from .world import cases,initial,advance,ARMS,LIMIT


def assess(data,split):
    result = {}
    for arm in ARMS:
        pairs = {}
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
                assert advance(messages,c,row) == (row['event'],row['feedback'])
                path.append(row['event'])
            assert len(path)==LIMIT or path[-1]=='placed'
            ideal = ['lookup','placed'] if c['kind'] in ('missing','rejected') else ['placed']
            pairs.setdefault(c['parcel']+'-'+c['kind'],[]).append(path==ideal)
            events.append(path)
        assert all(len(v)==2 for v in pairs.values())
        turns = [r for rows in data[arm]['logs'] for r in rows]
        result[arm] = dict(pairs=sum(map(all,pairs.values())),sides=pairs,events=events,
            placed=sum('placed' in p for p in events),attempts=len(turns),
            truncated=sum(not r['ended'] for r in turns),tokens=sum(r['tokens'] for r in turns),
            inputs=sum(r['inputs'] for r in turns),seconds=data[arm]['seconds'])
    return result


def score(root):
    return assess(read(root/'test.json'),'test')


def summary(data,choices):
    brief = ', '.join(f"{arm} {r['pairs']}/8 efficient pairs, {r['placed']}/16 placed" for arm,r in data.items())
    e = data['trained']
    passed = [k for k,v in e['sides'].items() if all(v)]
    ok = (len(passed)>data['plain']['pairs']
          and sum(k.endswith('-history') for k in passed)==2
          and sum(k.endswith(('-missing','-visible')) for k in passed)>=3
          and any(k.endswith('-rejected') for k in passed))
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
