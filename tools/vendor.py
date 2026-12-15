"""Post-render hook: serve the pages' JavaScript libraries from the site itself.

Quarto's pages load MathJax, and its Observable runtime loads D3, Plot and a
few small libraries, from public CDNs. Where those are blocked or slow, no
formula and no interactive figure appears. This hook copies theme/vendor/
(see its README) to site_libs/vendor/ and rewrites the pages:

- MathJax comes from site_libs/vendor/;
- the Observable runtime resolves libraries in site_libs/vendor/;
- Plot is wrapped by theme/phone-plots.js, so that interactive figures keep
  readable text on a phone;
- jQuery, RequireJS and an ES6 polyfill, which Quarto adds to every page with
  executed code and which nothing in the book uses, are dropped. RequireJS
  also defined a global `define` that could clash with the runtime's own.

Run by Quarto via `project: post-render`. Running it twice changes nothing.
It stops the render if a page would still load a script from elsewhere.
"""

import os
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "theme" / "vendor"
PLOT = "@observablehq/plot@0.6.11/dist/plot.umd.min.js"
PLOT_EXPORT = re.compile(r"\bt\.plot=(\w+),")
MATHJAX = "mathjax@3.2.2/es5/tex-chtml-full.js"

CDN_ORIGIN = '"https://cdn.jsdelivr.net/npm/"'
LOCAL_ORIGIN = 'new URL("../vendor/", import.meta.url).href'

DROP = [
    re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/jquery@[^>]*></script>'),
    re.compile(r'<script src="https://cdn\.jsdelivr\.net/npm/requirejs@[^>]*></script>'),
    re.compile(r"<script[^>]*>define\('jquery', *\[\], *function\(\) *\{return window\.jQuery;\}\)</script>"),
    re.compile(r'<script src="https://cdnjs\.cloudflare\.com/polyfill/[^>]*></script>'),
]
MATHJAX_SRC = re.compile(r'https://cdn\.jsdelivr\.net/npm/mathjax@3[^"]*/tex-chtml-full\.js')
REMOTE_SCRIPT = re.compile(r'<script[^>]*\ssrc="(https?:)?//[^"]*"')


def patch_runtime(site: Path) -> None:
    runtime = site / "site_libs" / "quarto-ojs" / "quarto-ojs-runtime.js"
    if not runtime.exists():
        return
    text = runtime.read_text()
    if LOCAL_ORIGIN not in text:
        if text.count(CDN_ORIGIN) != 1:
            raise SystemExit("vendor.py: the Observable runtime has changed; its CDN address was not found once")
        runtime.write_text(text.replace(CDN_ORIGIN, LOCAL_ORIGIN))
    # The libraries the book's figures use, at the versions this runtime names.
    for name in ("d3", "@observablehq/inputs", "@observablehq/plot", "@observablehq/highlight.js",
                 "@observablehq/katex", "htl", "marked"):
        found = re.search(rf'dependency\("{re.escape(name)}", *"([^"]+)", *"([^"]+)"\)', text)
        if not found:
            raise SystemExit(f"vendor.py: the Observable runtime no longer names {name}")
        path = VENDOR / f"{name}@{found[1]}" / found[2]
        if not path.exists():
            raise SystemExit(f"vendor.py: {path.relative_to(ROOT)} is missing; add it from npm")


def patch_plot(site: Path) -> None:
    library = site / "site_libs" / "vendor" / PLOT
    wrapper = re.sub(r"^//.*\n", "", (ROOT / "theme" / "phone-plots.js").read_text(), flags=re.M).strip()
    text, count = PLOT_EXPORT.subn(lambda m: f"t.plot=({wrapper})({m[1]}),", library.read_text())
    if count != 1:
        raise SystemExit("vendor.py: Plot has changed; its plot function was not found once")
    library.write_text(text)


def main() -> None:
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    if not site.is_absolute():
        site = ROOT / site
    shutil.copytree(VENDOR, site / "site_libs" / "vendor", dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("README.md", ".DS_Store"))
    patch_runtime(site)
    patch_plot(site)
    for page in site.rglob("*.html"):
        if "site_libs" in page.relative_to(site).parts:
            continue
        text = page.read_text()
        local = os.path.relpath(site / "site_libs" / "vendor" / MATHJAX, page.parent)
        new = MATHJAX_SRC.sub(local, text)
        for pattern in DROP:
            new = pattern.sub("", new)
        left = REMOTE_SCRIPT.search(new)
        if left:
            raise SystemExit(f"vendor.py: {page.relative_to(site)} still loads {left[0]}")
        if new != text:
            page.write_text(new)


if __name__ == "__main__":
    main()
