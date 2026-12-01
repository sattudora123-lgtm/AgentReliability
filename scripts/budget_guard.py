#!/usr/bin/env python3
"""Count tool calls, stop runaway loops.

Usage:
  budget_guard.py init --max-calls 25 [--file .agent_budget.json]
  budget_guard.py record "tool_name" "input summary" [--file ...]
  budget_guard.py status [--file ...]

Exit codes: 0 fine, 3 over budget, 4 repeated identical call (loop).
Stdlib only. Stores state in a small JSON file.
"""
import argparse
import hashlib
import json
import os
import sys

DEFAULT_FILE = ".agent_budget.json"
REPEAT_LIMIT = 2  # the 3rd identical call is treated as a loop


def load(path):
    if not os.path.exists(path):
        sys.exit("No budget file. Run: budget_guard.py init --max-calls N")
    with open(path) as f:
        return json.load(f)


def save(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("init")
    i.add_argument("--max-calls", type=int, default=25)
    i.add_argument("--file", default=DEFAULT_FILE)
    r = sub.add_parser("record")
    r.add_argument("tool")
    r.add_argument("summary")
    r.add_argument("--file", default=DEFAULT_FILE)
    s = sub.add_parser("status")
    s.add_argument("--file", default=DEFAULT_FILE)
    a = p.parse_args()

    if a.cmd == "init":
        save(a.file, {"max_calls": a.max_calls, "calls": 0, "seen": {}})
        print(f"Budget set: {a.max_calls} calls")
        return

    d = load(a.file)
    if a.cmd == "status":
        print(f"{d['calls']}/{d['max_calls']} calls used")
        sys.exit(3 if d["calls"] >= d["max_calls"] else 0)

    key = hashlib.sha256(f"{a.tool}|{a.summary}".encode()).hexdigest()[:16]
    d["calls"] += 1
    d["seen"][key] = d["seen"].get(key, 0) + 1
    save(a.file, d)

    print(f"{d['calls']}/{d['max_calls']} calls used")
    if d["seen"][key] > REPEAT_LIMIT:
        print("LOOP: same tool and input repeated. Change approach or ask the user.")
        sys.exit(4)
    if d["calls"] > d["max_calls"]:
        print("OVER BUDGET: stop and report to the user.")
        sys.exit(3)
    if d["calls"] == d["max_calls"]:
        print("Budget reached: this was the last allowed call.")


if __name__ == "__main__":
    main()
