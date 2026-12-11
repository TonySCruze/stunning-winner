"""Analyze protected scores, retaining individual task and loss trajectories."""
import sys
from pathlib import Path
from statistics import mean
from combined.study import write
from .config import ARMS, DEV, TEST
from .data import TASKS
from .study import locked, records


def accuracy(stage, task, field='scores'):
    values = stage[field][task]
    recalls = [sum(x['predicted'] == label for x in values if x['target'] == label) /
               sum(x['target'] == label for x in values) for label in (' yes', ' no')]
    return mean(recalls)


def analyze(rows):
    by = {}
    expected = [(seed, arm) for seed in TEST for arm in ARMS]
    for row, (seed, arm) in zip(rows, expected, strict=True):
        if (row['meta']['seed'], row['meta']['arm'], row['meta']['phase']) != (seed, arm, 'test'):
            raise ValueError('Invalid test roster')
        if len(row['stages']) != 4:
            raise ValueError('Invalid stage roster')
        by[seed, arm] = row
    stage_means, details = {}, []
    for arm in ARMS:
        stage_means[arm] = []
        for stage in range(4):
            stage_means[arm].append({task: mean(accuracy(by[seed, arm]['stages'][stage], task)
                                                 for seed in TEST) for task in TASKS})
    for seed in TEST:
        combined, continued = (by[seed, arm] for arm in ARMS)
        base = mean(accuracy(combined['stages'][0], task) for task in TASKS)
        final = mean(accuracy(combined['stages'][3], task) for task in TASKS)
        comparator = mean(accuracy(continued['stages'][3], task) for task in TASKS)
        losses = {task: accuracy(combined['stages'][3], task) - max(
                  accuracy(combined['stages'][i], task) for i in range(TASKS.index(task)+1, 4))
                  for task in TASKS}
        baseline_language = mean(combined['stages'][0]['language_loss'])
        final_language = mean(combined['stages'][3]['language_loss'])
        details.append(dict(seed=seed, baseline=base, combined=final, continued=comparator,
                            change=final-base, advantage=final-comparator,
                            loss_from_best=losses, language_loss_change=final_language-baseline_language))
    gain = mean(x['change'] for x in details)
    advantage = mean(x['advantage'] for x in details)
    passed = (gain >= .05 and advantage >= 0 and
              all(accuracy(by[seed, 'combined']['stages'][3], task) > .5
                  for seed in TEST for task in TASKS))
    return dict(passed=passed, gain=gain, advantage=advantage, stages=stage_means, worlds=details,
                loss_flags=[dict(seed=x['seed'], task=task, change=value) for x in details
                            for task, value in x['loss_from_best'].items() if value < -.10])


if __name__ == '__main__':
    root = Path(sys.argv[1]); locked(root)
    dev, test = records(root, 'dev'), records(root, 'test')
    write(Path(sys.argv[2]), dict(dev=dev, test=test, **analyze(test)))
