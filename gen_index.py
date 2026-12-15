#!/usr/bin/env python3
"""Write a minimal index.html into every directory (Pages has no autoindex)."""
import html
import sys
from pathlib import Path

root = Path(sys.argv[1])
for d in [root, *sorted(p for p in root.rglob("*") if p.is_dir())]:
    rel = "/" + d.relative_to(root).as_posix() if d != root else "/"
    rows = []
    if d != root:
        rows.append('<a href="../">../</a>')
    for e in sorted(d.iterdir(), key=lambda p: (not p.is_dir(), p.name)):
        if e.name == "index.html":
            continue
        name = e.name + ("/" if e.is_dir() else "")
        size = "" if e.is_dir() else f"  {e.stat().st_size}"
        rows.append(f'<a href="{html.escape(name)}">{html.escape(name)}</a>{size}')
    body = "\n".join(rows)
    (d / "index.html").write_text(
        f"<!DOCTYPE html>\n<html><head><meta charset=\"utf-8\">"
        f"<title>Index of {html.escape(rel)}</title></head>"
        f"<body><h1>Index of {html.escape(rel)}</h1><pre>\n{body}\n</pre></body></html>\n"
    )
