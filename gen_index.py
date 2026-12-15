#!/usr/bin/env python3
"""Write nginx autoindex-style index.html into every directory (Pages has no autoindex)."""
import sys
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote

NAME_LEN = 50
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def entry(e: Path) -> str:
    is_dir = e.is_dir()
    name = e.name + ("/" if is_dir else "")
    shown = name if len(name) <= NAME_LEN else name[: NAME_LEN - 3]
    pad = " " * (NAME_LEN - len(name)) if len(name) < NAME_LEN else ""
    tail = escape(shown, quote=False) + ("..&gt;" if len(name) > NAME_LEN else "")
    st = e.stat()
    t = datetime.fromtimestamp(st.st_mtime, timezone.utc)
    date = f"{t.day:02d}-{MONTHS[t.month - 1]}-{t.year} {t:%H:%M}"
    size = "-" if is_dir else str(st.st_size)
    return f'<a href="{quote(name)}">{tail}</a>{pad} {date} {size:>20}\n'


def render(d: Path, root: Path) -> str:
    path = "/" + (d.relative_to(root).as_posix() + "/" if d != root else "")
    items = [
        p for p in d.iterdir()
        if not p.name.startswith(".") and not (p.name == "index.html" and p.parent == d)
    ]
    items.sort(key=lambda p: (not p.is_dir(), p.name.encode()))
    title = escape(path, quote=False)
    out = (
        f"<html>\n<head><title>Index of {title}</title></head>\n<body>\n"
        f'<h1>Index of {title}</h1><hr><pre><a href="../">../</a>\n'
    )
    out += "".join(entry(p) for p in items)
    return out + "</pre><hr></body>\n</html>\n"


root = Path(sys.argv[1])
for d in [root, *(p for p in root.rglob("*") if p.is_dir())]:
    (d / "index.html").write_text(render(d, root), encoding="utf-8")
