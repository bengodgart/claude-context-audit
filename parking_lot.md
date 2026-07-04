# Parking lot — claude-context-audit

Ideas that surfaced during the v1 build. NOT in v1 scope.

- **Semantic contradiction detection** - use an LLM to flag two directives that conflict (not just duplicate). v2; needs a key, off by default.
- **Precise token count** - call a real tokenizer / Anthropic count-tokens for exact numbers behind an opt-in flag; keep the offline estimate as default.
- **Web "drop your .claude folder" viewer** - for non-terminal users; same engine.
- **Skill-trigger-collision analysis** - overlaps with a separate portfolio idea (the skill-collision checker); keep it its own piece, do not merge.
- **Auto-trim mode** - suggest-then-apply edits with a diff and confirmation. Only ever suggest-first; writing to a user's CLAUDE.md is a data-safety-gated action.

Product-creep tripwire (doctrine T11): accounts, billing, or storing users' trees means it has become an app. Stop and park.
