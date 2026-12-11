import sys
from pathlib import Path
from sequence5.study import torch, AutoTokenizer, AutoModelForCausalLM, rest_hash, read_checkpoint
from naturalstudy.config import MODEL
from naturalstudy.study import state_hash
from naturalstudy.prepare import fingerprints
from autoresearch.runner import read, save, committed, digest
from .design import ARMS, WORLDS, STEPS, TOTAL, TRAINABLE, training, probes

def run(root, phase):
    if phase == "test":
        choices = Path("research/LM-N07-choices.json")
        committed(choices)
        assert digest(choices) == read(root/"development.json")["decisions"]
    assert fingerprints() == read(root/"reference.json")
    torch.set_num_threads(2)
    torch.use_deterministic_algorithms(True)
    tokenizer = AutoTokenizer.from_pretrained(MODEL, local_files_only=True)
    def encode(question, answer=None):
        messages = [{"role": "user", "content": question}]
        if answer is not None:
            messages.append({"role": "assistant", "content": "AB"[answer]})
        return tokenizer.apply_chat_template(messages, add_generation_prompt=answer is None, return_tensors="pt")
    tokens = [tokenizer.encode(c, add_special_tokens=False) for c in "AB"]
    assert all(len(t)==1 for t in tokens)
    tokens = [t[0] for t in tokens]
    records = []
    parent_root = Path("runs/LM-N06")
    parents = {(r["world"],r["arm"]):r for r in read(Path("research/LM-N06.json"))[phase] if r["stage"]==2}
    for world in WORLDS[phase]:
        for arm in ARMS:
            model = AutoModelForCausalLM.from_pretrained(MODEL, local_files_only=True, dtype=torch.float32)
            model.requires_grad_(False)
            layer = model.model.layers[-1]
            layer.requires_grad_(arm != "frozen")
            assert sum(p.numel() for p in model.parameters()) == TOTAL
            assert sum(p.numel() for p in model.parameters() if p.requires_grad) == (0 if arm=="frozen" else TRAINABLE)
            frozen_hash = rest_hash(model, layer)
            parent=parents[world,arm]
            assert parent["frozen"]==frozen_hash
            ck=read_checkpoint(parent_root/f"{phase}-{world}-{arm}-2.pt",parent["before"],layer)
            assert ck["after"]==parent["after"]
            for stage in (2,3,4):
                before = state_hash(layer)
                examples = list(training(world, arm, stage)) if stage>2 else []
                token_count = 0
                if stage>2:
                    path = root/f"{phase}-{world}-{arm}-{stage}.pt"
                    assert len(examples)==STEPS
                    if path.exists():
                        ck = read_checkpoint(path,before,layer)
                        assert ck["history"] == examples
                        token_count = ck["tokens"]
                    else:
                        import shutil
                        assert shutil.disk_usage(root).free > 1500000000
                        optimizer = torch.optim.AdamW(layer.parameters(), lr=3e-4)
                        model.train()
                        for question, answer in examples:
                            prefix, ids = encode(question), encode(question, answer)
                            assert torch.equal(ids[:, :prefix.shape[1]], prefix)
                            assert ids[0,prefix.shape[1]].item() == tokens[answer]
                            labels = ids.clone()
                            labels[:, :prefix.shape[1]] = -100
                            optimizer.zero_grad()
                            model(input_ids=ids, labels=labels).loss.backward()
                            torch.nn.utils.clip_grad_norm_(layer.parameters(), 1, error_if_nonfinite=True)
                            optimizer.step()
                            token_count += ids.numel()
                        tmp = path.with_suffix(".tmp")
                        torch.save(dict(before=before, after=state_hash(layer), layer=layer.state_dict(), history=examples, tokens=token_count), tmp)
                        tmp.replace(path)
                model.eval()
                outcomes = []
                with torch.inference_mode():
                    for kind, question, answer in probes(world,arm):
                        ids = encode(question)
                        logits = model(input_ids=ids, logits_to_keep=1).logits[0,-1,tokens].tolist()
                        outcomes.append(dict(kind=kind, question=question, answer=answer, logits=logits, tokens=ids.numel()))
                records.append(dict(world=world, arm=arm, stage=stage, before=before, after=state_hash(layer), frozen=frozen_hash, training_tokens=token_count, outcomes=outcomes))
                print(world, arm, stage, flush=True)
            assert rest_hash(model,layer)==frozen_hash
            del model
        save(root/f"{phase}-partial.json", records)
    save(root/f"{phase}.json", records)

if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2])
