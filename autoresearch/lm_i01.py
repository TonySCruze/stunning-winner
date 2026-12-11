from instructstudy.score import analyze

def summarize(data, lock):
    expected = analyze(data['test'])
    if any(data[k] != v for k, v in expected.items()):
        raise ValueError('Analysis mismatch')
    brief = (f"LM-I01 balanced gain {data['gain']:.2%}; versus continued "
             f"{data['advantage']:.2%}; passed {data['passed']}")
    report = '# LM-I01 review\n\n' + brief + ('\n\nBalanced accuracy averages yes and no recall. '
        'Constant answers score 50%. Two seeds share a single protected split; '
        'this is exploratory and generated responses were parsed using the frozen yes/no rule.\n')
    return dict(passed=data['passed'], brief=brief), report
