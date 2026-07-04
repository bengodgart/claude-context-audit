"""Find duplicate and near-duplicate directive lines across the tree.

Why: the same instruction pasted into CLAUDE.md and two imported doctrine files
is paid for on every turn, three times over. Surfacing repeats is the fastest
win in a context-budget audit.

Approach (fast, bounded, no external deps):
- Normalize each line (lowercase, strip markdown markers and punctuation).
- Consider only directive-like lines (>= MIN_WORDS words); skip headings and
  short fragments.
- Exact duplicates: group by normalized text; report groups seen 2+ times.
- Near duplicates: bucket lines by a signature of their longest words, then
  compare within a bucket with difflib. Bucketing keeps this well under O(n^2).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher

MIN_WORDS = 6
NEAR_RATIO = 0.85

_PUNCT_RE = re.compile(r"[^\w\s]")
_WS_RE = re.compile(r"\s+")
_MARKER_RE = re.compile(r"^\s*([-*+>#]+|\d+\.)\s*")


def normalize(line: str) -> str:
    line = _MARKER_RE.sub("", line)
    line = _PUNCT_RE.sub(" ", line.lower())
    line = _WS_RE.sub(" ", line).strip()
    return line


def _is_directive(norm: str) -> bool:
    return len(norm.split()) >= MIN_WORDS


@dataclass
class Occurrence:
    file_label: str
    line_no: int
    text: str


@dataclass
class DuplicateGroup:
    normalized: str
    occurrences: list[Occurrence] = field(default_factory=list)
    near: bool = False

    @property
    def count(self) -> int:
        return len(self.occurrences)

    @property
    def files(self) -> set[str]:
        return {o.file_label for o in self.occurrences}


def _signature(norm: str) -> tuple[str, ...]:
    words = sorted(set(norm.split()), key=len, reverse=True)
    return tuple(sorted(words[:3]))


def find_duplicates(docs) -> list[DuplicateGroup]:
    """docs: iterable of objects with .label and .text. Returns duplicate groups,
    most-repeated first, exact groups before near groups."""
    exact: dict[str, DuplicateGroup] = {}
    all_lines: list[tuple[str, Occurrence]] = []  # (normalized, occurrence)

    for doc in docs:
        if not getattr(doc, "exists", True):
            continue
        for i, raw in enumerate(doc.text.splitlines(), start=1):
            norm = normalize(raw)
            if not _is_directive(norm):
                continue
            occ = Occurrence(file_label=doc.label, line_no=i, text=raw.strip())
            all_lines.append((norm, occ))
            grp = exact.setdefault(norm, DuplicateGroup(normalized=norm))
            grp.occurrences.append(occ)

    exact_groups = [g for g in exact.values() if g.count > 1]
    exact_norms = {g.normalized for g in exact_groups}

    # near-duplicate pass, bucketed by longest-word signature
    buckets: dict[tuple[str, ...], list[tuple[str, Occurrence]]] = {}
    for norm, occ in all_lines:
        buckets.setdefault(_signature(norm), []).append((norm, occ))

    near_groups: list[DuplicateGroup] = []
    seen_pairs: set[frozenset[str]] = set()
    for items in buckets.values():
        if len(items) < 2:
            continue
        for a in range(len(items)):
            norm_a, occ_a = items[a]
            if norm_a in exact_norms:
                continue
            for b in range(a + 1, len(items)):
                norm_b, occ_b = items[b]
                if norm_a == norm_b or norm_b in exact_norms:
                    continue
                key = frozenset((norm_a, norm_b))
                if key in seen_pairs:
                    continue
                if SequenceMatcher(None, norm_a, norm_b).ratio() >= NEAR_RATIO:
                    seen_pairs.add(key)
                    near_groups.append(
                        DuplicateGroup(
                            normalized=norm_a,
                            occurrences=[occ_a, occ_b],
                            near=True,
                        )
                    )

    exact_groups.sort(key=lambda g: g.count, reverse=True)
    return exact_groups + near_groups
