import json
from life14.library import language,EXAMPLE


def components(row,choices,tok):
    """Fail closed unless the tokenizer separates tool, color and topic."""
    raw=row['turn']['text']
    call=json.loads(raw)
    if call['name']!=EXAMPLE:
        raise ValueError('Expected an example lookup')
    query=call['arguments']['query'].split()
    if len(query)!=2 or len(choices)!=3:
        raise ValueError('Unsupported query or grammar')
    paths=[(json.loads(s),tok.encode(s,add_special_tokens=False)) for s in language()]
    ids=tok.encode(raw,add_special_tokens=False)
    def field(c):
        parts=c['arguments'].get('query','').split()
        return [c['name'],*(parts+['',''])[:2]]
    branches=[]
    for i in range(len(ids)):
        opts=[(c,p[i]) for c,p in paths if p[:i]==ids[:i]]
        if len(set(t for c,t in opts))>1:
            j=len(branches)
            assert len(set((field(c)[j],t) for c,t in opts))==len(set(t for c,t in opts))==len(set(field(c)[j] for c,t in opts))
            branches.append(set(t for c,t in opts))
    assert branches==[set(opts) for _,opts,_ in choices]
    return query


def feedback(row,choices,tok):
    color,topic=components(row,choices,tok)
    user=row['messages'][1]['content']
    import re
    plant=re.search(r'for the (\w+) plant\.$',user)
    tags=re.findall(r'Current: The '+plant[1]+r' plant has a (\w+) tag\.',user) if plant else []
    if len(set(tags))!=1:
        raise ValueError('Missing unambiguous current plant evidence')
    return (True,color==tags[0],topic=='tag')
