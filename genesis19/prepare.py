from pathlib import Path
import hashlib,sys
from autoresearch.runner import read,save,digest
from .model import BASE,MLP,SHA,ROOTS,SEED
from .world import training,jobs

MANIFEST=Path("research/GENESIS-19-model.json")
SMALL=Path("research/GENESIS-04-candidate.json")

def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def verify_models():
    for size,manifest in (("2b",read(MANIFEST)["files"]),("08",read(SMALL)["sha256"])):
        for name,entry in manifest.items():
            expected=entry["sha256"] if isinstance(entry,dict) else entry
            assert file_sha(ROOTS[size]/name)==expected,(size,name)
    assert file_sha(BASE)==SHA
    assert file_sha(MLP)==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]

def review_cases():
    import sys
    sys.path.insert(0,str(Path("runs/qwen-deps").resolve()))
    from transformers import AutoTokenizer
    from .model import render
    from .world import trajectory,begin,advance,teacher
    tok={k:AutoTokenizer.from_pretrained(v,local_files_only=True) for k,v in ROOTS.items()}
    rows={}
    def add(key,chat,answer):
        rendered={}
        for k,t in tok.items():
            p=render(t,chat)
            prefix=t.encode(p,add_special_tokens=False)
            full=t.encode(p+answer+"<|im_end|>",add_special_tokens=False)
            assert full[:len(prefix)]==prefix
            rendered[k]=hashlib.sha256(p.encode()).hexdigest()
        rows[key]=dict(user=chat[1]["content"],messages=chat,reference_response=answer,rendered_sha256=rendered)
    for j in jobs("dev"):
        steps=trajectory(j)
        for index in sorted({0,len(steps)-1}):
            row=steps[index]
            add(f"{j.world}-{j.name}-{index}",row["chat"],row["answer"])
    for w in ("route","stock","convert"):
        j=next(j for j in jobs("dev") if j.world==w)
        state,chat=begin(j)
        advance(state,chat,"set unknown")
        add(w+"-correction",chat,teacher(state))
    return rows

def meta():
    assert read(MANIFEST)["revision"]=="15852e8c16360a2fea060d615a32b45270f8a8fc"
    assert file_sha(BASE)==SHA
    assert file_sha(MLP)==read(Path("research/GENESIS-06-choices.json"))["fit"]["history"][2]["sha"]
    for size,manifest in (("2b",read(MANIFEST)["files"]),("08",read(SMALL)["sha256"])):
        for name,entry in manifest.items():
            p=ROOTS[size]/name
            assert p.is_file()
            if isinstance(entry,dict): assert p.stat().st_size==entry["bytes"]
    review=read(Path("research/GENESIS-19-prompts.json"))["families"]
    expected=review_cases()
    assert review.keys()==expected.keys()
    for k,row in expected.items():
        assert all(review[k][f]==v for f,v in row.items())
    return dict(model_manifest=digest(MANIFEST),small_manifest=digest(SMALL),
                parent=SHA,mlp=file_sha(MLP),seed=SEED,
                training_rows=len(training()),test_jobs=len(jobs("test")),
                precision="bfloat16 frozen backbone, float32 LoRA")

if __name__=="__main__":
    verify_models()
    save(Path(sys.argv[1])/"meta.json",meta())
