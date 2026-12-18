"""Pictures of classic papers: crop them from the sources and check their use.

Every picture in figures/papers/ is a crop of a page of a published paper or
book, listed in tools/paper_figures.tsv with the source it was cut from:

    file      the picture, a PNG in figures/papers/
    key       the work's key in references.bib
    url       where the source can be had (a PDF, or a scan as PNG/JPG)
    page      page of the PDF, counted from 1 (empty for a scan)
    box       x0,y0,x1,y1 of the crop: PDF points from the page's top left,
              or pixels of a scan; an optional fifth number turns the crop
              by that many degrees anticlockwise (-90 for a figure printed
              sideways with its text running upwards)
    shows     what the picture shows, e.g. "Figure 2, p. 498"

The sources themselves are not in the repository. They are kept in
~/.cache/statspai-book/papers/<key>.<ext>; `fetch` downloads the ones a plain
download can reach, and a source obtained another way (a library copy) is put
there by hand under that name.

    python tools/paper_figures.py page <key> <page>   render a page with a grid in points, to pick a box
    python tools/paper_figures.py crop [file ...]     cut the listed pictures (all, or the ones named)
    python tools/paper_figures.py check                every picture listed, used, cited and described

A page shows a picture inside a block

    ::: {.classic-paper}
    [Classic paper]{.classic-paper-label}

    ![Figure 2 of @key: what it shows.](../figures/papers/key-fig2.png){.lightbox fig-alt="..."}

    What the reader should see in it, and why the paper matters here.
    :::

A deck in slides/ may show a picture as well, with fig-alt; a crop made only
for a slide (a panel of a tall figure) is listed like any other.

`check` fails if a picture is missing from the manifest or from the disk, is
used by no page or deck, is shown without fig-alt, or is not cited (with its @key) in
the block that shows it, or if a key is not in references.bib.
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ROOT / "tools" / "paper_figures.tsv"
FIGS = ROOT / "figures" / "papers"
CACHE = Path.home() / ".cache" / "statspai-book" / "papers"
PAGES = [*sorted((ROOT / "chapters").glob("*.qmd")), *sorted((ROOT / "zh").glob("*.qmd")),
         # The classroom decks show some pictures too, among them crops made for a slide.
         *sorted((ROOT / "slides").glob("week-*.qmd")), *sorted((ROOT / "slides" / "zh").glob("week-*.qmd"))]
DPI = 200            # crops are rendered at this resolution
WIDTH = 1600         # and never kept wider than this
COLUMNS = ["file", "key", "url", "page", "box", "shows"]


def rows() -> list[dict[str, str]]:
    with MANIFEST.open(newline="") as fh:
        out = list(csv.DictReader(fh, delimiter="\t"))
    for r in out:
        missing = [c for c in COLUMNS if c not in r]
        if missing:
            sys.exit(f"{MANIFEST.name}: column(s) {missing} missing")
    return out


def source(key: str, url: str = "") -> Path:
    """The cached source of a work; downloaded if a plain download reaches it."""
    CACHE.mkdir(parents=True, exist_ok=True)
    found = sorted(CACHE.glob(f"{key}.*"))
    if found:
        return found[0]
    if not url:
        sys.exit(f"no source for {key} in {CACHE} and no url to fetch it from")
    ext = Path(url.split("?")[0]).suffix.lower()
    ext = ext if ext in (".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff") else ".pdf"
    dest = CACHE / f"{key}{ext}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (book build)"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as fh:
        fh.write(resp.read())
    if ext == ".pdf" and not dest.read_bytes().startswith(b"%PDF"):
        dest.unlink()
        sys.exit(f"{url} did not return a PDF; put the source in {CACHE} as {key}.pdf by hand")
    return dest


def render(src: Path, page: int, dpi: int) -> "Image.Image":
    from PIL import Image
    if src.suffix.lower() != ".pdf":
        return Image.open(src).convert("RGB")
    with tempfile.TemporaryDirectory() as tmp:
        stem = Path(tmp) / "p"
        # Link boxes and other annotations are not part of the printed page.
        subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page),
                        "-hide-annotations", "-singlefile", "-png", str(src), str(stem)], check=True)
        return Image.open(f"{stem}.png").convert("RGB")


def page_cmd(key: str, page: int) -> None:
    """Render one page at 100 dpi with a grid every 50 points, for choosing a box."""
    from PIL import ImageDraw
    src = source(key)
    pdf = src.suffix.lower() == ".pdf"
    img = render(src, page, 100)
    scale = 100 / 72 if pdf else 1.0
    step = 50 if pdf else 100
    d = ImageDraw.Draw(img)
    for v in range(0, int(max(img.size) / scale) + 1, step):
        x = y = v * scale
        col = (230, 60, 40) if v % (step * 2) == 0 else (120, 160, 230)
        d.line([(x, 0), (x, img.height)], fill=col, width=1)
        d.line([(0, y), (img.width, y)], fill=col, width=1)
        d.text((x + 2, 2), str(v), fill=col)
        d.text((2, y + 2), str(v), fill=col)
    out = Path(tempfile.gettempdir()) / f"{key}-p{page}-grid.png"
    img.save(out)
    print(out)


def crop_one(r: dict[str, str]) -> Path:
    from PIL import Image, ImageChops
    src = source(r["key"], r["url"])
    pdf = src.suffix.lower() == ".pdf"
    img = render(src, int(r["page"] or 1), DPI)
    x0, y0, x1, y1, *turn = (float(v) for v in r["box"].split(","))
    s = DPI / 72 if pdf else 1.0
    img = img.crop((round(x0 * s), round(y0 * s), round(x1 * s), round(y1 * s)))
    if turn and turn[0]:
        img = img.rotate(turn[0], expand=True, fillcolor="white")
    # Trim the white margin, then give back an even one.
    grey = img.convert("L")
    bbox = ImageChops.invert(grey.point(lambda v: 255 if v > 235 else 0)).getbbox()
    if bbox:
        img = img.crop(bbox)
    pad = 16
    framed = Image.new("RGB", (img.width + 2 * pad, img.height + 2 * pad), "white")
    framed.paste(img, (pad, pad))
    img = framed
    if img.width > WIDTH:
        img = img.resize((WIDTH, round(img.height * WIDTH / img.width)), Image.LANCZOS)
    # Keep colour only where the page has it; quantize to keep the files small.
    r_, g_, b_ = img.split()
    colour = max(ImageChops.difference(r_, g_).getextrema()[1],
                 ImageChops.difference(g_, b_).getextrema()[1]) > 40
    img = img.quantize(64) if colour else img.convert("L").quantize(32)
    FIGS.mkdir(parents=True, exist_ok=True)
    out = FIGS / r["file"]
    img.save(out, optimize=True)
    return out


def crop_cmd(names: list[str]) -> None:
    todo = [r for r in rows() if not names or r["file"] in names]
    if names and len(todo) != len(set(names)):
        sys.exit(f"not in {MANIFEST.name}: {sorted(set(names) - {r['file'] for r in todo})}")
    for r in todo:
        out = crop_one(r)
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size // 1024} kB")


BLOCK = re.compile(r"^:::+ *\{\.classic-paper[^}]*\}\n(.*?)^:::+ *$", re.M | re.S)
IMAGE = re.compile(r"!\[(.*?)\]\(([^)\s]+)\)(\{[^}]*\})?", re.S)


def check_cmd() -> int:
    manifest = rows()
    bib = set(re.findall(r"^@\w+\{([^,]+),", (ROOT / "references.bib").read_text(), re.M))
    problems: list[str] = []
    listed = {r["file"]: r for r in manifest}
    if len(listed) != len(manifest):
        problems.append(f"{MANIFEST.name}: a file is listed twice")
    for r in manifest:
        if r["key"] not in bib:
            problems.append(f"{r['file']}: key {r['key']} is not in references.bib")
        if not (FIGS / r["file"]).is_file():
            problems.append(f"{r['file']}: listed but not in figures/papers/ (run crop)")
    on_disk = {p.name for p in FIGS.glob("*.png")} if FIGS.is_dir() else set()
    for name in sorted(on_disk - set(listed)):
        problems.append(f"figures/papers/{name}: not listed in {MANIFEST.name}")
    used: set[str] = set()
    for page in PAGES:
        text = page.read_text()
        where = page.relative_to(ROOT).as_posix()
        for m in IMAGE.finditer(text):
            if "figures/papers/" not in m.group(2):
                continue
            name = Path(m.group(2)).name
            used.add(name)
            if name not in listed:
                problems.append(f"{where}: shows {name}, which is not in {MANIFEST.name}")
            if "fig-alt=" not in (m.group(3) or ""):
                problems.append(f"{where}: {name} has no fig-alt")
        for b in BLOCK.finditer(text):
            for m in IMAGE.finditer(b.group(1)):
                name = Path(m.group(2)).name
                key = listed.get(name, {}).get("key")
                if key and f"@{key}" not in b.group(1):
                    problems.append(f"{where}: the block showing {name} does not cite @{key}")
    for name in sorted(set(listed) - used):
        problems.append(f"{name}: listed but shown on no page")
    for p in problems:
        print(p)
    print(f"{len(manifest)} pictures listed, {len(used)} shown; {len(problems)} problem(s)")
    return 1 if problems else 0


def main(argv: list[str]) -> int:
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    cmd, args = argv[0], argv[1:]
    if cmd == "page" and len(args) == 2:
        page_cmd(args[0], int(args[1]))
    elif cmd == "crop":
        crop_cmd(args)
    elif cmd == "check":
        return check_cmd()
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
