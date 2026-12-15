"""Post-render hook: stop the render if a page links to something the site lacks.

Every href and src of every page in the site that points inside the site must
name a file the site has, and an anchor (#...) must name an id on that page.
Links to other sites are not checked. A renamed heading, figure or page then
fails the render, locally and in CI, before it reaches the published book.

Run by Quarto via `project: post-render`, on full renders only, after
tools/vendor.py. `python tools/links.py` checks an existing _book/.
"""

import os
import re
from html import unescape
from pathlib import Path
from urllib.parse import unquote, urlsplit

ATTR = re.compile(r'\s(?:href|src)="([^"]*)"')
ID = re.compile(r'\s(?:id|name)="([^"]+)"')
SKIP = ("site_libs/", "slides/")          # libraries; the decks are checked by tools/slides.py


def links(text: str):
    # Code listings and highlighted output show HTML as text; their markup is not a link.
    text = re.sub(r"<pre\b.*?</pre>", "", text, flags=re.S)
    for raw in ATTR.findall(text):
        yield unescape(raw)


def check(site: Path) -> tuple[int, list[str]]:
    pages = {p: None for p in site.rglob("*.html") if not p.relative_to(site).as_posix().startswith(SKIP)}
    ids: dict[Path, set[str]] = {}

    def anchors(page: Path) -> set[str]:
        if page not in ids:
            ids[page] = set(ID.findall(page.read_text(errors="replace")))
        return ids[page]

    count, broken = 0, []
    for page in sorted(pages):
        for link in links(page.read_text(errors="replace")):
            parts = urlsplit(link)
            if parts.scheme or parts.netloc or link.startswith(("javascript:", "data:")):
                continue
            count += 1
            path, anchor = unquote(parts.path), unquote(parts.fragment)
            if path.startswith("/"):
                target = site / path.lstrip("/")
            else:
                target = (page.parent / path).resolve() if path else page
            if target.is_dir():
                target = target / "index.html"
            where = page.relative_to(site).as_posix()
            if not target.is_file():
                # downloads/ holds the PDF and EPUB, which tools/downloads.py makes
                # only on request: a render without them has no such folder.
                if target.is_relative_to(site / "downloads") and not (site / "downloads").is_dir():
                    continue
                broken.append(f"{where}: {link}")
            elif anchor and target.suffix == ".html" and anchor not in anchors(target):
                broken.append(f"{where}: {link}")
    return count, broken


def main() -> None:
    hook = "QUARTO_PROJECT_OUTPUT_DIR" in os.environ
    if hook and not os.environ.get("QUARTO_PROJECT_RENDER_ALL"):
        return
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book")).resolve()
    count, broken = check(site)
    if broken:
        shown = "\n  ".join(broken[:40])
        more = f"\n  ... and {len(broken) - 40} more" if len(broken) > 40 else ""
        raise SystemExit(f"links.py: {len(broken)} of {count} links inside the site lead nowhere:\n  {shown}{more}")
    print(f"links.py: {count} links inside the site, all found")


if __name__ == "__main__":
    main()
