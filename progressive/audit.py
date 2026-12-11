"""Independent task-label, split, roster, resource and gate audit."""
import math
from pathlib import Path
import sys
import torch
from combined.study import read
from .choose import choose
from .config import ARMS, CHOICE, DEV, SPLIT_SEED, STEPS, TEST
from .data import TASKS, dataset, fingerprint
from .prepare import fingerprints


def require(condition, reason):
    if not condition:
        raise ValueError('LM-P01 audit: ' + reason)


def label(task, n):
    return ' yes' if ((n % 2 == 0) if task == TASKS[0] else
                      (n % 3 == 0) if task == TASKS[1] else (n > 50)) else ' no'


def audit(root, evidence):
    lock = read(CHOICE)
    require(choose(evidence['dev']) == lock, 'development decision')
    data = dataset(SPLIT_SEED)
    require(fingerprints() == read(root/'reference.json'), 'reference fingerprints')
    exp = {t: {x['number'] for x in data['experience'][t]} for t in TASKS}
    aggregate = {}
    for phase, seeds in (('dev', DEV), ('test', TEST)):
        rows = evidence[phase]
        for row, (seed, arm) in zip(rows, [(s, a) for s in seeds for a in ARMS], strict=True):
            meta = row['meta']
            require((meta['phase'], meta['seed'], meta['arm'], meta['split'], meta['dataset']) ==
                    (phase, seed, arm, 'development' if phase == 'dev' else 'test', fingerprint(data)), 'roster')
            require(row['resident'] == 134515008 and row['trainable'] == 3540096, 'capacity')
            require(len(row['stages']) == 4, 'stage count')
            split = data[meta['split']]
            for index, stage in enumerate(row['stages']):
                require(stage['stage'] == index and len(stage['language_loss']) == 6, 'stage or language probe')
                require(all(math.isfinite(x) for x in stage['language_loss']), 'language loss')
                require(stage['fit_seconds'] >= 0 and stage['eval_seconds'] >= 0 and stage['inference_tokens'] > 0, 'resources')
                require(len(stage['history']) == (STEPS if index else 0), 'update count')
                if index:
                    for t, n, prior, p in stage['history']:
                        require(t == TASKS[index-1] and n in exp[t], 'current split')
                        allowed = TASKS[:index-1] if arm == 'combined' and index > 1 else (t,)
                        require(prior in allowed and p in exp[prior], 'replay split')
                    path = root/f'{phase}-{seed}-{arm}-{index}.pt'
                    require(path.stat().st_size == stage['checkpoint_bytes'], 'checkpoint bytes')
                    saved = torch.load(path, map_location='cpu', weights_only=True)
                    require(saved['history'] == stage['history'] and bool(saved['optimizer']['state']), 'checkpoint state')
                    require(saved['before_hash'] == row['stages'][index-1]['layer_sha256'] and
                            saved['after_hash'] == stage['layer_sha256'], 'checkpoint chain')
                for field in ('scores', 'unassisted'):
                    for task in TASKS:
                        scores = stage[field][task]
                        expected = [x['number'] for x in split[task]]
                        require([x['number'] for x in scores] == expected, 'evaluation roster')
                        for item in scores:
                            require(item['target'] == label(task, item['number']), 'direct answer')
                            a, b = item['scores']
                            require(math.isfinite(a) and math.isfinite(b) and item['predicted'] ==
                                    (' yes' if a >= b else ' no'), 'prediction')
            aggregate[phase, seed, arm] = row
        for seed in seeds:
            a, b = (aggregate[phase, seed, arm] for arm in ARMS)
            require(a['stages'][0]['scores'] == b['stages'][0]['scores'], 'initial model')
            for stage in range(1, 4):
                require([x[1] for x in a['stages'][stage]['history']] ==
                        [x[1] for x in b['stages'][stage]['history']], 'matched experiences')
    changes, advantages = [], []
    for seed in TEST:
        a, b = (aggregate['test', seed, arm] for arm in ARMS)
        def avg(row, stage):
            return sum(sum(x['predicted'] == x['target'] for x in row['stages'][stage]['scores'][t])/20
                       for t in TASKS)/3
        changes.append(avg(a, 3)-avg(a, 0)); advantages.append(avg(a, 3)-avg(b, 3))
    gain, advantage = sum(changes)/len(changes), sum(advantages)/len(advantages)
    require(abs(evidence['gain']-gain) < 1e-12 and abs(evidence['advantage']-advantage) < 1e-12, 'primary metric')
    require(evidence['passed'] == (gain >= .05 and advantage >= 0), 'decision gate')


if __name__ == '__main__':
    audit(Path(sys.argv[1]), read(Path(sys.argv[2])))
    print('Independent roster, labels, splits, checkpoints and gates verified')
