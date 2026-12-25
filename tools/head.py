"""Post-render hook: what search engines, AI assistants and shared links read.

Quarto gives every page the book's one description. This hook gives each page
of the book its own, from tools/descriptions.tsv, and adds to its <head>

- a canonical address, and links between the English and the Chinese page;
- structured data (schema.org Book on the two prefaces, Chapter elsewhere);
- the wide picture of the cover, where a page has no figure to show in a link;
- on Chinese pages, the Chinese title of the book after the page's title.

It also writes llms.txt, a plain list of the pages for AI assistants, and
lets the sitemap name the prefaces by the address readers use.

Run by Quarto via `project: post-render`. Running it twice changes nothing.
A page without a row in the table stops a full render, and so does a row
without a page. `python tools/head.py` works on an existing _book/.
"""

import html
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE_URL = "https://brycewang-stanford.github.io/statspai-book/"
TITLE = {"en": "Causal Inference with AI Agents", "zh": "用 AI 智能体做因果推断"}
SUBTITLE = {"en": "Empirical Analysis in Python with StatsPAI", "zh": "Python 实证分析与 StatsPAI 应用"}
LANG = {"en": "en", "zh": "zh-Hans"}
CARD = {"en": "cover/share.png", "zh": "cover/share-zh.png"}
TOP = ("index.html", "corrections.html", "credits.html", "references.html")
LICENCE = "https://creativecommons.org/licenses/by/4.0/"
AUTHORS = [
    {"@type": "Person", "name": "Bryce Wang", "@id": "https://orcid.org/0000-0002-1828-2208"},
    {"@type": "Person", "name": "Scott Rozelle", "@id": "https://orcid.org/0000-0001-5053-0243"},
]
BEGIN, END = "<!-- head.py -->", "<!-- /head.py -->"
BLOCK = re.compile(re.escape(BEGIN) + ".*?" + re.escape(END) + r"\n?", re.S)


def table() -> dict[str, dict[str, str]]:
    """Path in the site -> language, description, path of the other edition."""
    pages = {}
    for line in (ROOT / "tools" / "descriptions.tsv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or line == "page\ten\tzh":
            continue
        name, en, zh = line.split("\t")
        en_path = name if name in TOP else f"chapters/{name}"
        zh_path = f"zh/{name}" if zh != "-" else ""
        pages[en_path] = {"lang": "en", "text": en, "en": en_path, "zh": zh_path}
        if zh_path:
            pages[zh_path] = {"lang": "zh", "text": zh, "en": en_path, "zh": zh_path}
    return pages


def address(path: str) -> str:
    return SITE_URL + re.sub(r"(^|/)index\.html$", r"\1", path)


def set_meta(text: str, key: str, value: str) -> str:
    """Give the tag <meta name|property="key"> this content; it must be there once."""
    pattern = re.compile(rf'(<meta (?:name|property)="{re.escape(key)}" content=")[^"]*(">)')
    new, count = pattern.subn(lambda m: m[1] + html.escape(value) + m[2], text)
    if count != 1:
        raise SystemExit(f"head.py: <meta {key}> stands {count} times on a page, not once")
    return new


def heading(text: str) -> str:
    """The page's own title, without the book's."""
    title = html.unescape(re.search(r"<title>(.*?)</title>", text, re.S)[1])
    for book in TITLE.values():
        title = title.removesuffix(f" – {book}")
    return " ".join(title.replace("\u3000", " ").split())


def data(path: str, page: dict[str, str], name: str) -> dict:
    lang = page["lang"]
    book = {
        "@type": "Book",
        "@id": address("index.html" if lang == "en" else "zh/index.html"),
        "name": TITLE[lang],
        "url": address("index.html" if lang == "en" else "zh/index.html"),
    }
    if path in ("index.html", "zh/index.html"):
        other = "zh" if lang == "en" else "en"
        return {"@context": "https://schema.org"} | book | {
            "alternativeHeadline": SUBTITLE[lang],
            "description": page["text"],
            "author": AUTHORS,
            "inLanguage": LANG[lang],
            "image": SITE_URL + ("cover/cover.png" if lang == "en" else "cover/cover-zh.png"),
            "bookFormat": "https://schema.org/EBook",
            "isAccessibleForFree": True,
            "license": LICENCE,
            "sameAs": "https://doi.org/10.5281/zenodo.25148345",
            ("workTranslation" if lang == "en" else "translationOfWork"): {
                "@type": "Book", "@id": address(page[other]), "name": TITLE[other], "inLanguage": LANG[other]},
        }
    return {
        "@context": "https://schema.org",
        "@type": "Chapter" if path not in TOP and not path.endswith(("corrections.html", "credits.html")) else "WebPage",
        "name": name,
        "description": page["text"],
        "url": address(path),
        "author": AUTHORS,
        "inLanguage": LANG[lang],
        "isAccessibleForFree": True,
        "license": LICENCE,
        "isPartOf": book,
    }


def rewrite(text: str, path: str, page: dict[str, str]) -> str:
    lang = page["lang"]
    text = BLOCK.sub("", text)
    for key in ("description", "og:description", "twitter:description"):
        text = set_meta(text, key, page["text"])
    if lang == "zh":
        end = text.index("</head>")
        top = text[:end].replace(f" – {TITLE['en']}", f" – {TITLE['zh']}")
        text = set_meta(top, "og:site_name", TITLE["zh"]) + text[end:]
    if path in ("index.html", "zh/index.html"):
        # The cover is tall; a shared link shows a wide picture.
        for key, value in {"image": SITE_URL + CARD[lang], "image:height": "630", "image:width": "1200",
                           "image:alt": f"{TITLE[lang]}. {SUBTITLE[lang]}. Bryce Wang, Scott Rozelle."}.items():
            text = set_meta(text, f"og:{key}", value)
            text = set_meta(text, "twitter:" + re.sub(r":(height|width)$", r"-\1", key), value)
    lines = [BEGIN, f'<link rel="canonical" href="{address(path)}">']
    if path == "index.html":    # proves to Google Search Console that the site is ours; keep it
        lines.append('<meta name="google-site-verification" content="GO2lNykhbqaGRzkOxENS9Ixwv2vs41HMwSD4Jo9uvS4">')
    if page["zh"]:
        lines += [f'<link rel="alternate" hreflang="{code}" href="{address(page[ed])}">'
                  for code, ed in (("en", "en"), ("zh-Hans", "zh"), ("x-default", "en"))]
    if 'property="og:image"' not in text:      # a page without a figure of its own
        card = SITE_URL + CARD[lang]
        lines += [f'<meta property="og:image" content="{card}">', f'<meta name="twitter:image" content="{card}">']
    ld = json.dumps(data(path, page, heading(text)), ensure_ascii=False).replace("</", "<\\/")
    lines += [f'<script type="application/ld+json">{ld}</script>', END]
    return text.replace("</head>", "\n".join(lines) + "\n</head>", 1)


def llms(pages: dict, names: dict[str, str]) -> str:
    def rows(lang: str) -> list[str]:
        return [f"- [{names[p]}]({address(p)}): {d['text']}" for p, d in pages.items()
                if d["lang"] == lang and p not in ("index.html", "zh/index.html")]
    return "\n".join([
        f"# {TITLE['en']}: {SUBTITLE['en']}", "",
        f"> {pages['index.html']['text']}", "",
        "Authors: Bryce Wang and Scott Rozelle. AI agents drafted the text and wrote the code; the authors",
        "checked, ran and revised both. Text CC BY 4.0, code MIT; reproduced pages of papers are not covered.",
        "Cite as: Wang, Bryce, and Scott Rozelle. 2026. Causal Inference with AI Agents: Empirical Analysis in",
        "Python with StatsPAI. https://doi.org/10.5281/zenodo.25148345", "",
        "## English edition", "", f"- [Preface]({address('index.html')}): {pages['index.html']['text']}",
        *rows("en"), "",
        "## 中文版", "", f"- [序言与目录]({address('zh/index.html')}): {pages['zh/index.html']['text']}",
        *rows("zh"), "",
        "## Downloads and source", "",
        *[f"- [{label}]({SITE_URL}downloads/causal-inference-with-ai-agents{tail})" for label, tail in
          (("PDF", ".pdf"), ("EPUB", ".epub"), ("PDF, Chinese", "-zh.pdf"), ("EPUB, Chinese", "-zh.epub"))],
        "- [Notebooks, slides and source](https://github.com/brycewang-stanford/statspai-book)", ""])


def main() -> None:
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    site = site if site.is_absolute() else ROOT / site
    full = "QUARTO_PROJECT_OUTPUT_DIR" not in os.environ or bool(os.environ.get("QUARTO_PROJECT_RENDER_ALL"))
    pages = table()
    if full:
        there = {p.relative_to(site).as_posix() for p in site.rglob("*.html")
                 if p.relative_to(site).parts[0] not in ("site_libs", "slides", "downloads", "theme")
                 and "<title>Moved:" not in p.read_text(encoding="utf-8")[:500]}
        if there != set(pages):
            raise SystemExit("head.py: tools/descriptions.tsv and the site differ on " +
                             ", ".join(sorted(there ^ set(pages))))
    names = {}
    for path, page in pages.items():
        file = site / path
        if not file.exists():
            continue
        old = file.read_text(encoding="utf-8")
        new = rewrite(old, path, page)
        names[path] = heading(new)
        if new != old:
            file.write_text(new, encoding="utf-8")
    if not full:
        return
    (site / "llms.txt").write_text(llms(pages, names), encoding="utf-8")
    sitemap = site / "sitemap.xml"
    sitemap.write_text(sitemap.read_text(encoding="utf-8").replace("/index.html</loc>", "/</loc>"), encoding="utf-8")
    print(f"head.py: {len(names)} pages described; llms.txt written")


if __name__ == "__main__":
    main()
