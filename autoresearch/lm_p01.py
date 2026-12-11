"""Summarize exploratory language results and verify the computed gates."""
from .p05 import ci
from progressive.score import analyze


def summarize(data, lock):
    expected = analyze(data['test'])
    if any(data[k] != v for k, v in expected.items()):
        raise ValueError('Analysis mismatch')
    gain = [w['change'] for w in data['worlds']]
    advantage = [w['advantage'] for w in data['worlds']]
    brief = (f"LM-P01 gain {data['gain']:.2%}; combined minus continued "
             f"{data['advantage']:.2%}; passed {data['passed']}")
    lines = ['# LM-P01 review', '', brief, '',
             'These are three random training seeds on one shared protected split. '
             'They are not independent tasks or populations. Language-probe loss is a '
             'six-example diagnostic. Review losses individually.', '']
    for arm, stages in data['stages'].items():
        for index, per_task in enumerate(stages):
            lines.append(f"- {arm}, stage {index}: " + ', '.join(f'{task} {score:.2%}' for task, score in per_task.items()))
    lines += ['', f"Flags for task drops greater than ten percentage points: {data['loss_flags']}",
              '', 'Each score is accuracy over 20 protected numbers. Stage zero uses the unchanged parent. '
              'Subsequent stages add tasks in the protocol order. No uncertainty interval is claimed from three seeds.', '']
    return dict(passed=data['passed'], brief=brief), '\n'.join(lines)
