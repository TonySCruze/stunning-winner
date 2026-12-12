import sys
from pathlib import Path
from .choose import choose,read,save,metrics


def score(root):
    locks=choose(root)
    assert locks==read(Path('research/LIFE-11B-choices.json'))
    data={}
    for k,lock in locks.items():
        data[k]={}
        for split in ('dev','test'):
            r=read(root/f'{split}-{k}.json')
            assert r['layer']==lock['layer'] and r['parent']==lock['parent']

            data[k][split]=dict(**r,scores=metrics(r,split))
    return data


def summary(data,choices):
    def passed(s):
        def total(mode):
            return sum(s[k+'/'+mode]['complete'] for k in ('lookup','question'))
        for k in ('lookup','question'):
            actions=s[k+'/example']['actions']
            import json
            for i,item in ((0,'ink'),(2,'paper')):
                wanted='recall' if k=='lookup' else 'ask_customer'
                if all(len(a)==2 and json.loads(a[0])['name']==wanted and
                       json.loads(a[1])['arguments']==dict(item=item,destination=room)
                       for a,room in zip(actions[i:i+2],('east','west'))):
                    break
            else:
                return False
        return total('example')>total('alone')
    ok=all(passed(h['test']['scores']) for h in data.values())
    brief='LIFE-11B demonstration prediction '+('met' if ok else 'failed')
    return dict(passed=ok,brief=brief),'# '+brief


if __name__=='__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
