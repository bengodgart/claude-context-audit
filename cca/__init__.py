"""claude-context-audit (cca): audit a .claude/ tree for context-budget weight.

Reports estimated token weight per file and import, near-duplicate directives,
and a ranked trim list. Deterministic, stdlib-only, offline, report-only (it
never edits your files). See README.md.
"""

__version__ = "0.1.0"
