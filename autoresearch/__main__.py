import argparse
from .profiles import STUDIES
from .runner import Run


def main():
    parser = argparse.ArgumentParser(description="AutoResearch v0.1 | run from the EvoMind root")
    subs = parser.add_subparsers(dest="phase", required=True)
    subs.add_parser("check", help="run the local unit suite")
    for phase in ("develop", "evaluate", "verify"):
        sub = subs.add_parser(phase)
        sub.add_argument("study", choices=STUDIES)
        if phase in ('evaluate', 'verify'):
            sub.add_argument('--replay', action='store_true', help='repeat fits when specifically warranted')
            sub.add_argument('--checks', action='store_true', help='rerun the unit suite explicitly')
    args = parser.parse_args()
    run = Run(args.phase, STUDIES.get(getattr(args, "study", None)),
              replay=getattr(args, 'replay', False), checks=getattr(args, 'checks', False))
    print("Evidence", run.folder, flush=True)
    try:
        run.execute()
    except Exception as exc:
        raise SystemExit(f"Stopped. {exc}") from exc


if __name__ == "__main__":
    main()
