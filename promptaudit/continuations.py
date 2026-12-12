"""Post-hoc token budget check, never changes PA-01 scores."""
from pathlib import Path
from time import monotonic
from autoresearch.runner import read, save
from lineage.smollm import SmolLM,torch
from .prepare import checkpoint,roster
from .design import classify
from .held import TEST


def main():
    archive=read(Path("research/PA-01.json"))
    model=SmolLM()
    model.model.eval()
    tok=model.tokenizer
    out={}
    with torch.inference_mode():
        for key,sha in roster().items():
            if key!="stock":
                model.validate(checkpoint(key,sha))
            subset=[r for r in archive[key]["rows"] if r["kind"]=="story" and
                    r["arm"] in ("legacy","plain") and r["capped"]]
            rows=[]
            start=monotonic()
            for i in range(0,len(subset),8):
                batch=subset[i:i+8]
                n=max(len(r["input_ids"]) for r in batch)
                padded=[[tok.eos_token_id]*(n-len(r["input_ids"]))+r["input_ids"] for r in batch]
                mask=[[0]*(n-len(r["input_ids"]))+[1]*len(r["input_ids"]) for r in batch]
                tokens=model.model.generate(input_ids=torch.tensor(padded),attention_mask=torch.tensor(mask),
                                            do_sample=False,max_new_tokens=64)
                for r,t in zip(batch,tokens,strict=True):
                    ids=t[n:].tolist()
                    if tok.eos_token_id in ids:
                        ids=ids[:ids.index(tok.eos_token_id)+1]
                    text=tok.decode(ids,skip_special_tokens=True)
                    rows.append(dict(index=r["index"],arm=r["arm"],ids=ids,text=text,
                        same=ids[:16]==r["ids"],capped=ids[-1]!=tok.eos_token_id,
                        named=classify(text)==TEST[r["index"]][2]))
            out[key]=dict(rows=rows,seconds=monotonic()-start)
            print(key,len(rows),flush=True)
    save(Path("research/PA-01-continuations.json"),out)


if __name__=="__main__":
    main()
