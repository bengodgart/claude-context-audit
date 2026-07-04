"""Resolve a .claude/ tree (or a single CLAUDE.md) into a list of Docs.

What counts toward the context budget, and what we collect:
- the CLAUDE.md itself
- one level of `@import` references inside it (e.g. `@decision-doctrine.md`),
  resolved relative to the CLAUDE.md's directory
- every `skills/*/SKILL.md` under the tree

Missing imports are recorded (not fatal) so the report can flag a broken link.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field

from .tokens import estimate_tokens

# `@path/to/file.md` at the start of a line (allowing leading whitespace).
IMPORT_RE = re.compile(r"^\s*@([^\s]+)\s*$")


@dataclass
class Doc:
    path: str
    kind: str            # "root" | "import" | "skill"
    text: str
    tokens: int
    exists: bool = True

    @property
    def label(self) -> str:
        base = os.path.basename(self.path)
        if base == "SKILL.md":
            # disambiguate: show the skill folder, e.g. "greeter/SKILL.md"
            parent = os.path.basename(os.path.dirname(self.path))
            return f"{parent}/SKILL.md" if parent else base
        return base or self.path


@dataclass
class Tree:
    root_path: str
    docs: list[Doc] = field(default_factory=list)
    missing_imports: list[str] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return sum(d.tokens for d in self.docs if d.exists)


def _read(path: str) -> str | None:
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return handle.read()
    except (OSError, UnicodeDecodeError):
        return None


def _make_doc(path: str, kind: str) -> Doc:
    text = _read(path)
    if text is None:
        return Doc(path=path, kind=kind, text="", tokens=0, exists=False)
    return Doc(path=path, kind=kind, text=text, tokens=estimate_tokens(text), exists=True)


def _find_root(target: str) -> str | None:
    """Return the CLAUDE.md path given a file or a directory."""
    if os.path.isfile(target):
        return target
    if os.path.isdir(target):
        candidate = os.path.join(target, "CLAUDE.md")
        if os.path.isfile(candidate):
            return candidate
    return None


def resolve(target: str) -> Tree:
    """Build a Tree from a CLAUDE.md file or a directory containing one."""
    root_path = _find_root(target)
    if root_path is None:
        raise FileNotFoundError(f"no CLAUDE.md found at {target}")

    base_dir = os.path.dirname(os.path.abspath(root_path))
    tree = Tree(root_path=root_path)

    root_doc = _make_doc(root_path, "root")
    tree.docs.append(root_doc)

    # one level of @imports, resolved relative to the CLAUDE.md directory
    for line in root_doc.text.splitlines():
        match = IMPORT_RE.match(line)
        if not match:
            continue
        rel = match.group(1)
        import_path = os.path.normpath(os.path.join(base_dir, rel))
        doc = _make_doc(import_path, "import")
        tree.docs.append(doc)
        if not doc.exists:
            tree.missing_imports.append(rel)

    # skills/*/SKILL.md under the tree's directory
    skills_dir = os.path.join(base_dir, "skills")
    if os.path.isdir(skills_dir):
        for entry in sorted(os.listdir(skills_dir)):
            skill_md = os.path.join(skills_dir, entry, "SKILL.md")
            if os.path.isfile(skill_md):
                tree.docs.append(_make_doc(skill_md, "skill"))

    return tree
