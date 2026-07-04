"""Render an Audit to text, Markdown, or self-contained dark HTML."""

from __future__ import annotations

import html

from .audit import Audit

BAR_WIDTH = 28


def _bar(share: float) -> str:
    filled = int(round(share * BAR_WIDTH))
    return "#" * filled + "-" * (BAR_WIDTH - filled)


def render_text(audit: Audit) -> str:
    tree = audit.tree
    total = tree.total_tokens or 1
    lines: list[str] = []
    lines.append("Claude context audit")
    lines.append(f"root: {tree.root_path}")
    lines.append(f"estimated total tokens: {total}  (chars/4 heuristic)")
    lines.append("")

    lines.append("Weight by file (estimated tokens, share of budget)")
    present = [d for d in tree.docs if d.exists]
    for doc in sorted(present, key=lambda d: d.tokens, reverse=True):
        share = doc.tokens / total
        lines.append(f"  {doc.tokens:>7}  {share:>5.0%}  [{_bar(share)}]  {doc.label} ({doc.kind})")
    lines.append("")

    if tree.missing_imports:
        lines.append("Missing imports (referenced but not found):")
        for rel in tree.missing_imports:
            lines.append(f"  - {rel}")
        lines.append("")

    dups = audit.duplicates
    lines.append(f"Duplicate directives: {len(dups)} group(s)")
    for grp in dups[:10]:
        kind = "near" if grp.near else "exact"
        where = ", ".join(sorted(grp.files))
        snippet = grp.occurrences[0].text
        snippet = snippet if len(snippet) <= 80 else snippet[:77] + "..."
        lines.append(f"  [{kind} x{grp.count}] {snippet}")
        lines.append(f"           in: {where}")
    lines.append("")

    lines.append("Trim list (highest-leverage first)")
    for item in audit.trim:
        lines.append(f"  - {item.label}")
        lines.append(f"      {item.reason}")
        lines.append(f"      suggestion: {item.suggestion}")
    return "\n".join(lines)


def render_markdown(audit: Audit) -> str:
    tree = audit.tree
    total = tree.total_tokens or 1
    md: list[str] = []
    md.append("# Claude context audit")
    md.append("")
    md.append(f"**Root:** `{tree.root_path}`  ")
    md.append(f"**Estimated total tokens:** {total} (chars/4 heuristic)")
    md.append("")
    md.append("## Weight by file")
    md.append("")
    md.append("| Tokens (est.) | Share | File | Kind |")
    md.append("|---|---|---|---|")
    for doc in sorted((d for d in tree.docs if d.exists), key=lambda d: d.tokens, reverse=True):
        md.append(f"| {doc.tokens} | {doc.tokens/total:.0%} | {doc.label} | {doc.kind} |")
    md.append("")
    if tree.missing_imports:
        md.append("## Missing imports")
        md.append("")
        for rel in tree.missing_imports:
            md.append(f"- `{rel}`")
        md.append("")
    md.append(f"## Duplicate directives ({len(audit.duplicates)})")
    md.append("")
    for grp in audit.duplicates[:10]:
        kind = "near" if grp.near else "exact"
        where = ", ".join(sorted(grp.files))
        snippet = grp.occurrences[0].text
        md.append(f"- **[{kind} x{grp.count}]** {snippet}  \n  in: {where}")
    md.append("")
    md.append("## Trim list")
    md.append("")
    for item in audit.trim:
        md.append(f"- **{item.label}** - {item.reason}  \n  suggestion: {item.suggestion}")
    return "\n".join(md)


def render_html(audit: Audit) -> str:
    tree = audit.tree
    total = tree.total_tokens or 1

    file_rows = ""
    for doc in sorted((d for d in tree.docs if d.exists), key=lambda d: d.tokens, reverse=True):
        share = doc.tokens / total
        pct = f"{share:.0%}"
        file_rows += (
            f"<tr><td class='num'>{doc.tokens}</td>"
            f"<td class='barcell'><div class='bar'><div class='fill' style='width:{share*100:.1f}%'></div></div><span class='pct'>{pct}</span></td>"
            f"<td>{html.escape(doc.label)}</td><td class='kind'>{doc.kind}</td></tr>"
        )

    missing_html = ""
    if tree.missing_imports:
        items = "".join(f"<li><code>{html.escape(r)}</code></li>" for r in tree.missing_imports)
        missing_html = f"<h2>Missing imports</h2><ul class='missing'>{items}</ul>"

    dup_html = ""
    for grp in audit.duplicates[:12]:
        kind = "near" if grp.near else "exact"
        where = html.escape(", ".join(sorted(grp.files)))
        snippet = html.escape(grp.occurrences[0].text[:120])
        dup_html += (
            f"<div class='dup'><span class='tag'>{kind} &times;{grp.count}</span> {snippet}"
            f"<div class='where'>in: {where}</div></div>"
        )
    if not dup_html:
        dup_html = "<p class='sub'>No duplicate directives found.</p>"

    trim_html = ""
    for item in audit.trim:
        trim_html += (
            f"<div class='trim'><div class='tl'>{html.escape(item.label)}</div>"
            f"<div class='tr'>{html.escape(item.reason)}</div>"
            f"<div class='ts'>suggestion: {html.escape(item.suggestion)}</div></div>"
        )

    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Claude context audit</title>
<style>
  body{{margin:0;background:#0f172a;color:#e2e8f0;font-family:-apple-system,Segoe UI,Roboto,sans-serif;line-height:1.6;}}
  .wrap{{max-width:820px;margin:0 auto;padding:32px 20px 64px;}}
  h1{{font-size:1.6rem;margin:0 0 2px;}}
  h2{{font-size:1.15rem;border-bottom:1px solid #334155;padding-bottom:.3em;margin:1.8em 0 .6em;color:#fff;}}
  .sub{{color:#94a3b8;font-size:.9rem;}}
  table{{width:100%;border-collapse:collapse;margin:8px 0;font-size:.9rem;}}
  td{{padding:6px 10px;border-bottom:1px solid #334155;vertical-align:middle;}}
  td.num{{text-align:right;font-variant-numeric:tabular-nums;color:#e2e8f0;white-space:nowrap;}}
  td.kind{{color:#94a3b8;font-size:.82rem;}}
  .barcell{{width:44%;}}
  .bar{{display:inline-block;width:calc(100% - 44px);height:12px;background:#243349;border-radius:6px;overflow:hidden;vertical-align:middle;}}
  .fill{{height:100%;background:#38bdf8;}}
  .pct{{margin-left:8px;color:#94a3b8;font-size:.8rem;}}
  .dup{{background:#1e293b;border:1px solid #334155;border-left:3px solid #f59e0b;border-radius:8px;padding:8px 12px;margin:8px 0;font-size:.9rem;}}
  .dup .tag{{display:inline-block;background:rgba(245,158,11,.15);color:#f59e0b;border-radius:12px;padding:1px 8px;font-size:.72rem;font-weight:700;margin-right:6px;}}
  .dup .where{{color:#94a3b8;font-size:.78rem;margin-top:2px;}}
  .trim{{background:#1e293b;border:1px solid #334155;border-left:3px solid #22c55e;border-radius:8px;padding:8px 12px;margin:8px 0;}}
  .trim .tl{{font-weight:600;color:#fff;font-size:.92rem;}}
  .trim .tr{{color:#cbd5e1;font-size:.85rem;}}
  .trim .ts{{color:#38bdf8;font-size:.82rem;margin-top:2px;}}
  ul.missing li{{color:#ef4444;}}
  code{{background:#243349;padding:1px 6px;border-radius:5px;font-size:.85em;color:#cbd5e1;}}
</style></head><body><div class="wrap">
<h1>Claude context audit</h1>
<p class="sub">root <code>{html.escape(tree.root_path)}</code></p>
<p class="sub">estimated total: <strong>{total}</strong> tokens (chars/4 heuristic)</p>
<h2>Weight by file</h2>
<table>{file_rows}</table>
{missing_html}
<h2>Duplicate directives</h2>
{dup_html}
<h2>Trim list</h2>
{trim_html}
<p class="sub" style="margin-top:28px">Generated by claude-context-audit. Estimates only, report-only, nothing was edited.</p>
</div></body></html>"""
