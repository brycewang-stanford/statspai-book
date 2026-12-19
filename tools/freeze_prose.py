"""Carry a prose-only edit of a page into its frozen results.

`execute: freeze: auto` keeps each page's executed markdown in
_freeze/<dir>/<stem>/execute-results/html.json, under a hash that is the md5
of the .qmd. Any edit of the .qmd, even a sentence, changes the hash, and the
next full render (and CI) runs the whole page again. For an edit that touches
no code cell, the frozen markdown can take the same edit instead: its prose is
the .qmd's prose, word for word.

    python tools/freeze_prose.py chapters/25-synthetic-control.qmd [...]
        [--base REV]    the version the freeze was made from (default HEAD)
        [--check]       report what would change, write nothing

Compares each page with its version at REV paragraph by paragraph (blank-line
separated). Inserted paragraphs are put into the frozen markdown after the
paragraph that precedes them (or before the one that follows, when the one
before is a code cell); changed and deleted paragraphs are changed or deleted
there. A paragraph used as an anchor must occur in the frozen markdown as
often as in the page (a tab heading such as "## Stata" repeats, and its n-th
occurrence is then the n-th in both), and an edited paragraph may not be part
of a code cell; otherwise nothing is written and the page has to be rendered
on its own. At the end every paragraph of the edited page is looked up in the
new markdown, in order.
Finally the hash is set to the md5 of the edited .qmd.
"""

from __future__ import annotations

import difflib
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def paragraphs(text: str) -> list[str]:
    """Blank-line separated blocks, with fenced code cells kept whole."""
    out, cur, fence = [], [], None
    for line in text.split("\n"):
        stripped = line.lstrip()
        if fence is None and stripped.startswith("```"):
            fence = stripped[: len(stripped) - len(stripped.lstrip("`"))]
        elif fence is not None and stripped.startswith(fence) and stripped.strip("`") == "":
            cur.append(line)
            out.append("\n".join(cur))
            cur, fence = [], None
            continue
        if fence is None and line.strip() == "":
            if cur:
                out.append("\n".join(cur))
                cur = []
            continue
        cur.append(line)
    if cur:
        out.append("\n".join(cur))
    return out


def is_cell(par: str) -> bool:
    return par.lstrip().startswith("```{")


def patch(page: Path, base: str, check: bool) -> bool:
    rel = page.resolve().relative_to(ROOT)
    frozen = ROOT / "_freeze" / rel.parent / rel.stem / "execute-results" / "html.json"
    if not frozen.is_file():
        print(f"{rel}: no frozen results (a page without code); nothing to do")
        return True
    old = subprocess.run(["git", "show", f"{base}:{rel.as_posix()}"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout
    new_text = page.read_text()
    data = json.loads(frozen.read_text())
    if data["hash"] != hashlib.md5(old.encode()).hexdigest():
        print(f"{rel}: the freeze was not made from {base}'s version of the page")
        return False
    md = data["result"]["markdown"]
    a, b = paragraphs(old), paragraphs(new_text)

    def places(par: str, text: str) -> list[int]:
        """Where the paragraph stands in the text as a paragraph of its own."""
        return [m.start(1) for m in re.finditer(r"(?:\A|(?<=\n\n))(" + re.escape(par) + r")(?=\n\n|\n*\Z)", text)]

    def locate(i: int) -> int:
        par = a[i]
        if md.count(par) == 1:
            return md.find(par)
        found = places(par, md)
        return found[a[:i].count(par)] if len(found) == a.count(par) else -1

    edits: list[tuple[int, int, str]] = []   # (start, end, replacement) in md
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        if any(is_cell(p) for p in a[i1:i2] + b[j1:j2]):
            print(f"{rel}: the edit touches a code cell; render the page instead")
            return False
        added = "\n\n".join(b[j1:j2])
        if tag == "replace" and i1 == 0 and i2 == 1 and j2 - j1 == 1 \
                and a[0].startswith("---\n") and b[j1].startswith("---\n") and md.startswith("---\n"):
            # The front matter: the freeze may hold an older copy of it
            # (an earlier sync changed only the .qmd), so replace it whole.
            edits.append((0, md.index("\n---", 3) + 4, b[j1]))
            continue
        if tag in ("replace", "delete"):
            start = locate(i1)
            span = "\n\n".join(a[i1:i2])
            if start < 0 or md[start:start + len(span)] != span:
                print(f"{rel}: cannot find the edited text in the freeze: {a[i1][:70]!r}")
                return False
            end = start + len(span)
            if tag == "delete":       # take one paragraph break with it
                end = end + 2 if md[end:end + 2] == "\n\n" else end
            edits.append((start, end, added))
            continue
        # insert
        if i1 > 0 and not is_cell(a[i1 - 1]) and locate(i1 - 1) >= 0:
            at = locate(i1 - 1) + len(a[i1 - 1])
            edits.append((at, at, "\n\n" + added))
        elif i1 < len(a) and not is_cell(a[i1]) and locate(i1) >= 0:
            at = locate(i1)
            edits.append((at, at, added + "\n\n"))
        else:
            print(f"{rel}: no unique prose paragraph next to the insertion before {b[j1][:70]!r}")
            return False
    edits.sort()
    for (s1, e1, _), (s2, _, _) in zip(edits, edits[1:]):
        if s2 < e1:
            print(f"{rel}: overlapping edits; render the page instead")
            return False
    for start, end, text in reversed(edits):
        md = md[:start] + text + md[end:]
    at = 0
    for par in b:
        if is_cell(par) or par.startswith("---\n"):
            continue
        at = md.find(par, at)
        if at < 0:
            # an older freeze may lack a paragraph already; only a new one counts
            if par not in a:
                print(f"{rel}: an edited paragraph is missing or out of order in the result: {par[:70]!r}")
                return False
            at = 0
            continue
        at += len(par)
    print(f"{rel}: {len(edits)} edit(s) carried into the freeze")
    if not check:
        data["result"]["markdown"] = md
        data["hash"] = hashlib.md5(new_text.encode()).hexdigest()
        frozen.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n"
                          if frozen.read_text().endswith("\n") else json.dumps(data, indent=2, ensure_ascii=False))
    return True


def main(argv: list[str]) -> int:
    base, check, pages = "HEAD", False, []
    it = iter(argv)
    for arg in it:
        if arg == "--base":
            base = next(it)
        elif arg == "--check":
            check = True
        elif arg in ("-h", "--help"):
            print(__doc__)
            return 0
        else:
            pages.append(Path(arg))
    if not pages:
        print(__doc__)
        return 2
    ok = all([patch(p, base, check) for p in pages])
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
