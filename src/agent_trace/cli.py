import argparse
import json
import sys
from .core import analyze, load_events, render_text


def main(argv=None):
    parser = argparse.ArgumentParser(prog="agent-trace")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("analyze")
    cmd.add_argument("path")
    cmd.add_argument("--json", dest="json_out")
    cmd.add_argument("--fail-on", default="")
    args = parser.parse_args(argv)
    report = analyze(load_events(args.path))
    if args.json_out:
        open(args.json_out, "w", encoding="utf-8").write(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2) if args.json_out else render_text(report))
    failures = set(x.strip() for x in args.fail_on.split(",") if x.strip())
    if ("errors" in failures and report["error_count"]) or ("loops" in failures and report["loop_count"]):
        return 1
    return 0

if __name__ == "__main__":
    sys.exit(main())
