"""Review P05 world-level decisions and resource accounting independently."""
import math
from statistics import fmean

def check(ok):
    if not ok:
        raise ValueError('Invalid H4-P05 evidence')

def ci(ds):
    avg = fmean(ds)
    m = 2.2621571628540993 * math.sqrt(sum((x-avg)**2 for x in ds)/90)
    return [avg, avg-m, avg+m]

def summarize(data, lock):
    rates = (.001, .01)
    totals = {str(r): 0 for r in rates}
    for row, (s, r) in zip(data['dev'], [(s, r) for s in range(601, 611) for r in rates], strict=True):
        m, v = row['meta'], row['result']
        check((m['seed'], m['rate'], v['total'], v['active']) == (s, r, 1099032, 15884))
        check(set(v['strata']) == {'acquisition'})
        totals[str(r)] += v['strata']['acquisition']['adapted_counts']['changed']
    check(lock == dict(rate=.01 if totals['0.01'] > totals['0.001'] else .001, correct=totals, cases=2400))
    by = {k: [] for k in ('acquisition', 'familiar', 'novel')}
    lines = ['# H4-P05 review', '', '| Stratum | Adapted conflict | Frozen conflict | Adapted all | Frozen all | Return | Gain |',
             '|---|---:|---:|---:|---:|---:|---:|']
    for row, s in zip(data['test'], range(701, 711), strict=True):
        m, v = row['meta'], row['result']
        check((m['seed'], m['rate'], v['total'], v['active'], v['freeze_total'], v['freeze_active']) ==
              (s, lock['rate'], 1099032, 15884, 1083148, 0))
        for name, n in (('acquisition', 240), ('familiar', 24), ('novel', 24)):
            item = v['strata'][name]
            a, f = item['adapted_counts'], item['freeze_counts']
            check(a['n'] == f['n'] == n and 0 < a['conflicts'] == f['conflicts'] <= n)
            check(item['frozen'] == item['returned'])
            by[name].append((a, f))
    gains = {}
    for name, rows in by.items():
        gains[name] = [(a['learned']-f['learned'])/a['conflicts'] for a, f in rows]
        result = data['strata'][name]
        vals = [fmean(a['learned']/a['conflicts'] for a, f in rows),
                fmean(f['learned']/f['conflicts'] for a, f in rows),
                fmean(a['changed']/a['n'] for a, f in rows),
                fmean(f['changed']/f['n'] for a, f in rows),
                fmean(a['retained']/a['n'] for a, f in rows)]
        check(all(math.isclose(x, result[k], abs_tol=1e-12) for x, k in zip(vals,
              ('conflict_changed', 'frozen_conflict_changed', 'changed', 'frozen_changed', 'retained'), strict=True)))
        check(all(math.isclose(x, y, abs_tol=1e-12) for x, y in zip(ci(gains[name]), result['gain'], strict=True)))
        lines.append(f'| {name} | ' + ' | '.join(f'{x:.2%}' for x in vals+[fmean(gains[name])]) + ' |')
    lines += ['**Legend.** Stratum identifies adapted examples, unadapted familiar compositions, or withheld compositions. '
              'Adapted conflict and Frozen conflict are changed-rule accuracy on conflicting inputs; Adapted all and Frozen all '
              'are changed-rule accuracy on every input; Return is old-rule accuracy after restoring the old route and environment; '
              'Gain is adapted minus frozen conflict accuracy. Each percentage is an unpenalized mean over ten worlds.', '']
    for a, b in (('acquisition', 'novel'), ('acquisition', 'familiar'), ('familiar', 'novel')):
        expected = ci([x-y for x, y in zip(gains[a], gains[b], strict=True)])
        check(all(math.isclose(x, y, abs_tol=1e-12) for x, y in zip(expected, data['contrasts'][a+'_minus_'+b], strict=True)))
    lines += ['| Comparison | Mean | 95% interval |', '|---|---:|---:|']
    for name in by:
        avg, low, high = ci(gains[name])
        lines.append(f'| {name} gain | {avg:.2%} | {low:.2%} to {high:.2%} |')
    for a, b in (('acquisition', 'novel'), ('acquisition', 'familiar'), ('familiar', 'novel')):
        avg, low, high = data['contrasts'][a+'_minus_'+b]
        lines.append(f'| {a} minus {b} gain | {avg:.2%} | {low:.2%} to {high:.2%} |')
    lines += ['**Legend.** Comparison names the changed-rule conflict accuracy gain relative to freezing '
              'or the difference between two such gains. Mean is the equally weighted average across ten test worlds; '
              'the interval is a two-sided 95% Student t interval with nine degrees of freedom. Values are percentage points, '
              'with no penalty.', '']
    gates = dict(acquisition=data['strata']['acquisition']['conflict_changed'] >= .5,
                 gain=ci(gains['acquisition'])[1] > 0,
                 transfer_gap=data['contrasts']['acquisition_minus_novel'][1] > 0)
    passed = all(gates.values())
    check(data['passed'] == passed)
    brief = f"Acquisition conflict {data['strata']['acquisition']['conflict_changed']:.2%}, novel conflict {data['strata']['novel']['conflict_changed']:.2%}, passed {passed}"
    return dict(passed=passed, gates=gates, brief=brief), '\n'.join(lines + [brief, ''])
