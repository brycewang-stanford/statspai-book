"""Post-render hook: the book as a PDF and an EPUB, in English and in Chinese.

The downloads are made from the rendered site, not from the sources, so that
they carry exactly the numbers and figures of the online edition: the cached
results in _freeze/ are those of the HTML format, and rendering another format
with Quarto would run every chapter again.

For each edition the pages are joined, in the order of the book, into one
document in <site>/downloads/. Interactive figures are replaced by a line that
links to them online, folded solutions are opened, and every link and anchor
is made to point inside the document. Chrome prints the document to PDF (page
numbers, a bookmark for every heading); pandoc turns it into an EPUB. The
joined document is removed afterwards. The site links the four files from the
preface (index.qmd and zh/index.qmd), and tools/links.py checks that they
exist.

Run by Quarto via `project: post-render`, on full renders only, before
tools/links.py; as a hook it makes the files only when BOOK_DOWNLOADS=1 and
otherwise keeps the published ones (see main()). After a full render
`python tools/downloads.py [en|zh]` makes them. Needs Chrome or Chromium (set CHROME to its path if it is not in a
usual place) and, for the Chinese edition, a font with Chinese characters.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

import yaml
from bs4 import BeautifulSoup, Tag

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://brycewang-stanford.github.io/statspai-book/"
NAME = "causal-inference-with-ai-agents"

EDITIONS = {
    "en": {
        "lang": "en",
        "file": NAME,
        "cover": "cover/cover.png",
        "title": "Causal Inference with AI Agents",
        "subtitle": "Empirical Analysis in Python with StatsPAI",
        "authors": "Bryce Wang and Scott Rozelle",
        "contents": "Contents",
        "online": "Interactive in the online edition: ",
        "stop": ". ",
        "note": ("This file was made from the online edition on {day}. The online "
                 "edition is the current one; its interactive figures are not in this file."),
        "licence": "Text CC BY 4.0 · Code MIT · Pictures of papers belong to their owners",
    },
    "zh": {
        "lang": "zh-Hans",
        "file": NAME + "-zh",
        "cover": "cover/cover-zh.png",
        "title": "用 AI 智能体做因果推断",
        "subtitle": "Python 实证分析与 StatsPAI 应用",
        "authors": "Bryce Wang　Scott Rozelle",
        "contents": "目录",
        "online": "交互图见在线版：",
        "stop": "。",
        "note": "本文件于 {day} 由在线版生成。在线版是最新版本；交互图只在在线版中。",
        "licence": "正文 CC BY 4.0 · 代码 MIT · 论文截图的权利归原作者和出版方",
    },
}

PRINT_CSS = """
@page { size: 7.5in 9.75in; margin: 0.75in 0.7in 0.8in 0.7in;
  @bottom-center { content: counter(page); font-size: 8.5pt; color: #555; } }
@page cover { margin: 0; @bottom-center { content: none; } }
@page front { @bottom-center { content: none; } }
html { font-size: 9.6pt; }
body { background: #fff; margin: 0; padding: 0; }
.dl-cover { page: cover; width: 7.5in; height: 9.75in; display: flex; align-items: center;
  justify-content: center; overflow: hidden; }
.dl-cover img { width: 100%; height: 100%; object-fit: contain; margin: 0; }
.dl-front { page: front; break-before: page; }
.dl-titlepage { padding-top: 2.2in; text-align: left; }
.dl-titlepage h1 { font-size: 2.4rem; font-weight: 700; margin-bottom: .4rem; }
.dl-titlepage .dl-subtitle { font-size: 1.4rem; color: #444; margin-bottom: 2.2rem; }
.dl-titlepage .dl-authors { font-size: 1.25rem; margin-bottom: 3rem; }
.dl-titlepage .dl-small { font-size: .85rem; color: #555; margin: .25rem 0; }
.dl-toc { break-before: page; }
.dl-toc h1 { font-size: 1.8rem; margin-bottom: 1rem; }
.dl-toc ol { list-style: none; padding-left: 0; margin: 0; }
.dl-toc li { margin: .12rem 0; }
.dl-toc li.dl-part { font-weight: 650; margin-top: .7rem; }
.dl-toc a { color: inherit; text-decoration: none; }
.dl-page { break-before: page; }
.dl-page main { max-width: none !important; width: 100% !important; margin: 0 !important;
  padding: 0 !important; grid-column: 1 / -1 !important; }
h1, h2, h3, h4 { break-after: avoid; }
p, pre { orphans: 3; widows: 3; }
.callout-header, .dl-tab { break-after: avoid; }
.dl-long { break-inside: auto !important; }
tr { break-inside: avoid; }
thead { display: table-header-group; }
figcaption, caption { break-inside: avoid; }
.dl-long figcaption { break-after: avoid; }
table code { white-space: normal !important; overflow-wrap: anywhere; }
/* A classic paper: the label stays with the title strip, the frame is closed at
   a page break, and the pictures are a little smaller than on screen, so that
   fewer of them have to move to the next page and leave this one half empty. */
.classic-paper { box-decoration-break: clone; -webkit-box-decoration-break: clone;
  padding: .5rem .8rem .2rem; margin: 1rem 0; }
.classic-paper p:has(> .classic-paper-label) { break-after: avoid; }
.classic-paper p:has(img) { break-inside: avoid; }
.classic-paper img.paper-title { max-height: 2.7in; }
.classic-paper .quarto-figure img { max-height: 3.9in; }
figure, .quarto-figure, .cell-output-display img, table, .callout-header, blockquote { break-inside: avoid; }
img { max-width: 100% !important; height: auto; }
pre, pre code, .sourceCode { white-space: pre-wrap !important; word-break: break-word;
  overflow: visible !important; max-height: none !important; }
pre { font-size: .82em !important; }
.cell-output-display, .table-responsive, div.sourceCode { overflow: visible !important; }
table { font-size: .82em; max-width: 100%; }
.collapse:not(.show) { display: block !important; }
.callout-toggle, .callout-btn-toggle, .code-copy-button, .anchorjs-link,
.quarto-title-meta, .screen-reader-only { display: none !important; }
a { text-decoration: none; }
.tab-content > .tab-pane { display: block !important; opacity: 1 !important; }
.dl-tab { font-weight: 650; font-size: .9em; margin: .8rem 0 .2rem; color: #b03a22; }
.dl-online { font-size: .9em; color: #444; border-left: 3px solid #c9ccd3; padding: .3rem .7rem;
  background: #f6f7f9; break-inside: avoid; }
html:lang(zh-Hans) body { font-family: "Inter", "PingFang SC", "Hiragino Sans GB",
  "Noto Sans CJK SC", "Noto Sans SC", "Source Han Sans SC", "Microsoft YaHei", sans-serif; }
"""

EPUB_CSS = """
body { font-family: serif; line-height: 1.45; }
pre, code { font-family: monospace; font-size: .85em; white-space: pre-wrap; }
img { max-width: 100%; }
table { border-collapse: collapse; font-size: .85em; }
th, td { border-bottom: 1px solid #ccc; padding: .15em .4em; }
.callout { border-left: 3px solid #999; padding-left: .7em; margin: 1em 0; }
.dl-online { font-style: italic; }
"""


def chrome() -> str:
    for c in [os.environ.get("CHROME"),
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              shutil.which("google-chrome"), shutil.which("google-chrome-stable"),
              shutil.which("chromium"), shutil.which("chromium-browser")]:
        if c and Path(c).exists():
            return c
    raise SystemExit("downloads.py: Chrome or Chromium not found (set CHROME)")


def pandoc() -> list[str]:
    if shutil.which("pandoc"):
        return ["pandoc"]
    quarto = shutil.which("quarto") or str(Path(os.environ.get("QUARTO_BIN_PATH", "")) / "quarto")
    return [quarto, "pandoc"]


def pages(edition: str) -> list[tuple[str, bool]]:
    """(source path, is a part page) in book order."""
    book = yaml.safe_load((ROOT / "_quarto.yml").read_text())["book"]
    out = []

    def add(item):
        if isinstance(item, str):
            out.append((item, False))
        else:
            out.append((item["part"], True))
            for c in item.get("chapters", []):
                add(c)

    for item in book["chapters"] + book.get("appendices", []):
        add(item)
    zh = [p for p in out if p[0].startswith("zh/")]
    if edition == "zh":
        return [(p, False) if p == "zh/index.qmd" else (p, "/part-" in p) for p, _ in zh]
    return [(p, part) for p, part in out if not p.startswith("zh/")]


def key(src: str) -> str:
    return re.sub(r"[^\w-]", "-", PurePosixPath(src).with_suffix("").as_posix())


def anchor(page: str, ident: str) -> str:
    """The id of an element of a page, unique in the joined document.

    PDF names are at most 127 characters, and Chrome writes every byte of a
    non-ASCII character as three: an id that is long or not ASCII (Chinese
    headings) is hashed.
    """
    name = f"{page}--{ident}"
    if len(name) > 60 or not name.isascii():
        import hashlib
        name = f"{page}--h{hashlib.md5(ident.encode()).hexdigest()[:12]}"
    return name


def page_html(src: str) -> str:
    return PurePosixPath(src).with_suffix(".html").as_posix()


def norm(base: PurePosixPath, ref: str) -> str:
    parts = []
    for p in (base / ref).parts:
        if p == "..":
            parts and parts.pop()
        elif p != ".":
            parts.append(p)
    return "/".join(parts)


def small_copy(site: Path, path: str, store: dict) -> str:
    """A copy of a figure with at most 256 colours, for the downloads.

    The book's figures are flat-coloured charts: the copies look the same and
    take about 40 per cent of the room. Returns the copy's path, relative to
    <site>/downloads/.
    """
    if path not in store:
        from PIL import Image

        name = f"_img/{len(store)}.png"
        im = Image.open(site / path)
        if im.mode in ("RGBA", "LA", "P"):
            rgba = im.convert("RGBA")
            flat = Image.new("RGB", rgba.size, "white")
            flat.paste(rgba, mask=rgba.split()[3])
        else:
            flat = im.convert("RGB")
        (site / "downloads" / "_img").mkdir(exist_ok=True)
        flat.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) \
            .save(site / "downloads" / name, "PNG", optimize=True)
        store[path] = name
    return store[path]


def join(site: Path, edition: str, epub: bool) -> str:
    e = EDITIONS[edition]
    order = pages(edition)
    keys = {page_html(s): key(s) for s, _ in order}
    # The head (style sheets, MathJax) of the first page that loads MathJax;
    # pages without formulas do not.
    for src, _ in order:
        first = BeautifulSoup((site / page_html(src)).read_text(), "html.parser")
        if first.find("script", src=re.compile("mathjax")):
            break
    base = PurePosixPath(page_html(src)).parent
    head = []
    for link in first.head.find_all("link", rel="stylesheet"):
        cls = link.get("class") or []
        if "quarto-color-alternate" in cls or "quarto-color-scheme-extra" in cls:
            continue
        href = link["href"]
        head.append(f'<link rel="stylesheet" href="../{norm(base, href)}">')
    mathjax = first.find("script", src=re.compile("mathjax"))
    if mathjax and not epub:
        src = norm(base, mathjax["src"])
        head.append("<script>window.MathJax = {startup: {pageReady: () => MathJax.startup.defaultPageReady()"
                    ".then(() => { document.body.dataset.typeset = 'done'; })}};</script>")
        head.append(f'<script src="../{src}"></script>')
    head.append(f"<style>{PRINT_CSS}</style>")

    body, store = [], {}
    if not epub:
        day = date.today().isoformat()
        body.append(f'<section class="dl-cover"><img src="../{e["cover"]}" alt=""></section>')
        body.append(f'<section class="dl-front dl-titlepage"><h1>{e["title"]}</h1>'
                    f'<p class="dl-subtitle">{e["subtitle"]}</p><p class="dl-authors">{e["authors"]}</p>'
                    f'<p class="dl-small">{e["note"].format(day=day)}</p>'
                    f'<p class="dl-small"><a href="{SITE_URL}">{SITE_URL}</a></p>'
                    f'<p class="dl-small">{e["licence"]}</p></section>')
        toc = []
        for src, part in order:
            soup = BeautifulSoup((site / page_html(src)).read_text(), "html.parser")
            h1 = soup.find("h1")
            title = h1.get_text(" ", strip=True) if h1 else src
            toc.append(f'<li class="{"dl-part" if part else ""}"><a href="#page-{key(src)}">{title}</a></li>')
        body.append(f'<section class="dl-front dl-toc"><h1>{e["contents"]}</h1><ol>{"".join(toc)}</ol></section>')

    for src, _ in order:
        here = PurePosixPath(page_html(src))
        k = key(src)
        soup = BeautifulSoup((site / here).read_text(), "html.parser")
        main = soup.find("main", id="quarto-document-content")
        # One level-1 heading per page, its title: a page's own references
        # heading becomes level 2, so it is not a chapter of its own.
        for h1 in main.find_all("h1")[1:]:
            h1.name = "h2"
        for tag in main.find_all(["script", "noscript", "nav"]):
            tag.decompose()
        for tag in main.select(".code-copy-button, .quarto-title-meta, .screen-reader-only, "
                               ".callout-icon-container, .callout-btn-toggle"):
            tag.decompose()
        for div in main.select("div.interactive"):
            strong = div.find("strong")
            label = strong.get_text(" ", strip=True).rstrip(".。") if strong else ""
            section = div.find_parent("section", id=True)
            url = SITE_URL + here.as_posix() + (f"#{section['id']}" if section else "")
            note = soup.new_tag("p", attrs={"class": "dl-online"})
            note.append(f"{label}{e['stop']}{e['online']}" if label else e["online"])
            a = soup.new_tag("a", href=url)
            a.string = url
            note.append(a)
            div.replace_with(note)
        # Tab sets (StatsPAI, Stata and R side by side): every pane, under its label.
        for tabset in main.select("div.panel-tabset"):
            labels = [a.get_text(" ", strip=True) for a in tabset.select("ul.nav a")]
            for label, pane in zip(labels, tabset.select("div.tab-pane")):
                title = soup.new_tag("p", attrs={"class": "dl-tab"})
                title.string = label
                pane.insert(0, title)
                pane["class"] = [c for c in pane.get("class", []) if c not in ("fade", "show")] + ["active"]
            for nav in tabset.select("ul.nav"):
                nav.decompose()
        for cell in main.select("div.cell"):
            if cell.select_one("code.js, .sourceCode.js, [id^=ojs-cell]") or cell.find(class_="observablehq"):
                cell.decompose()
        for el in main.select(".collapse"):
            el["class"] = [c for c in el["class"] if c != "collapse"]
        # Quarto hides the reference list with an inline style; the site shows it
        # again by its id (theme/local-refs.html), which is renamed below.
        for refs in main.select("div.references"):
            refs.attrs.pop("style", None)
        # A long table may be cut between two rows. A short one stays whole.
        for table in main.find_all("table"):
            if len(table.find_all("tr")) > 9:
                for el in [table, *table.find_parents(["figure", "div"])]:
                    if el is main or "callout" in (el.get("class") or []):
                        break
                    el["class"] = [*(el.get("class") or []), "dl-long"]
        for el in main.find_all(id=True):
            el["id"] = anchor(k, el["id"])
        for img in main.find_all("img"):
            img.attrs.pop("loading", None)
        for el in main.find_all(src=True):
            s = el["src"]
            if not urlsplit(s).scheme and not s.startswith("data:"):
                path = norm(here.parent, unquote(s))
                el["src"] = small_copy(site, path, store) if path.endswith(".png") else "../" + path
        for a in main.find_all("a", href=True):
            h = a["href"]
            u = urlsplit(h)
            if u.scheme or h.startswith("mailto:"):
                continue
            if not u.path:
                a["href"] = f"#{anchor(k, unquote(u.fragment))}" if u.fragment else f"#page-{k}"
                continue
            target = norm(here.parent, unquote(u.path))
            if target in keys:
                a["href"] = (f"#{anchor(keys[target], unquote(u.fragment))}" if u.fragment
                             else f"#page-{keys[target]}")
            else:
                a["href"] = SITE_URL + target + (f"#{u.fragment}" if u.fragment else "")
        if epub:
            for c in main.select("div.callout"):
                title = c.select_one(".callout-title-container")
                inner = c.select_one(".callout-body-container") or c
                box = soup.new_tag("div", attrs={"class": "callout"})
                if title:
                    p = soup.new_tag("p")
                    b = soup.new_tag("strong")
                    b.string = title.get_text(" ", strip=True)
                    p.append(b)
                    box.append(p)
                for child in list(inner.children):
                    box.append(child.extract() if isinstance(child, Tag) else child)
                c.replace_with(box)
            for span in main.select("span.header-section-number"):
                span.append(" ")
            # pandoc starts a new file at a level-1 heading only where it is not
            # inside a block: unwrap what holds the page title.
            for h1 in main.find_all("h1"):
                while h1.parent is not main:
                    h1.parent.unwrap()
            first_h1 = main.find("h1")
            if first_h1:
                first_h1.insert(0, soup.new_tag("span", id=f"page-{k}"))
            body.append(main.decode_contents())
            continue
        body.append(f'<section class="dl-page" id="page-{k}">{main.decode_contents()}</section>')

    return (f'<!DOCTYPE html><html lang="{e["lang"]}"><head><meta charset="utf-8">'
            f'<title>{e["title"]}</title>{"".join(head)}</head><body>{"".join(body)}</body></html>')


def print_pdf(html: Path, pdf: Path) -> None:
    """Print the document; once more if Chrome goes away in the middle of it."""
    import websocket

    try:
        print_once(html, pdf)
    except (websocket.WebSocketConnectionClosedException, ConnectionError) as err:
        print(f"downloads.py: {pdf.name}: {err} Printing it again.", flush=True)
        print_once(html, pdf)


def print_once(html: Path, pdf: Path) -> None:
    """Load the document in headless Chrome, wait for MathJax, print through DevTools."""
    import base64
    import json
    import time
    import urllib.request

    import websocket

    with tempfile.TemporaryDirectory() as profile:
        proc = subprocess.Popen([chrome(), "--headless=new", "--disable-gpu", "--no-sandbox",
                                 "--no-first-run", f"--user-data-dir={profile}",
                                 "--remote-debugging-port=0", "about:blank"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port_file = Path(profile) / "DevToolsActivePort"
            for _ in range(300):
                if port_file.exists() and port_file.read_text().strip():
                    break
                time.sleep(0.1)
            port = port_file.read_text().split()[0]
            targets = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json"))
            url = next(t for t in targets if t["type"] == "page")["webSocketDebuggerUrl"]
            ws = websocket.create_connection(url, timeout=1800, suppress_origin=True)
            counter = [0]

            def call(method, **params):
                counter[0] += 1
                ws.send(json.dumps({"id": counter[0], "method": method, "params": params}))
                while True:
                    msg = json.loads(ws.recv())
                    if msg.get("id") == counter[0]:
                        if "error" in msg:
                            raise SystemExit(f"downloads.py: {method}: {msg['error']}")
                        return msg.get("result", {})

            def value(js):
                r = call("Runtime.evaluate", expression=js, awaitPromise=True, returnByValue=True)
                return r.get("result", {}).get("value")

            call("Page.navigate", url=html.as_uri())
            ready = ("document.readyState === 'complete' && document.body.dataset.typeset === 'done'"
                     " && [...document.images].every(i => i.complete)")
            deadline = time.time() + 1500
            while not value(ready):
                if time.time() > deadline:
                    raise SystemExit(f"downloads.py: {html.name} did not finish loading")
                time.sleep(1)
            value("document.fonts.ready.then(() => true)")
            result = call("Page.printToPDF", preferCSSPageSize=True, printBackground=True,
                          generateDocumentOutline=True, generateTaggedPDF=False,
                          transferMode="ReturnAsStream")
            with pdf.open("wb") as out:
                while True:
                    chunk = call("IO.read", handle=result["stream"], size=8 << 20)
                    data = chunk.get("data", "")
                    out.write(base64.b64decode(data) if chunk.get("base64Encoded") else data.encode())
                    if chunk.get("eof"):
                        break
            call("IO.close", handle=result["stream"])
            ws.close()
        finally:
            if proc.poll() is not None:
                print(f"downloads.py: Chrome ended by itself, return code {proc.returncode}", flush=True)
            proc.terminate()
            proc.wait(timeout=30)
    if not pdf.exists() or pdf.stat().st_size < 100_000:
        raise SystemExit(f"downloads.py: Chrome did not print {pdf.name}")


def make_epub(html: Path, epub: Path, edition: str) -> None:
    e = EDITIONS[edition]
    css = html.with_suffix(".css")
    css.write_text(EPUB_CSS)
    cmd = pandoc() + [html.name, "-f", "html+tex_math_single_backslash", "-t", "epub3", "-o", epub.name, "--mathml", "--quiet",
                      "--split-level=1", "--toc", "--toc-depth=2",
                      f"--epub-cover-image=../{e['cover']}", f"--css={css.name}",
                      "--metadata", f"title={e['title']}", "--metadata", f"subtitle={e['subtitle']}",
                      "--metadata", f"author={e['authors']}", "--metadata", f"lang={e['lang']}",
                      "--metadata", f"date={date.today().isoformat()}",
                      "--metadata", "rights=Text CC BY 4.0, code MIT; pictures of papers belong to their owners"]
    subprocess.run(cmd, check=True, cwd=html.parent)
    css.unlink()


def files(edition: str) -> list[str]:
    return [f"{EDITIONS[edition]['file']}.{kind}" for kind in ("pdf", "epub")]


def build(site: Path, editions: list[str]) -> None:
    out = site / "downloads"
    out.mkdir(exist_ok=True)
    try:
        for edition in editions:
            name = EDITIONS[edition]["file"]
            for kind in ("pdf", "epub"):
                html = out / f"_{name}-{kind}.html"
                html.write_text(join(site, edition, epub=kind == "epub"))
                try:
                    if kind == "pdf":
                        print_pdf(html, out / f"{name}.pdf")
                    else:
                        make_epub(html, out / f"{name}.epub", edition)
                finally:
                    if not os.environ.get("KEEP_PRINT_HTML"):
                        html.unlink()
                size = (out / f"{name}.{kind}").stat().st_size / 1e6
                print(f"downloads.py: {name}.{kind}, {size:.1f} MB")
    finally:
        shutil.rmtree(out / "_img", ignore_errors=True)


def main() -> None:
    """Make the downloads when BOOK_DOWNLOADS=1, or when run by hand.

    A render without it keeps the previous files: CI puts the published ones in
    DOWNLOADS_CACHE and they are copied into the site unchanged, so that a deploy
    adds no new copy of them to the history of gh-pages. CI makes them anew once
    a month and when asked (see .github/workflows/publish.yml). A local render
    without either leaves the site with no downloads/ folder.
    """
    hook = "QUARTO_PROJECT_OUTPUT_DIR" in os.environ
    if hook and not os.environ.get("QUARTO_PROJECT_RENDER_ALL"):
        return
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    if not site.is_absolute():
        site = ROOT / site
    editions = sys.argv[1:] or list(EDITIONS)
    if not hook or os.environ.get("BOOK_DOWNLOADS") == "1":
        build(site, editions)
        return
    cache = os.environ.get("DOWNLOADS_CACHE")
    names = [f for e in EDITIONS for f in files(e)]
    if cache and all((Path(cache) / f).is_file() for f in names):
        (site / "downloads").mkdir(exist_ok=True)
        for f in names:
            shutil.copy2(Path(cache) / f, site / "downloads" / f)
        print(f"downloads.py: kept the published PDF and EPUB files from {cache}")
    elif cache:
        build(site, editions)
    else:
        print("downloads.py: no PDF or EPUB made (BOOK_DOWNLOADS=1 makes them)")


if __name__ == "__main__":
    main()
