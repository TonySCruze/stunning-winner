from .choose import *
from .meaning import judge
from lineage.smollm import SmolLM, torch
from lineage.engine import Lineage, Policy, validate_probe
from autoresearch.budget import require_managed_run
import psutil
import time
import hashlib


class Organism(SmolLM):
    def __init__(self,root):
        require_managed_run()
        torch.manual_seed(10)
        super().__init__()
        assert sum(p.numel() for p in self.layer.parameters()) == 3540096
        self.signature.update(study="LM-N10", evaluation=dict(greedy=True,max_new_tokens=128,scorer="calendar+review"))
        self.cache = {}
        self.root = root

    def train(self,parent,experiences,config,work):
        return super().train(parent,experiences+self.replay,config,work)

    @torch.inference_mode()
    def evaluate(self, checkpoint, probes):
        self.validate(checkpoint)
        self.model.eval()
        results = {}
        pending = {}
        for p in probes:
            validate_probe(p)
            assert "response_mode" not in p
            q = p["question"]
            cache = (checkpoint,q)
            if cache in self.cache:
                results[p["id"]] = dict(self.cache[cache],cached=True,seconds=0)
                continue
            start = time.perf_counter()
            ids = self.tokenizer.apply_chat_template([dict(role="user",content=q)],
                add_generation_prompt=True,return_tensors="pt")
            assert ids.numel() <= 512
            output = self.model.generate(input_ids=ids,attention_mask=torch.ones_like(ids),
                do_sample=False,max_new_tokens=128)[0,ids.numel():]
            text = self.tokenizer.decode(output,skip_special_tokens=True)
            capped = output[-1].item()!=self.model.generation_config.eos_token_id
            label = None if capped else judge(text,p)
            row = dict(text=text,input_tokens=ids.numel(),generated_tokens=len(output),
                assembled=self.tokenizer.decode(ids[0]),capped=capped,correct=label,
                seconds=time.perf_counter()-start,cached=False)
            self.cache[cache] = results[p["id"]] = row
            if label is None:
                key = hashlib.sha256(json.dumps([q,p["expected"],text]).encode()).hexdigest()[:12]
                pending[key] = dict(probe=p,outcome=row)
        if pending:
            request = self.root/"pending.json"
            request.write_text(json.dumps(pending))
            while pending:
                for k,v in list(pending.items()):
                    path = self.root/(k+".label")
                    if path.exists():
                        reason = path.read_text().strip()
                        if not reason:
                            continue
                        assert reason[:2] in ("+ ","- ")
                        v["outcome"].update(correct=reason[0]=="+",reviewer="Codex",reason=reason[2:],initial=None)
                        del pending[k]
                if pending:
                    time.sleep(1)
            request.unlink()
        return results


def peak():
    return psutil.Process().memory_info().peak_wset


def develop(line):
    line.recover()
    for name in FACTS:
        state = line.store.read()
        rows = pair(name)
        attempts = line.backend.evaluate(line.store.checkpoint(state["active"]),
            [dict(r["probe"],question=r["question"]) for r in rows])
        for row in rows:
            row.update(attempt=attempts[row["id"]],parent=state["active"],feedback="Verified calendar: "+row["answer"])
            line.remember(row)
        failed = None
        for j in range(2):
            key = name+str(j)
            hypothesis, steps, rate = review(failed)
            state = line.store.read()
            old = state["accepted_experiences"]
            line.backend.replay = [{k: state["experiences"][i][k] for k in
                                    ("id","question","answer","verified","source")} for i in old]
            with line.store.writer():
                state.setdefault("reviews", {})[key] = dict(source="operator rule", hypothesis=hypothesis,
                    replay=old, prior=name+"0" if j else None)
                line.store.write(state)
            c = line.cycle(key, [r["id"] for r in rows], Policy(minimum_new_gains=2), dict(steps=steps, learning_rate=rate))
            if c["status"] not in ("accepted","rejected"):
                raise ValueError("Stop for review or interruption")
            with line.store.writer():
                state = line.store.read()
                state["candidates"][key].setdefault("process_peak_bytes", peak())
                line.store.write(state)
            if c["status"] == "accepted":
                break
            failed = c


def protected(line):
    from .sealed import probes
    root = line.store.root
    lock = json.loads(Path("research/LM-N10-choices.json").read_text())
    assert lock == choices(root)
    history = {}
    for i, name in enumerate(FACTS, 1):
        history[name] = line.store.read()["experiences"][name]
        for aided in (False, True):
            start = time.perf_counter()
            prompts = probes(i)
            for p in prompts:
                p["context"] = retrieve(history, p["question"]) if aided else ""
                p["question"] = p["context"]+p["question"]
            lookup = time.perf_counter()-start
            for arm, index in (("base",0), ("line",i)):
                path = root/f"{i}-{arm}-{int(aided)}.json"
                if path.exists():
                    continue
                checkpoint = lock["chain"][index]
                start = time.perf_counter()
                responses = line.backend.evaluate(line.store.checkpoint(checkpoint), prompts)
                result = dict(checkpoint=checkpoint, prompts=prompts, responses=responses,
                              shared_prompt_seconds=lookup, seconds=time.perf_counter()-start, peak=peak())
                tmp = path.with_suffix(".tmp")
                tmp.write_text(json.dumps(result))
                tmp.replace(path)


if __name__ == "__main__":
    line = Lineage(Path(sys.argv[1]), Organism(Path(sys.argv[1])))
    {"dev":develop, "test":protected}[sys.argv[2]](line)

