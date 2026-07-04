# claude-context-audit

**See what your `CLAUDE.md` actually costs.** Point it at a `.claude/` directory and it estimates the token weight of your instructions file, every `@import` it pulls in, and every skill, then flags duplicated directives and hands you a ranked trim list.

Your CLAUDE.md and everything it imports is re-sent on every turn. As it grows, it quietly eats context budget and you have no way to see where it went. Anthropic ships `/context` because "what's in my context" is opaque. This audits the files that feed it, offline, at $0, and it never edits anything.

```
$ python -m cca audit ~/.claude

estimated total tokens: 60757  (chars/4 heuristic)

Weight by file (estimated tokens, share of budget)
    4848     8%  [##--------------------------]  red-neo/SKILL.md (skill)
    3772     6%  [##--------------------------]  decision-doctrine.md (import)
    2814     5%  [#---------------------------]  portfolio-scout/SKILL.md (skill)
    ...
Duplicate directives: 2 group(s)
  [exact x2] Always write tests before shipping any change to production code.
           in: CLAUDE.md, doctrine-a.md
```

That is a real run against my own setup. Sixty thousand estimated tokens of standing instructions, and until I built this I had no idea.

## Quickstart (3 commands)

```bash
git clone https://github.com/bengodgart/claude-context-audit
cd claude-context-audit
python -m cca audit fixtures/claude_home
```

Then run it against your own: `python -m cca audit ~/.claude`. Python 3.9+ (standard library only, nothing to install).

## What it reports

- **Weight by file** - estimated tokens and share of the total budget for CLAUDE.md, each `@import`, and each `skills/*/SKILL.md`, heaviest first, as a text treemap.
- **Missing imports** - `@`-references that point at files that do not exist (a silent way instructions go stale).
- **Duplicate directives** - the same instruction (exact or near-identical) living in more than one file, so you are paying for it two or three times.
- **Trim list** - the highest-leverage cuts: heavy files to route to a satellite that loads on demand, and duplicate copies to collapse to one source of truth.

Add `--html report.html` or `--md report.md` for a shareable report. `--top N` controls how many items land in the trim list.

## About the token numbers

Counts are estimates using the widely-cited ~4-characters-per-token heuristic, so they run offline with zero dependencies and zero API calls. They are labeled estimates everywhere because a precise count is model-specific and needs the network. For ranking files by weight and spotting bloat, the estimate is more than close enough.

## Report-only, on purpose

It never edits your files. It tells you where the weight is and what to consider cutting; the decision, and the edit, stay yours.

## Tests

```bash
python -m unittest discover -s tests -v   # 10 tests, no dependencies
```

## Why I built it

I run a multi-file instruction system: a CLAUDE.md that imports several doctrine files, plus a few dozen skills. I kept trimming it by hand and guessing at what was heavy. Anthropic shipped `/context` because nobody can see what their memory files cost, and the generic "context visualizer" tools all ignore the one format that mattered to me: the `.claude/` tree itself. So I built the reader for it. The first run told me my own setup was 60k tokens. That was the whole point.

## License

MIT. See [LICENSE](LICENSE).
