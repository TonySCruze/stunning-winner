"""Run local checks quietly. Keep full evidence and stop on the first error."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import subprocess
import sys


def stage(folder, name, *args):
    log = folder / (name + ".log")
    with log.open("wb") as f:
        result = subprocess.run([sys.executable, "-m", *args], stdout=f, stderr=subprocess.STDOUT)
    output = log.read_text(errors="replace")
    if result.returncode:
        raise SystemExit(f"FAILED {name} (see {log})\n{output[-1200:]}")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--p03", action="store_true", help="audit and rescore archived H4-P03")
    parser.add_argument("--replay", action="store_true", help="also replay all H4-P03 choices")
    args = parser.parse_args()
    if args.replay and not args.p03:
        parser.error("--replay requires --p03")
    folder = Path("runs/checks") / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    folder.mkdir(parents=True)
    print("Logs", folder, flush=True)
    output = stage(folder, "tests", "unittest", "discover", "-s", "tests", "-v")
    count = re.search(r"Ran ([1-9][0-9]*) tests? in ", output)
    if not count:
        raise SystemExit("No test count found. Check tests.log")
    print("Unit suite OK,", count[1], "tests run")
    if not args.p03:
        return
    archive = Path("research/H4-P03.json")
    result = folder / "rescore.json"
    stage(folder, "audit", "combined.audit", "runs/P03", str(archive))
    stage(folder, "score", "combined.score", "runs/P03", str(result))
    data = json.loads(result.read_text())
    if data != json.loads(archive.read_text()):
        raise SystemExit(f"Rescore differs from archive. Inspect {result}")
    if args.replay:
        stage(folder, "replay", "combined.study", "runs/P03", "verify")
    print("H4-P03 audit, selector refit and archive comparison OK.",
          "Replayed all selected actions." if args.replay else "Replay skipped.")
    print("Scientific criteria met:", data["passed"])
    for policy in ("selector", "channel", "threshold", "freeze", "hindsight"):
        row = data["combined"][policy]
        print(f"{policy}: changed {row['current']:.2%}, return {row['retained']:.2%}, "
              f"utility {row['utility']:.2%}")


if __name__ == "__main__":
    main()
