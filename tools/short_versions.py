"""Check the "The short version" box at the top of each chapter.

    python tools/short_versions.py             # every chapter
    python tools/short_versions.py 20 24       # only these chapters

A box holds at most one ```python block, which must run on its own in a fresh
interpreter, and the ```text block after it, which must be exactly what that
code prints. The blocks are static on the page (the box is prose, so it never
re-executes a chapter); this script is what keeps them true. Run it after
editing a box and after any change of StatsPAI version. It also checks the
box's length and that its links to sections of the page exist.
Standard library only, apart from what the boxes import.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TITLE = {"chapters": "The short version", "zh": "本章速览"}
MAX_WORDS = 330        # prose only, English


def box(text: str, title: str) -> str | None:
    m = re.search(r'^(:{3,}) \{\.callout-note[^}\n]*title="' + title
                  + r'"[^}\n]*\}\n(.*?)^\1\s*$', text, re.S | re.M)
    return m.group(2) if m else None


def block(body: str, kind: str) -> str | None:
    m = re.search(rf"^```{kind}\n(.*?)^```\s*$", body, re.S | re.M)
    return m.group(1) if m else None


def slug(heading: str) -> str:
    """Pandoc's automatic identifier for a heading."""
    heading = re.sub(r"\s*\{[^}]*\}\s*$", "", heading)
    s = re.sub(r"[^\w\s.-]", "", heading).lower()
    s = re.sub(r"\s+", "-", s.strip())
    return re.sub(r"^[^a-z一-鿿]+", "", s)


def check(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    body = box(text, TITLE[path.parent.name])
    if body is None:
        return ["no box"]
    problems = []
    prose = re.sub(r"^```.*?^```\s*$", "", body, flags=re.S | re.M)
    if path.parent.name == "chapters" and len(prose.split()) > MAX_WORDS:
        problems.append(f"{len(prose.split())} words of prose, limit {MAX_WORDS}")
    heads = {slug(h) for h in re.findall(r"^#{2,4} (.*)$", text, re.M)}
    heads |= set(re.findall(r"^#{1,4} .*\{#([\w-]+)", text, re.M))
    problems += [f"no section #{a}" for a in re.findall(r"\]\(#([^)]+)\)", body) if a not in heads]
    code, shown = block(body, "python"), block(body, "text")
    if code:
        with tempfile.TemporaryDirectory() as tmp:
            run = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=tmp,
                                 capture_output=True, text=True, timeout=900)
        if run.returncode:
            problems.append("code fails: " + run.stderr.strip().splitlines()[-1])
        elif run.stdout.rstrip() != (shown or "").rstrip():
            problems.append("output differs, the code prints:\n" + run.stdout.rstrip())
    return problems


def main(argv: list[str]) -> int:
    bad = 0
    for folder in TITLE:
        for path in sorted((ROOT / folder).glob("[0-9][0-9]-*.qmd")):
            if argv and path.name[:2] not in argv:
                continue
            problems = check(path)
            if folder == "zh" and problems == ["no box"]:
                continue                       # the Chinese pages follow in a sync pass
            bad += bool(problems)
            print(f"{folder}/{path.stem}:", "ok" if not problems else "; ".join(problems))
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
