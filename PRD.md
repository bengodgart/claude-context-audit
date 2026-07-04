# PRD — claude-context-audit (cca)

**One-liner (from brief 02):** A free open-source tool that audits a `.claude/` directory (CLAUDE.md plus its imports and skills) for token weight, duplicate directives, and stale or contradictory instructions, then hands back a treemap and a trim list, for any Claude Code power user whose memory files are silently eating context budget every turn.

**Usefulness (from brief 02):** CLAUDE.md and its imports are re-sent every turn; there is no tool to measure or trim them. Anthropic ships `/context` because "what's in my context" is opaque. A builder points this at a directory and gets, with zero setup or API spend, a per-file token treemap, duplicate flags, and a ranked trim list.

## v1 scope (capped)

1. Resolve a `.claude/` tree: CLAUDE.md + one level of `@import`s + `skills/*/SKILL.md`.
2. Token weight per file and import, as a sorted text treemap (heaviest first).
3. Duplicate-directive flag: exact and near-identical instruction lines across more than one file.
4. A trim list: heaviest files (route-to-satellite) + duplicate copies (collapse to one), highest-leverage first.
5. Text report always; `--html` and `--md` optional. README opens with a real result number.

## Non-goals (NOT v1 - expansion paths, parked)

- Auto-editing the user's files. Report only. This respects the data-safety line.
- Accounts, a hosted service, multi-tenant anything.
- LLM-powered semantic contradiction detection (v2).
- Skill-trigger-collision analysis (that is a separate piece; do not bolt it on).
- A precise model-specific token count over the network (v2; v1 is an offline estimate).

## Demo path (stranger sees value in under 2 minutes)

Clone -> `python -m cca audit fixtures/claude_home` -> see the weight treemap, the missing import, two duplicate groups, and a trim list. Then `python -m cca audit ~/.claude` audits their own real setup instantly, at $0.

## Done when

- Audits a real `.claude/` tree and prints the treemap + trim list in under 2 minutes on a fresh clone.
- Token totals match a hand-checked count on one file (paste the check).
- README opens with a real result number; no em-dashes in user-facing copy.
- Public repo, MIT-licensed, offline, report-only; smoke tests pass.
