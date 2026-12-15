"""Post-render hook: render the classroom decks in slides/ into the site.

slides/ is a Quarto project of its own, because a book project cannot render
slides. Each week-NN.qmd becomes <site>/slides/week-NN.html, and each
zh/week-NN.qmd, its Chinese translation, <site>/slides/zh/week-NN.html. The decks hold no
pictures: they show the chapters' figures from where the site keeps them
(../chapters/<stem>_files/...), so a figure that changes in the book changes in
the lecture too. The hook stops the render if a deck points at a figure, page
or section that the site does not have.

Run by Quarto via `project: post-render`, on full renders only, before
tools/vendor.py. After a full render `python tools/slides.py` redoes the decks.
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLIDES = ROOT / "slides"
LINK = re.compile(r'(?:data-src|src|href)="(\.\./[^"]+)"')


def check(deck: Path) -> list[str]:
    missing = []
    for link in sorted(set(LINK.findall(deck.read_text()))):
        path, _, anchor = link.partition("#")
        target = (deck.parent / path).resolve()
        if not target.is_file():
            missing.append(f"{deck.name}: {path}")
        elif anchor and f'id="{anchor}"' not in target.read_text():
            missing.append(f"{deck.name}: {link}")
    return missing


def main() -> None:
    hook = "QUARTO_PROJECT_OUTPUT_DIR" in os.environ
    if hook and not os.environ.get("QUARTO_PROJECT_RENDER_ALL"):
        return
    site = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    if not site.is_absolute():
        site = ROOT / site
    # The book's own project settings must not reach the nested render.
    env = {k: v for k, v in os.environ.items() if not k.startswith("QUARTO_PROJECT_")}
    quarto = shutil.which("quarto") or str(Path(os.environ["QUARTO_BIN_PATH"]) / "quarto")
    subprocess.run([quarto, "render", str(SLIDES), "--quiet"], env=env, check=True)
    shutil.copytree(SLIDES / "_out", site / "slides", dirs_exist_ok=True)
    decks = sorted((site / "slides").glob("*.html")) + sorted((site / "slides" / "zh").glob("*.html"))
    missing = [m for deck in decks for m in check(deck)]
    if missing:
        raise SystemExit("slides.py: not on the site:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    main()
