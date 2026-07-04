"""Command-line interface for claude-context-audit.

Usage:
    python -m cca audit <path-to-CLAUDE.md-or-.claude-dir> [options]

Options:
    --top N        how many heaviest files / duplicate groups to put in the trim list (default 5)
    --html PATH    also write a self-contained HTML report
    --md PATH      also write a Markdown report
    --quiet        suppress the text report on stdout

Exit code 0 on success, 2 on a usage/IO error. This is an audit, not a gate, so
it does not fail on "too big" - it reports and lets you decide.
"""

from __future__ import annotations

import argparse
import os
import sys

from .audit import audit as run_audit
from . import report as report_mod


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cca",
        description="Audit a .claude/ tree for context-budget weight (offline, report-only).",
    )
    sub = parser.add_subparsers(dest="command")
    a = sub.add_parser("audit", help="audit a CLAUDE.md or a directory containing one")
    a.add_argument("target", help="path to CLAUDE.md or a directory that contains it")
    a.add_argument("--top", type=int, default=5, help="items in the trim list (default 5)")
    a.add_argument("--html", default=None, help="write an HTML report to this path")
    a.add_argument("--md", default=None, help="write a Markdown report to this path")
    a.add_argument("--quiet", action="store_true", help="suppress stdout text report")
    return parser


def _ensure_parent(path: str) -> None:
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def run(args) -> int:
    try:
        result = run_audit(args.target, heavy_n=args.top)
    except FileNotFoundError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if not args.quiet:
        print(report_mod.render_text(result))
    if args.html:
        _ensure_parent(args.html)
        with open(args.html, "w", encoding="utf-8") as handle:
            handle.write(report_mod.render_html(result))
        if not args.quiet:
            print(f"\nwrote HTML report: {args.html}")
    if args.md:
        _ensure_parent(args.md)
        with open(args.md, "w", encoding="utf-8") as handle:
            handle.write(report_mod.render_markdown(result))
        if not args.quiet:
            print(f"wrote Markdown report: {args.md}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "audit":
        return run(args)
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
