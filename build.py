#!/usr/bin/env python3
"""Build posts/*.html and the list in writing.html from content/posts/*.md.

Usage:  python3 build.py        (no dependencies, standard library only)
"""
import html, re, sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "content" / "posts"
OUT = ROOT / "posts"
WRITING = ROOT / "writing.html"
START, END = "<!-- POSTS:START -->", "<!-- POSTS:END -->"

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} — Rahul Jaikrishna</title>
  <meta name="description" content="{summary}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;1,6..72,400&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../style.css">
  <script src="../script.js"></script>
  <script>window.MathJax = {{ tex: {{ inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']] }}, options: {{ skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }} }};</script>
  <script defer src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-chtml.js"></script>
  <script data-goatcounter="https://rahuljk.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</head>
<body>
  <header>
    <div class="wrap">
      <a class="brand" href="../index.html">Rahul Jaikrishna</a>
      <nav>
        <a href="../index.html">About</a>
        <a href="../work.html">Work</a>
        <a href="../projects.html">Projects</a>
        <a href="../writing.html" aria-current="page">Writing</a>
        <button id="theme" type="button"></button>
      </nav>
    </div>
  </header>

  <main class="wrap">
    <article>
      <h1>{title}</h1>
      <span class="date">{datelabel}</span>

{body}

      <a class="back" href="../writing.html">← All writing</a>
    </article>
  </main>

  <footer>
    <div class="wrap">
      <span>© 2026 Rahul Jaikrishna</span>
      <span><a href="https://github.com/Tensorflow-Ranger">GitHub</a> · <a href="mailto:rahul.jaikrishna@gmail.com">Email</a></span>
    </div>
  </footer>
</body>
</html>
"""

def esc(s): return html.escape(s, quote=False)

def attr(s): return esc(s).replace('"', "&quot;")

def inline(text):
    codes = []
    def stash(m):
        codes.append(m.group(1)); return f"\0{len(codes)-1}\0"
    text = re.sub(r"`([^`]+)`", stash, text)
    math = []
    def stash_math(m):
        math.append(m.group(0)); return f"\0M{len(math)-1}\0"
    text = re.sub(r"\\\(.*?\\\)|\$(?!\$)[^$]+\$", stash_math, text)
    text = esc(text)
    text = re.sub(r"!\[([^\]]*)\]\(([^)\s]+)\)", r'<img src="\2" alt="\1">', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(r"(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])", r"<em>\1</em>", text)
    text = re.sub(r"\0(\d+)\0", lambda m: f"<code>{esc(codes[int(m.group(1))])}</code>", text)
    return re.sub(r"\0M(\d+)\0", lambda m: math[int(m.group(1))], text)

def split_table_row(line):
    line = line.strip().strip("|")
    return [cell.strip() for cell in line.split("|")]

def markdown(md):
    """Returns list of HTML blocks. First plain paragraph gets class="lede"."""
    lines, blocks, i, lede_done = md.strip("\n").split("\n"), [], 0, False
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1; continue
        if ln.strip() == r"\[":
            buf = []; i += 1
            while i < len(lines) and lines[i].strip() != r"\]":
                buf.append(lines[i]); i += 1
            i += 1
            blocks.append(f'<div class="math-display">\\[{esc(chr(10).join(buf))}\\]</div>'); continue
        if "|" in ln and i + 1 < len(lines) and re.fullmatch(r"\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*", lines[i + 1]):
            headers = split_table_row(ln)
            alignments = ["right" if cell.endswith(":") else "left" for cell in split_table_row(lines[i + 1])]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i] and lines[i].strip():
                rows.append(split_table_row(lines[i])); i += 1
            def cells(items, tag):
                return "".join(f'<{tag} style="text-align:{alignments[j] if j < len(alignments) else "left"}">{inline(cell)}</{tag}>' for j, cell in enumerate(items))
            thead = f"<thead><tr>{cells(headers, 'th')}</tr></thead>"
            tbody = "<tbody>" + "".join(f"<tr>{cells(row, 'td')}</tr>" for row in rows) + "</tbody>"
            blocks.append(f'<div class="table-wrap"><table>{thead}{tbody}</table></div>'); continue
        if ln.startswith("```"):
            buf = []; i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(lines[i]); i += 1
            i += 1
            blocks.append(f"<pre><code>{esc(chr(10).join(buf))}</code></pre>"); continue
        m = re.match(r"(#{1,6})\s+(.*)", ln)
        if m:
            lvl = max(2, len(m.group(1)))  # page h1 is the title
            blocks.append(f"<h{lvl}>{inline(m.group(2))}</h{lvl}>"); i += 1; continue
        if re.fullmatch(r"(-{3,}|\*{3,})", ln.strip()):
            blocks.append("<hr>"); i += 1; continue
        if ln.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"):
                buf.append(lines[i].lstrip(">").strip()); i += 1
            blocks.append(f"<blockquote>{inline(' '.join(buf))}</blockquote>"); continue
        m = re.match(r"(\s*)([-*]|\d+\.)\s+", ln)
        if m:
            tag = "ol" if m.group(2)[0].isdigit() else "ul"
            items = []
            while i < len(lines) and re.match(r"\s*([-*]|\d+\.)\s+", lines[i]):
                items.append(re.sub(r"^\s*([-*]|\d+\.)\s+", "", lines[i])); i += 1
            lis = "".join(f"<li>{inline(x)}</li>" for x in items)
            blocks.append(f"<{tag}>{lis}</{tag}>"); continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,6}\s|>|```|\s*([-*]|\d+\.)\s)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        cls = "" if lede_done else ' class="lede"'
        lede_done = True
        blocks.append(f"<p{cls}>{inline(' '.join(buf))}</p>")
    return blocks

def parse(path):
    raw = path.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n?(.*)", raw, re.S)
    if not m:
        sys.exit(f"{path.name}: missing frontmatter (--- ... --- block at top)")
    meta = {}
    for line in m.group(1).split("\n"):
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip().lower()] = v.strip().strip('"')
    for req in ("title", "date", "summary"):
        if not meta.get(req):
            sys.exit(f"{path.name}: frontmatter is missing '{req}'")
    try:
        meta["_date"] = date.fromisoformat(meta["date"])
    except ValueError:
        sys.exit(f"{path.name}: date must look like 2026-11-30")
    meta["_tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    meta["_draft"] = meta.get("draft", "").lower() in ("true", "yes")
    meta["_slug"] = path.stem
    meta["_body"] = m.group(2)
    return meta

def main():
    posts = [parse(p) for p in sorted(SRC.glob("*.md"))]
    posts = [p for p in posts if p.get("published", "true").lower() not in ("false", "no")]
    posts.sort(key=lambda p: p["_date"], reverse=True)
    OUT.mkdir(exist_ok=True)
    keep = set()
    for p in posts:
        d = p["_date"]
        label = d.strftime("%B %Y") + (" · Draft" if p["_draft"] else "")
        body = "\n\n".join("      " + b for b in markdown(p["_body"]))
        (OUT / f"{p['_slug']}.html").write_text(PAGE.format(
            title=esc(p["title"]), summary=attr(p["summary"]), datelabel=label, body=body),
            encoding="utf-8")
        keep.add(f"{p['_slug']}.html")
    for f in OUT.glob("*.html"):  # remove pages whose source was deleted/unpublished
        if f.name not in keep:
            f.unlink(); print("removed", f.name)

    parts, year = [], None
    for p in posts:
        if p["_date"].year != year:
            year = p["_date"].year
            parts.append(f'    <h2 class="label">{year}</h2>')
        tags = "".join(f"<span>{esc(t)}</span>" for t in p["_tags"])
        tagdiv = f'\n        <div class="tags">{tags}</div>' if tags else ""
        parts.append(f"""    <div class="item">
      <div class="meta">{p["_date"].strftime("%b %Y")}</div>
      <div>
        <h3><a href="posts/{p["_slug"]}.html">{esc(p["title"])}</a></h3>
        <p>{esc(p["summary"])}</p>{tagdiv}
      </div>
    </div>""")
    w = WRITING.read_text(encoding="utf-8")
    if START not in w or END not in w:
        sys.exit("writing.html is missing the POSTS:START / POSTS:END markers")
    pre, rest = w.split(START, 1)
    _, post = rest.split(END, 1)
    WRITING.write_text(f"{pre}{START}\n" + "\n".join(parts) + f"\n    {END}{post}", encoding="utf-8")
    print(f"Built {len(posts)} post(s).")

main()
