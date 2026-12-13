"""Prospective campus prompt checks shared by rollout and training builders."""



def inspect_prompt(tok,msg,task,raw,simulation=False):
    if [m['role'] for m in msg]!=['system','user']:
        raise ValueError('Expected a system instruction and a user task')
    system,user=[m['content'] for m in msg]
    if any(t in system+user for t in ('<|im_start|>','<|im_end|>')):
        raise ValueError('Embedded role delimiter')
    if ('PRACTICE SIMULATION' in system)!=simulation:
        raise ValueError('Simulation provenance mismatch')
    if user.count(task)!=1:
        raise ValueError('Missing or duplicated assignment')
    rendered=tok.apply_chat_template(msg,tokenize=False,add_generation_prompt=True)
    ids=tok.apply_chat_template(msg,add_generation_prompt=True)
    if not rendered.endswith('<|im_start|>assistant\n') or tok.encode(rendered,add_special_tokens=False)!=ids:
        raise ValueError('Chat template or generation boundary mismatch')
    target=tok.encode(raw,add_special_tokens=False)
    if len(ids)+len(target)>1024:
        raise ValueError('Prompt exceeds campus training capacity')
    issues=[]
    if not user.rstrip().endswith(task):
        issues.append('request buried')
    if 'LAST ACTION\n' in user:
        action=user.split('LAST ACTION\n')[1].splitlines()[0]
        if user.count(action)>1:
            issues.append('duplicated action')
    return dict(tokens=len(ids),total=len(ids)+len(target),issues=issues)


def require_ready(tok,msg,task,raw,simulation=False):
    result=inspect_prompt(tok,msg,task,raw,simulation)
    if result['issues']:
        raise ValueError(', '.join(result['issues']))
    return result

def check_manifest(review,tok=None):
    """Use development fixtures only. Never request protected messages in reviews."""
    families=review.get('families',{})
    campus={k:v for k,v in families.items()
            if 'search_knowledge' in v.get('system','') and 'set_light' in v['system']}
    if not campus:
        return
    if tok is None:
        from lineage.smollm import AutoTokenizer
        tok=AutoTokenizer.from_pretrained('models/SmolLM2-135M-Instruct',local_files_only=True)
    from life14.library import language
    calls=list(language())
    longest=max(calls,key=lambda x:len(tok.encode(x,add_special_tokens=False)))
    for name,row in campus.items():
        task=row.get('task','').strip()
        if not task or not isinstance(row.get('simulation'),bool):
            raise ValueError(f'{name} needs an exact task and simulation flag')
        if row['reference_response'] not in calls:
            raise ValueError(f'{name} reference outside the campus grammar')
        msg=[dict(role=role,content=row[role]) for role in ('system','user')]
        stat=inspect_prompt(tok,msg,task,longest,row['simulation'])
        if stat['issues'] and not row.get('structure_rationale','').strip():
            raise ValueError(f"{name} needs structural review of {stat['issues']}")
    if not review.get('contrast_review','').strip():
        raise ValueError('Document frozen development behavior when one task fact changes')
