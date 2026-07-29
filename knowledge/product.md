---
type: Product
title: claude-context-audit
description: 'Point it at a .claude directory and it estimates the token weight of CLAUDE.md, every @import it pulls in, and every skill, then flags duplicated directives and hands you a ranked trim list. Offline, report only, never edits anything.'
domain: AI & LLM Tooling
users: 'Claude Code users running a multi-file instruction system who cannot see what their standing instructions cost.'
lifecycle: 'shipped. Published on GitHub as a CLI; there is no hosted version.'
pricing: 'Free. MIT licensed, no API calls and no cost to run.'
generated:
  by: claude-opus-5
  at: '2026-07-29T04:31:42+00:00'
status: stable
resource: https://github.com/bengodgart/claude-context-audit.git
---

# claude-context-audit

Point it at a `.claude` directory and it estimates the token weight of `CLAUDE.md`, every
`@import` it pulls in, and every skill, then flags duplicated directives and hands you a
ranked trim list. Offline, report only, never edits anything.

## Who it is for

Claude Code users running a multi-file instruction system who cannot see what their standing
instructions cost.

## What problem it solves

Your `CLAUDE.md` and everything it imports is re-sent on every turn. As it grows it quietly
eats context budget with no way to see where the budget went. Anthropic ships `/context`
because what is in my context is opaque; this audits the files that feed it.

It reports weight by file as a text treemap, missing imports where an `@`-reference points at
a file that does not exist, duplicate directives living in more than one file, and a trim
list of the highest-leverage cuts.

The first run against the author's own setup reported roughly 60,000 estimated tokens of
standing instructions.

## About the numbers

Counts are estimates using the widely cited four-characters-per-token heuristic, so the tool
runs offline with zero dependencies and zero API calls. They are labelled estimates
everywhere, because a precise count is model specific and needs the network. For ranking
files by weight and spotting bloat, the estimate is close enough.

## Report only, on purpose

It never edits your files. It says where the weight is and what to consider cutting; the
decision and the edit stay yours.

## Current state

Shipped and public on GitHub. Version 0.1.0.
