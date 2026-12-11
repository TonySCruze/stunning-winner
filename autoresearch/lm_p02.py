from progressive2.score import analyze

def summarize(data, lock):
    expected = analyze(data['test'])
    if any(data[k] != v for k, v in expected.items()):
        raise ValueError('Analysis mismatch')
    brief = (f"LM-P02 balanced gain {data['gain']:.2%}; versus continued "
             f"{data['advantage']:.2%}; passed {data['passed']}")
    report = '# LM-P02 review\n\n' + brief + ('\n\nBalanced accuracy averages yes and no recall. '
        'Constant answers score 50%. Two seeds share a single protected split; '
        'this is exploratory and responses were constrained to yes/no likelihoods.\n')
    return dict(passed=data['passed'], brief=brief), report
