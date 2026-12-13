"""Read-only day-zero restoration independent of comparison data and LIFE state."""
from .prepare import Path,read,digest,folder,ARMS,PINS,render


def restore():
    from sequence5.study import torch,AutoTokenizer,AutoModelForCausalLM
    state=read(Path('research/GENESIS-01-founder.json'))
    if (state['id'],state['parent'],state['day'],state['memories'],state['experiences'],
        state['updates'],state['training_enabled'])!=('GENESIS-01-001',None,0,[],[],0,False):
        raise ValueError('Expected clean day zero')
    name,fmt=ARMS[state['arm']]
    p=folder(name)
    ref=state['reference']
    hashes={f.name:digest(f) for f in p.iterdir() if f.is_file() and f.suffix in ('.json','.txt','.safetensors')}
    if hashes!=ref['hashes'] or (ref['revision'],hashes['model.safetensors'])!=PINS[name]:
        raise ValueError('Founder files changed')
    tok=AutoTokenizer.from_pretrained(p,local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(p,local_files_only=True,use_safetensors=True,dtype=torch.float32)
    model.requires_grad_(False)
    model.eval()
    return state,tok,model


if __name__=='__main__':
    state,tok,model=restore()
    print(state['id'],state['arm'],sum(p.numel() for p in model.parameters()),'parameters',
          sum(p.numel() for p in model.parameters() if p.requires_grad),'trainable')
