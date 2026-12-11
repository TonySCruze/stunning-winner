"""Run from the EvoMind root with python -m lineage."""
import argparse
import json
from pathlib import Path

from .engine import Lineage, Policy


def main():
    parser = argparse.ArgumentParser(description="Persistent local EvoMind lineage")
    parser.add_argument("root", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    initialize = actions.add_parser("init")
    initialize.add_argument("--controls", type=Path, required=True)
    initialize.add_argument("--parent", type=Path)
    remember = actions.add_parser("remember")
    remember.add_argument("experience", type=Path)
    cycle = actions.add_parser("cycle")
    cycle.add_argument("request_id")
    cycle.add_argument("experiences", nargs="+")
    cycle.add_argument("--steps", type=int, default=32)
    cycle.add_argument("--learning-rate", type=float, default=.0003)
    cycle.add_argument("--minimum-new-gains", type=int, default=1)
    cycle.add_argument("--maximum-old-losses", type=int, default=0)
    cycle.add_argument("--maximum-control-losses", type=int, default=0)
    actions.add_parser("recover")
    actions.add_parser("status")
    actions.add_parser("upgrade-evaluator")
    review = actions.add_parser("review")
    review.add_argument("request_id")
    review.add_argument("labels", type=Path)
    args = parser.parse_args()
    if args.action == "status":
        from .store import Store
        state = Store(args.root).read()
        result = dict(id=state["id"], active=state["active"], generations=len(state["generations"]),
                      experiences=len(state["experiences"]), accepted_experiences=state["accepted_experiences"],
                      candidates={k:v["status"] for k,v in state["candidates"].items()})
    else:
        from .smollm import SmolLM
        backend = SmolLM()
        lineage = Lineage(args.root, backend)
        if args.action == "init":
            # Check existence before producing a temporary export under the lock.
            with lineage.store.writer():
                if lineage.store.manifest.exists():
                    raise FileExistsError("A lineage already exists here")
                import tempfile
                with tempfile.TemporaryDirectory(dir=args.root) as folder:
                    path = Path(folder) / "initial.pt"
                    backend.export(path, args.parent)
                    checkpoint_hash = lineage.store.keep_checkpoint(path)
            result = lineage.create(lineage.store.checkpoint(checkpoint_hash),
                                    json.loads(args.controls.read_text(encoding="utf-8-sig")))
        elif args.action == "remember":
            result = lineage.remember(json.loads(args.experience.read_text(encoding="utf-8-sig")))
        elif args.action == "recover":
            result = lineage.recover()
        elif args.action == "upgrade-evaluator":
            result = lineage.upgrade_evaluator()
        elif args.action == "review":
            result = lineage.review(args.request_id, json.loads(args.labels.read_text(encoding="utf-8-sig")))
        else:
            policy = Policy(args.minimum_new_gains, args.maximum_old_losses, args.maximum_control_losses)
            result = lineage.cycle(args.request_id, args.experiences, policy,
                                   dict(steps=args.steps, learning_rate=args.learning_rate))
    print(json.dumps(result, indent=2, allow_nan=False))
    if args.action == "cycle" and result["status"] == "failed":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
