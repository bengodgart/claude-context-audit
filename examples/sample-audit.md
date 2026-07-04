# Claude context audit

**Root:** `fixtures/claude_home\CLAUDE.md`  
**Estimated total tokens:** 333 (chars/4 heuristic)

## Weight by file

| Tokens (est.) | Share | File | Kind |
|---|---|---|---|
| 160 | 48% | doctrine-a.md | import |
| 53 | 16% | CLAUDE.md | root |
| 42 | 13% | doctrine-b.md | import |
| 42 | 13% | summarizer/SKILL.md | skill |
| 36 | 11% | greeter/SKILL.md | skill |

## Missing imports

- `missing-file.md`

## Duplicate directives (2)

- **[exact x2]** Always write tests before shipping any change to production code.  
  in: CLAUDE.md, doctrine-a.md
- **[exact x2]** Prefer small, focused commits over large sweeping ones whenever possible.  
  in: CLAUDE.md, doctrine-b.md

## Trim list

- **doctrine-a.md** - 160 est. tokens, 48% of the whole budget  
  suggestion: route to a satellite file loaded on demand
- **CLAUDE.md** - 53 est. tokens, 16% of the budget  
  suggestion: keep, but review for trim
- **doctrine-b.md** - 42 est. tokens, 13% of the budget  
  suggestion: keep, but review for trim
- **summarizer/SKILL.md** - 42 est. tokens, 13% of the budget  
  suggestion: keep, but review for trim
- **greeter/SKILL.md** - 36 est. tokens, 11% of the budget  
  suggestion: keep, but review for trim
- **Always write tests before shipping any change to production code.** - duplicate directive across 2 places (CLAUDE.md, doctrine-a.md)  
  suggestion: cut the copies, keep one source of truth
- **Prefer small, focused commits over large sweeping ones whenever possib...** - duplicate directive across 2 places (CLAUDE.md, doctrine-b.md)  
  suggestion: cut the copies, keep one source of truth