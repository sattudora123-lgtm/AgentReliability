#!/usr/bin/env python3
"""Give a deterministic verdict on a tool result.

Usage:
  check_tool_result.py --exit-code 0 --status 200 --body-file out.txt
  echo "response text" | check_tool_result.py --exit-code 0

Verdicts: OK, FAILED, UNKNOWN. Exit codes: 0 OK, 1 FAILED, 2 UNKNOWN.
UNKNOWN means "do not claim success; verify another way".
Heuristic only: a clean verdict is not proof the task worked.
"""
import argparse
import re
import sys

FAIL_PATTERNS = [
    r"\btraceback \(most recent call last\)",
    r"\b(internal server error|bad gateway|service unavailable|gateway timeout)\b",
    r"\b(permission denied|access denied|unauthori[sz]ed|forbidden)\b",
    r"\b(not found|no such file|command not found)\b",
    r"\b(rate limit|too many requests|quota exceeded)\b",
    r"\b(timed? ?out|connection (refused|reset))\b",
    r"\bexception\b",
    r"\bfatal\b",
    r"\berror\b",
    r"\bfailed\b",
]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--exit-code", type=int, default=None, help="process exit code, if any")
    p.add_argument("--status", type=int, default=None, help="HTTP status, if any")
    p.add_argument("--body-file", default=None, help="file with output; stdin if omitted and piped")
    p.add_argument("--expect", default=None, help="text that must appear in a successful result")
    a = p.parse_args()

    if a.body_file:
        body = open(a.body_file, encoding="utf-8", errors="replace").read()
    elif not sys.stdin.isatty():
        body = sys.stdin.read()
    else:
        body = ""

    reasons_fail, reasons_unknown = [], []

    if a.exit_code is not None and a.exit_code != 0:
        reasons_fail.append(f"non-zero exit code {a.exit_code}")
    if a.status is not None and a.status >= 400:
        reasons_fail.append(f"HTTP status {a.status}")
    if a.status is not None and 300 <= a.status < 400:
        reasons_unknown.append(f"HTTP redirect {a.status}; follow and re-check")

    text = body.lower()
    for pat in FAIL_PATTERNS:
        m = re.search(pat, text)
        if m:
            reasons_fail.append(f"failure wording found: '{m.group(0)}'")
            break

    stripped = body.strip()
    if not stripped:
        reasons_unknown.append("empty output")
    elif stripped.lower() in {"null", "none", "undefined", "{}", "[]"}:
        reasons_unknown.append("output is an empty value")
    if a.expect and a.expect.lower() not in text:
        reasons_unknown.append(f"expected text not found: '{a.expect}'")
    if a.exit_code is None and a.status is None:
        reasons_unknown.append("no exit code or status given; cannot confirm success")

    if reasons_fail:
        print("FAILED")
        for r in reasons_fail:
            print(" -", r)
        sys.exit(1)
    if reasons_unknown:
        print("UNKNOWN (do not claim success; verify another way)")
        for r in reasons_unknown:
            print(" -", r)
        sys.exit(2)
    print("OK (no failure signals found; still read back important writes)")
    sys.exit(0)


if __name__ == "__main__":
    main()
