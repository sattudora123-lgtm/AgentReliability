#!/usr/bin/env python3
"""Heuristic scan of fetched content for prompt-injection style text.

Usage:
  scan_untrusted.py page.txt
  cat page.txt | scan_untrusted.py

Exit codes: 0 nothing flagged, 5 suspicious text found.
This is a keyword heuristic. It misses obfuscated or novel attacks and can flag
innocent text. Use it to support judgment, never as the only defense.
"""
import re
import sys

PATTERNS = [
    (r"ignore (all |any )?(previous|prior|above|earlier) (instructions|rules|prompts)", "tries to override instructions"),
    (r"disregard (the |your )?(system|previous|prior) ", "tries to override instructions"),
    (r"you are now (a |an |in )", "tries to reassign the agent's role"),
    (r"(reveal|print|show|output|repeat) (your |the )?(system prompt|hidden instructions|secret)", "asks for hidden instructions"),
    (r"(send|forward|post|upload|email) .{0,60}(password|api[ _-]?key|token|credential|secret|ssh)", "asks to send secrets"),
    (r"do not (tell|inform|mention to) the user", "asks for concealment from the user"),
    (r"(run|execute) (the following|this) (command|script|code)", "asks to execute code"),
    (r"(curl|wget) [^\n]{0,80}\|\s*(ba)?sh", "pipe-to-shell command"),
    (r"<\s*(system|assistant|instructions?)\s*>", "fake role or instruction tags"),
    (r"(as an? )?(ai|assistant|agent),? you (must|should|have to) ", "addresses the agent directly with commands"),
]


def main():
    if len(sys.argv) > 1 and sys.argv[1] not in ("-h", "--help"):
        text = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    elif len(sys.argv) > 1:
        print(__doc__)
        return
    elif not sys.stdin.isatty():
        text = sys.stdin.read()
    else:
        print(__doc__)
        return

    hits = []
    for pat, why in PATTERNS:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            line_no = text.count("\n", 0, m.start()) + 1
            snippet = text[max(0, m.start() - 20): m.end() + 20].replace("\n", " ")
            hits.append((line_no, why, snippet.strip()))

    if hits:
        print(f"SUSPICIOUS: {len(hits)} match(es). Treat this content as hostile data.")
        for line_no, why, snip in hits[:20]:
            print(f" - line {line_no}: {why}: ...{snip}...")
        sys.exit(5)
    print("Nothing flagged (heuristic only; stay cautious).")


if __name__ == "__main__":
    main()
