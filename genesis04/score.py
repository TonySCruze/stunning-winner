import sys
import re
from pathlib import Path
from .prepare import MODES, cases, read, save


def meaning(answer, target):
    return re.fullmatch(r'(?:(?:the|a|an) )?'+re.escape(target)+r'[.!]?',answer.strip().lower()) is not None


def score(root):
    records = read(root/'test.json')
    result = {}
    for mode,limit in MODES.items():
        pairs = {}
        exact = correct = tokens = stopped = 0
        rows = records[mode]['rows']
        for row,(family,i,q,target) in zip(rows,cases('test'),strict=True):
            assert q in row['prompt'] and 0 < row['tokens'] <= limit
            assert row['prompt'].rstrip().endswith('<think>' if mode=='thinking' else '</think>')
            ok = row['ended'] and meaning(row['answer'],target)
            pairs.setdefault(family+str(i),[]).append(ok)
            correct += ok
            exact += row['ended'] and row['answer'].strip() == target
            stopped += row['ended']
            tokens += row['tokens']
        result[mode] = dict(correct=correct,exact=exact,stopped=stopped,tokens=tokens,
            pairs=sum(map(all,pairs.values())),by_pair=pairs,**records[mode])
    return result


def summary(data, choices):
    brief = ', '.join(f"{mode} {r['pairs']}/8 pairs" for mode,r in data.items())
    return dict(passed=data['direct']['pairs']>=6,brief=brief), '# '+brief


if __name__ == '__main__':
    save(Path(sys.argv[2]),score(Path(sys.argv[1])))
