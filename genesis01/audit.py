from .score import *


if __name__=='__main__':
    from sequence5.study import AutoTokenizer
    root=Path(sys.argv[1])
    result=score(root)
    assert result==read(Path(sys.argv[2]))
    pins=files()
    for arm,(name,fmt) in ARMS.items():
        tok=AutoTokenizer.from_pretrained(folder(name),local_files_only=True)
        for split in ('dev','test'):
            r=result[arm][split]
            assert r['files']==pins[name]
            for row in r['rows']:
                p=render(tok,fmt,row['case']['user'])
                ids=row['ids']
                assert p==row['prompt'] and len(tok.encode(p,add_special_tokens=False))==row['input_tokens']
                assert 0<len(ids)<=12 and tok.decode(ids,skip_special_tokens=True)==row['output']
                assert row['limit']==(tok.eos_token_id not in ids)
                assert len(ids)==12 or ids[-1]==tok.eos_token_id
