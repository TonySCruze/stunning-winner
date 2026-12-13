from .score import *


if __name__=='__main__':
    from sequence5.study import AutoTokenizer,torch
    from genesis01.prepare import folder
    tok=AutoTokenizer.from_pretrained(folder('360M-Instruct'),local_files_only=True)
    root=Path(sys.argv[1])
    data=score(root)
    assert data==read(Path(sys.argv[2]))
    for r in data['epochs']+[data['parent'],data['branch']]:
        for row in r['rows']:
            assert row['prompt']==render(tok,'chat',row['case']['user'])
            assert row['output']==tok.decode(row['ids'],skip_special_tokens=True)
            assert row['limit']==(tok.eos_token_id not in row['ids'])
            assert len(row['ids'])==16 or row['ids'][-1]==tok.eos_token_id
