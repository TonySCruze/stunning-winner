from naturalstudy.score import analyze

def summarize(data, lock):
    expected = analyze(data['test'])
    if any(data[k] != v for k, v in expected.items()):
        raise ValueError('Analysis mismatch')
    brief = (f"LM-N01 mean gain {data['gain']:.2%}; versus continued "
             f"{data['advantage']:.2%}; passed {data['passed']}")
    report = '# LM-N01 review\n\n' + brief + ('\n\nScores are conservative lexical matches to natural answers. '
        'Two seeds share the same protected examples; '
        'this is exploratory and natural responses were scored using frozen keyword rules.\n')
    return dict(passed=data['passed'], brief=brief), report
