"""Recompute labels and counts using the direct simulator, not matrix evaluator."""
import sys
from pathlib import Path
from combined.study import read
from combined.task import setup, trials
from evomind.world import world
from .prepare import DEV, TEST, LOCK, parent
from .study import roster
from .choose import choose
from .score import analyze
from .evaluate import STRATA

def require(ok):
    if not ok:
        raise ValueError('P05 evidence mismatch')

def audit(root, data):
    require(choose(data['dev']) == read(LOCK))
    require(analyze(data['test']) == {k: data[k] for k in ('passed', 'strata', 'contrasts')})
    for name, seeds in (('dev', DEV), ('test', TEST)):
        expected = [(s, r) for s in seeds for r in roster(s)]
        for row, (seed, rate) in zip(data[name], expected, strict=True):
            _, digest, seconds, size = parent(root, seed)
            require(row['meta'] == dict(seed=seed, kind='ID', rate=rate, parent=digest,
                                        parent_seconds=seconds, parent_bytes=size))
            result = row['result']
            require((result['total'], result['active'], result['freeze_total'], result['freeze_active']) ==
                    (1099032, 15884, 1083148, 0))
            obs, changed_moves, _ = setup(seed, 'ID')
            original_moves = world(seed)
            _, batches = trials(seed, 'ID')
            exposed = {tuple(t) for x, _, _ in batches for t in x.tolist()}
            require(result['distinct_exposed'] == len(exposed))
            require(all(a <= 4 and a + b != 7 for _, a, b in exposed))
            expected_strata = ('acquisition',) if name == 'dev' else STRATA
            require(set(result['strata']) == set(expected_strata))
            for stratum in expected_strata:
                pairs = [(a, b) for a in range(1, 7) for b in range(1, 7)
                         if (stratum == 'acquisition' and a <= 4 and a+b != 7)
                         or (stratum == 'familiar' and (a, b) in ((5, 1), (6, 2)))
                         or (stratum == 'novel' and (a, b) in ((5, 2), (6, 1)))]
                inverse = obs.tolist()
                cases = [(x, a, b) for a, b in pairs for x in range(12)]
                if stratum == 'acquisition':
                    require(exposed <= set(cases))
                else:
                    require(not exposed.intersection(cases))
                labels = [(int(changed_moves[b, changed_moves[a, inverse.index(x)]]),
                           original_moves[b][original_moves[a][x]]) for x, a, b in cases]
                v = result['strata'][stratum]
                require(v['frozen'] == v['returned'])
                for arm, key in (('changed', 'adapted_counts'), ('frozen', 'freeze_counts')):
                    pred, ret = v[arm], v['returned']
                    require(len(pred) == len(ret) == len(cases))
                    require(all(p in range(12) for p in pred + ret))
                    f = {i for i, (y, old) in enumerate(labels) if y != old}
                    c = {i for i, ((y, _), p) in enumerate(zip(labels, pred, strict=True)) if y == p}
                    o = {i for i, ((_, old), p) in enumerate(zip(labels, ret, strict=True)) if old == p}
                    d = v[key]
                    require([d[t] for t in ('n', 'conflicts', 'changed', 'retained', 'learned', 'both')] ==
                            list(map(len, (cases, f, c, o, c & f, c & o & f))))

if __name__ == '__main__':
    audit(Path(sys.argv[1]), read(Path(sys.argv[2])))
    print('Parent hashes, split isolation, direct labels and counts verified.')
