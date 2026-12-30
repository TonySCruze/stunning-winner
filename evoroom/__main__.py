"""CLI entry point: python -m evoroom --port 8765"""
import argparse
from .server import serve


def main() -> None:
    ap = argparse.ArgumentParser(description="Launch EvoRoom v0 local 3D observer server.")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    serve(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
