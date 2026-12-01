# agent-reliability

A skill that makes AI agents more reliable, safer and cost-aware on multi-step,
tool-using work. It targets problems seen in 2026 research and production reports:

- Silent tool failures and "hallucinated success"
- Confident wrong answers
- Prompt injection and poisoned memory
- Runaway loops and cost blowups
- Context drift on long tasks
- Risky actions taken without a human check

## What's inside

```
agent-reliability/
├── SKILL.md                        # the skill (frontmatter + instructions)
├── references/
│   ├── problems-and-mitigations.md # each problem, the rule that addresses it, sources
│   └── high-risk-actions.md        # approval checklist
├── templates/
│   ├── run_log.md
│   └── verification_report.md
└── scripts/                        # stdlib-only Python helpers
    ├── check_tool_result.py        # verdict: OK / FAILED / UNKNOWN
    ├── budget_guard.py             # call budget + loop detection
    └── scan_untrusted.py           # heuristic prompt-injection scan
```

## Install

Claude Code (project or user skills folder):

```bash
git clone https://github.com/<your-username>/agent-reliability.git
cp -r agent-reliability/agent-reliability ~/.claude/skills/
```

Other tools that read the Agent Skills layout: copy the `agent-reliability/`
folder into that tool's skills directory (for example `.agents/skills/`).

## Helper scripts

```bash
# Is this tool result really a success?
python3 scripts/check_tool_result.py --exit-code 0 --status 200 --body-file out.txt

# Budget and loop guard
python3 scripts/budget_guard.py init --max-calls 25
python3 scripts/budget_guard.py record web_search "ai agent failures"

# Scan fetched content for injection-style text
python3 scripts/scan_untrusted.py page.txt
```

## Honest limits

- This is prompt-level guidance plus simple heuristics. Models can still ignore it.
- The scripts are not security products; the scanner misses obfuscated attacks.
- Enforce important rules (permissions, spending caps, approval gates) in code
  and infrastructure too.
- Not benchmarked. Evaluate it on your own tasks before relying on it.
- Some cited figures (70-95% failure rate, Gartner pause claim) came from
  secondary sources and are marked UNVERIFIED in the references.

## License

MIT
