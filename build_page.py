#!/usr/bin/env python3
"""Run from the top of your repo:  python build_page.py
Writes experiment.html, a page of your images, CSV tables and notes.
Open it by double-clicking. Nothing gets uploaded anywhere."""
import csv, html, os, re
from pathlib import Path
from urllib.parse import quote

TITLE = "Experiment data"
IMAGES = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
NOTES = {".txt", ".md"}
ROOT = Path(".")

def natural(p):  # so img2 sorts before img10
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", p.as_posix())]

files = []
for folder, dirs, names in os.walk(ROOT):
    dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "images_quick")]
    files += [Path(folder) / n for n in names if not n.startswith(".")]
files.sort(key=natural)
esc = html.escape

groups = {}
for f in files:
    if f.suffix.lower() in IMAGES:
        groups.setdefault(f.parent.as_posix(), []).append(f)

body = []
for folder, imgs in groups.items():
    name = "Images" if folder == "." else folder
    body.append(f"<h2>{esc(name)} <small>{len(imgs)} images</small></h2><div class=grid>")
    for f in imgs:
        src = quote(f.as_posix())
        body.append(f'<figure><a href="{src}" target="_blank"><img src="{src}" loading="lazy" '
                    f'alt="{esc(f.name)}"></a><figcaption>{esc(f.name)}</figcaption></figure>')
    body.append("</div>")

for f in files:
    ext = f.suffix.lower()
    if ext == ".csv":
        rows = list(csv.reader(f.open(newline="", encoding="utf-8-sig", errors="replace")))
        if not rows:
            continue
        head = "".join(f"<th>{esc(c)}</th>" for c in rows[0])
        data = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows[1:])
        body.append(f"<h2>{esc(f.as_posix())} <small>{len(rows)-1} rows</small></h2>"
                    f"<div class=table><table><tr>{head}</tr>{data}</table></div>")
    elif ext in NOTES and f.name.lower() != "readme.md" and not f.name.startswith("last_hash"):
        text = f.read_text(encoding="utf-8", errors="replace")
        body.append(f"<h2>{esc(f.as_posix())}</h2><pre>{esc(text)}</pre>")

CSS = """
:root{color-scheme:light;--bg:#f3f5f8;--card:#fff;--ink:#14202e;--muted:#566579;--line:#d5dce6}
@media(prefers-color-scheme:dark){:root{color-scheme:dark;--bg:#0f1621;--card:#18222f;--ink:#e6ecf3;--muted:#9aa9bc;--line:#2c3a4c}}
body{margin:0 auto;max-width:1100px;padding:24px;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
h1{font-size:2.2rem;margin:0}h2{margin:40px 0 12px;border-bottom:2px solid var(--line)}
small{color:var(--muted);font-weight:400;font-size:.9rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}
figure{margin:0;background:var(--card);border:1px solid var(--line)}
img{width:100%;height:180px;object-fit:contain;background:#000;display:block}
figcaption{padding:6px 8px;font-size:.85rem;overflow-wrap:anywhere}
.table{overflow:auto;max-height:480px;background:var(--card)}table{border-collapse:collapse;width:100%}
th,td{border:1px solid var(--line);padding:4px 10px;text-align:left}th{position:sticky;top:0;background:var(--card)}
pre{white-space:pre-wrap;background:var(--card);padding:12px}
"""
total = sum(map(len, groups.values()))
Path("experiment.html").write_text(
    f'<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
    f"<title>{TITLE}</title><style>{CSS}</style><h1>{TITLE}</h1><small>{total} images</small>"
    + ("".join(body) or "<p>No images, CSVs or notes found. Run this from the top of your repo.</p>"),
    encoding="utf-8")
print(f"Wrote experiment.html with {total} images")
