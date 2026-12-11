"""Produce an H4-P06 review from the verified full world records."""
from math import isclose, sqrt
from statistics import fmean, mean


def pct(value):
    return 'Undefined' if value is None else f'{value:.2%}'


def primary_checks(data):
    paired = {arm: [] for arm in ('adaptor-only', 'hindsight-only', 'neither', 'freeze')}
    total_returned = 0
    for row, seed in zip(data['test'], range(801, 811), strict=True):
        arms = row['arms']
        if row['meta']['seed'] != seed:
            raise ValueError('H4-P06 review found a test roster mismatch')
        for arm in arms.values():
            for name, item in arm['strata'].items():
                if item['returned'] != arms['freeze']['strata'][name]['returned']:
                    raise ValueError('H4-P06 review found an original-route mismatch')
        combined = arms['combined']['strata']['novel']['counts']
        total_returned += combined['retained']
        for arm, ds in paired.items():
            reference = arms[arm]['strata']['novel']['counts']
            ds.append(combined['changed'] - reference['changed'])

    lower = {}
    for arm, counts in paired.items():
        values = [hits/24 for hits in counts]
        center = fmean(values)
        half = 2.2621571628540993 * sqrt(sum((value-center)**2 for value in values)/90)
        expected = (center, center-half, center+half)
        if not all(isclose(a, b, abs_tol=1e-12) for a, b in zip(data['contrasts'][arm], expected, strict=True)):
            raise ValueError('H4-P06 review found a primary interval mismatch')
        lower[arm] = expected[1]
    gates = dict(adaptor_only=lower['adaptor-only'] > 0,
                 hindsight_only=lower['hindsight-only'] > 0,
                 neither=sum(paired['neither']) >= 12, freeze=sum(paired['freeze']) > 0,
                 return_accuracy=total_returned >= 216)
    if gates != data['gates'] or all(gates.values()) != data['passed']:
        raise ValueError('H4-P06 review found a gate mismatch')
    return gates


def summarize(data, lock):
    from hindsight.choose import choose
    from hindsight.score import COMPARATORS, analyze

    rescored = analyze(data['test'])
    if choose(data['dev']) != lock or any(data[key] != value for key, value in rescored.items()):
        raise ValueError('H4-P06 summary disagrees with full evidence')
    gates = primary_checks(data)
    lines = ['# H4-P06 review', '', f"Locked learning rate {lock['rate']}. The development combined arm scored "
             f"{lock['correct']['0.001']}/{lock['cases']} at 0.001 and {lock['correct']['0.01']}/{lock['cases']} at 0.01 "
             'on familiar inputs.', '',
             '| Stratum | Arm | Changed | Conflict | Unchanged | Both | Return |',
             '|---|---|---:|---:|---:|---:|---:|']
    for name, results in rescored['strata'].items():
        for arm in COMPARATORS:
            result = results[arm]
            scores = [result[key] for key in ('changed', 'changed_conflict', 'changed_unchanged', 'both_conflict',
                                              'retained')]
            lines.append(f'| {name} | {arm} | ' + ' | '.join(map(pct, scores)) + ' |')
    lines += ['**Legend.** Stratum identifies the P05 acquisition, familiar or novel set. Arm identifies the '
              'adaptation condition or frozen parent. Changed scores every row against the changed rule. Conflict '
              'scores changed answers where the original and changed targets differ. Unchanged scores changed answers '
              'where the targets agree. Both requires correct changed and restored answers on a conflict. Return scores '
              'every row after restoring the original setting and route. Values are unpenalized equal-world means. '
              'Conditional means omit worlds where the relevant subset is empty.', '',
              '| Novel comparison | Mean | Paired 95% interval |', '|---|---:|---:|']
    for arm, (center, low, high) in rescored['contrasts'].items():
        label = 'Interaction' if arm == 'interaction' else f'Combined minus {arm}'
        lines.append(f'| {label} | {100*center:+.2f} pp | {100*low:+.2f} to {100*high:+.2f} pp |')
    lines += ['**Legend.** Novel comparison uses all 24 changed-rule novel rows per world. Interaction subtracts '
              'the hindsight-only minus neither gain from the combined minus adaptor-only gain. Mean is the unpenalized '
              'equal-world difference in percentage points. The interval uses a two-sided paired Student t calculation '
              'with nine degrees of freedom.', '',
              '| Test world | Combined | Adaptor only | Hindsight only | Neither | Binary combined | Frozen | Original return | Oracle arm |',
              '|---|---:|---:|---:|---:|---:|---:|---:|---|']
    for row, oracle in zip(data['test'], rescored['oracle']['worlds'], strict=True):
        raw = [row['arms'][arm]['strata']['novel']['counts'] for arm in COMPARATORS]
        hits = ' | '.join(str(value['changed']) for value in raw)
        lines.append(f"| {row['meta']['seed']} | {hits} | {raw[0]['retained']} | {oracle['arm']} |")
    lines += ['**Legend.** Test world gives the seed. Each arm column gives its changed-rule novel correct count '
              'out of 24. Original return gives the restored-rule correct count out of 24, shared by all arms. '
              'Oracle arm identifies the hindsight choice with the highest changed count, using the protocol tie order.', '',
              f"The retrospective oracle averaged {pct(rescored['oracle']['changed'])} on novel cases.", '',
              '| Arm | Resident | Trainable | Mean fit seconds | Replay payload bytes |',
              '|---|---:|---:|---:|---:|']
    for arm in COMPARATORS:
        values = [row['arms'][arm] for row in data['test']]
        sample = values[0]
        lines.append(f"| {arm} | {sample['resident']:,} | {sample['trainable']:,} | "
                     f"{mean(value.get('seconds', 0) for value in values):.3f} | {sample['replay_buffer_bytes']:,} |")
    lines += ['**Legend.** Arm names the condition. Resident and Trainable count neural scalars per model. Mean fit '
              'seconds averages test fitting time across worlds and excludes parent training, scoring and replay '
              'verification. Replay payload bytes is peak stored tensor data per fit for the training buffer. '
              'The frozen parent performs zero updates.', '',
              'Full world records include parent checkpoint hashes and sizes, fit times, prediction vectors, '
              'feedback and replay digests, and per-stratum counts. Every restored prediction matched the frozen '
              'original-route prediction.', '']
    labels = dict(adaptor_only='Combined exceeds adaptor only by paired interval',
                  hindsight_only='Combined exceeds hindsight only by paired interval',
                  neither='Combined gains at least five points over neither', freeze='Combined exceeds frozen',
                  return_accuracy='Combined novel return reaches 90%')
    for gate, status in gates.items():
        lines.append(f"- {labels[gate]} **{'passed' if status else 'failed'}**")
    passed = rescored['passed']
    brief = f"Combined novel accuracy {pct(rescored['strata']['novel']['combined']['changed'])}, passed {passed}"
    return dict(passed=passed, gates=gates, brief=brief), '\n'.join([*lines, '', brief, ''])
