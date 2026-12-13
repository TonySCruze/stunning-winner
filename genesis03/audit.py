from .score import *


if __name__=='__main__':
    from sequence5.study import AutoTokenizer
    from genesis01.prepare import folder
    tok=AutoTokenizer.from_pretrained(folder('360M-Instruct'),local_files_only=True)
    data=score(Path(sys.argv[1]))
    assert data==read(Path(sys.argv[2]))
    for r in data['tests'].values():
        for x in r['rows']:
            assert render(tok,'chat',x['case']['user'])==x['prompt']
            assert tok.decode(x['ids'],skip_special_tokens=True)==x['output']
            assert x['limit']==(tok.eos_token_id not in x['ids'])
