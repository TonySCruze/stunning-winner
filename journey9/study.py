from .choose import *
from lineage.smollm import SmolLM, torch
from lineage.engine import Lineage, Policy
import psutil
import time


class Organism(SmolLM):
    def __init__(self):
        torch.manual_seed(9)
        super().__init__()
        assert sum(p.numel() for p in self.layer.parameters()) == 3540096
        self.signature["study"] = "LM-N09"

    def train(self, parent, experiences, config, work):
        return super().train(parent, experiences+self.replay, config, work)


def peak():
    return psutil.Process().memory_info().peak_wset


def develop(line):
    line.recover()
    for name in FACTS:
        state = line.store.read()
        if name not in state["experiences"]:
            row = lesson(name)
            attempt = line.backend.evaluate(line.store.checkpoint(state["active"]),
                [dict(row["probe"], question=row["question"])])[name]
            row.update(attempt=attempt, parent=state["active"],
                       feedback="Confirmed" if attempt["correct"] else "Use register answer "+row["answer"])
            line.remember(row)
        failed = None
        for j in range(2):
            key = name+str(j)
            hypothesis, steps, rate = review(failed)
            state = line.store.read()
            old = state["accepted_experiences"]
            line.backend.replay = [{k: state["experiences"][i][k] for k in
                                    ("id","question","answer","verified","source")} for i in old]
            if key not in state["candidates"]:
                with line.store.writer():
                    state.setdefault("reviews", {})[key] = dict(source="operator rule", hypothesis=hypothesis,
                        replay=old, prior=name+"0" if j else None)
                    line.store.write(state)
            c = line.cycle(key, [name], Policy(), dict(steps=steps, learning_rate=rate))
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
    lock = json.loads(Path("research/LM-N09-choices.json").read_text())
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
    line = Lineage(Path(sys.argv[1]), Organism())
    {"dev":develop, "test":protected}[sys.argv[2]](line)
