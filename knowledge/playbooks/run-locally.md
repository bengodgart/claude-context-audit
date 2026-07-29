---
type: Playbook
title: Run claude-context-audit locally
description: 'How to audit a .claude tree with claude-context-audit on a dev machine.'
generated:
  by: claude-opus-5
  at: '2026-07-29T04:24:12+00:00'
status: stable
---

# Steps

Python 3.9 or newer. Standard library only, so there is nothing to install.

1. `git clone https://github.com/bengodgart/claude-context-audit`
2. `cd claude-context-audit`
3. `python -m cca audit fixtures/claude_home`

Then run it against your own tree: `python -m cca audit ~/.claude`.

## Available commands

* `python -m cca audit <path>` audits a `.claude` directory.
* `--html report.html` or `--md report.md` writes a shareable report.
* `--top N` sets how many items appear in the trim list.

## Tests

```
python -m unittest discover -s tests -v   # 10 tests, no dependencies
```

## Common failures

* **The token numbers will not match a real tokenizer.** They are estimates from the
  four-characters-per-token heuristic, chosen so the tool stays offline and free. Use them for
  ranking and spotting bloat, not for billing.
* It never edits anything. If you expected it to trim files, it will not; the trim list is
  advisory.
