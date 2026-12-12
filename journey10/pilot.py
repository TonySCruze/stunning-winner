from .choose import *
from lineage.smollm import SmolLM,torch
b=SmolLM()
print(b.model.generation_config)
for q in [q for q,a in CONTROLS]+[lesson(k)["question"] for k in FACTS]+[retrieve({"Orchid":lesson("Orchid")},lesson("Orchid")["probe"]["question"])+lesson("Orchid")["probe"]["question"]]:
    ids=b.tokenizer.apply_chat_template([dict(role="user",content=q)],add_generation_prompt=True,return_tensors="pt")
    print(b.tokenizer.decode(ids[0]))
    out=b.model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),do_sample=False,max_new_tokens=96)[0,len(ids[0]):]
    print(len(out),b.tokenizer.decode(out))
