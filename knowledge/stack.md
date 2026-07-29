---
type: Tech Stack
title: claude-context-audit stack
description: 'Frameworks, storage and services claude-context-audit runs on.'
runtime: 'Python 3.9 or newer'
framework: 'None. Standard library only.'
dependencies: 'None at runtime.'
build: 'setuptools. Installable, but it also runs straight from a clone.'
entry_point: 'cca, or python -m cca'
network: 'None. Fully offline, no API calls.'
tests: 'python -m unittest discover -s tests -v, 10 tests'
generated:
  by: claude-opus-5
  at: '2026-07-29T04:24:12+00:00'
status: stable
---

# Stack

* **Runtime**: Python 3.9 or newer.
* **Dependencies**: none. Standard library only, so there is nothing to install to run it.
* **Build backend**: setuptools, declared in `pyproject.toml`. The package is `cca`.
* **Entry point**: the `cca` console script, or `python -m cca` straight from a clone.
* **Network**: none. Fully offline, no API calls, $0 to run.
* **Tests**: `python -m unittest discover -s tests -v`, 10 tests, no dependencies.

## Repo layout

* `cca/` the package, with `cli.py` as the entry point.
* `fixtures/claude_home/` a sample `.claude` tree to run against.
* `examples/` committed sample reports.

## Notes

Reports can be written as HTML or Markdown with `--html report.html` or `--md report.md`.
`--top N` controls how many items land in the trim list.
