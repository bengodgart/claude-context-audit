"""Offline token estimation.

A precise count needs a tokenizer tied to a specific model (and Anthropic's
count-tokens endpoint needs the network). For a $0, offline audit we use the
widely-cited ~4-characters-per-token heuristic for English text, which is close
enough to rank files by weight and spot bloat. Every number is labeled an
estimate so nobody mistakes it for an exact billing figure.
"""

from __future__ import annotations

CHARS_PER_TOKEN = 4.0


def estimate_tokens(text: str) -> int:
    """Estimate token count for a string using the chars/4 heuristic."""
    if not text:
        return 0
    return max(1, round(len(text) / CHARS_PER_TOKEN))
