"""Aggregate the tree + duplicates into an Audit with a ranked trim list."""

from __future__ import annotations

from dataclasses import dataclass, field

from .tree import Tree, Doc, resolve
from .duplicates import DuplicateGroup, find_duplicates


@dataclass
class TrimItem:
    label: str
    reason: str
    suggestion: str          # "cut" | "route to a satellite file" | "keep, but review"
    tokens: int


@dataclass
class Audit:
    tree: Tree
    duplicates: list[DuplicateGroup]
    trim: list[TrimItem] = field(default_factory=list)

    @property
    def total_tokens(self) -> int:
        return self.tree.total_tokens


def _build_trim_list(tree: Tree, duplicates: list[DuplicateGroup], heavy_n: int) -> list[TrimItem]:
    items: list[TrimItem] = []
    total = tree.total_tokens or 1

    # heaviest files get a "review / route" suggestion
    present = [d for d in tree.docs if d.exists]
    for doc in sorted(present, key=lambda d: d.tokens, reverse=True)[:heavy_n]:
        share = doc.tokens / total
        if share >= 0.25:
            reason = f"{doc.tokens} est. tokens, {share:.0%} of the whole budget"
            suggestion = "route to a satellite file loaded on demand"
        else:
            reason = f"{doc.tokens} est. tokens, {share:.0%} of the budget"
            suggestion = "keep, but review for trim"
        items.append(TrimItem(doc.label, reason, suggestion, doc.tokens))

    # duplicate directives get a "cut the copies" suggestion
    for grp in duplicates[:heavy_n]:
        where = ", ".join(sorted(grp.files))
        kind = "near-duplicate" if grp.near else "duplicate"
        reason = f"{kind} directive across {grp.count} places ({where})"
        items.append(
            TrimItem(
                label=(grp.occurrences[0].text[:70] + ("..." if len(grp.occurrences[0].text) > 70 else "")),
                reason=reason,
                suggestion="cut the copies, keep one source of truth",
                tokens=0,
            )
        )
    return items


def audit(target: str, heavy_n: int = 5) -> Audit:
    tree: Tree = resolve(target)
    duplicates = find_duplicates(tree.docs)
    result = Audit(tree=tree, duplicates=duplicates)
    result.trim = _build_trim_list(tree, duplicates, heavy_n)
    return result
