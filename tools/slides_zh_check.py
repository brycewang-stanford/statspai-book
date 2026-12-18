"""Compare each Chinese deck slides/zh/week-NN.qmd with its English original.

The translation must keep the slides, their order and classes, the pauses, the
speaker notes, the figures, the links, the tables and the formulas; and it must
not leave English prose behind. Usage: python tools/slides_zh_check.py [NN ...]
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[一-鿿]")


def skeleton(text: str) -> dict:
    lines = text.splitlines()
    body, fence = [], False
    for line in lines:
        if line.startswith("```"):
            fence = not fence
            continue
        if not fence:
            body.append(line)
    return {
        "slides": [re.sub(r"^## .*?(\{.*\})?$", r"## \1", l) for l in body if l.startswith("## ")],
        "divs": [l.strip() for l in body if l.strip().startswith(":::")],
        "pauses": sum(l.strip() == ". . ." for l in body),
        "figures": re.findall(r"!\[[^\]]*\]\(([^)]+)\)", text),
        "links": len(re.findall(r"\]\((?:\.\./|https?:)[^)]+\)", text)),
        "table rows": sum(l.startswith("|") for l in body),
        "math": len(re.findall(r"\$", text)),
        "code lines": sum(1 for l in lines) - len(body),
    }


def english_left(text: str) -> list[str]:
    out, fence = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if line.startswith("```"):
            fence = not fence
            continue
        if fence or line.startswith(("---", "#|", ":::")) or CJK.search(line):
            continue
        prose = re.sub(r"`[^`]*`|\$[^$]*\$|\([^)]*\)|\{[^}]*\}|<[^>]*>|\\[a-zA-Z]+", " ", line)
        if len(re.findall(r"\b[a-zA-Z]{3,}\b", prose)) >= 4:
            out.append(f"{n}: {line.strip()[:90]}")
    return out


def main(weeks: list[str]) -> int:
    bad = 0
    for en in sorted((ROOT / "slides").glob("week-*.qmd")):
        week = en.stem.split("-")[1]
        if weeks and week not in weeks:
            continue
        zh = ROOT / "slides" / "zh" / en.name
        if not zh.exists():
            print(f"{en.name}: no translation")
            bad += 1
            continue
        a, b = skeleton(en.read_text()), skeleton(zh.read_text())
        # A chapter figure has a Chinese twin; a page of a classic paper is the same picture.
        a["figures"] = ["../" + f if f.startswith("../figures/papers/") else
                        f.replace("../chapters/", "../../zh/").replace("/fig-", "/fig-zh-") for f in a["figures"]]
        diffs = [k for k in a if a[k] != b[k]]
        left = english_left(zh.read_text())
        for k in diffs:
            print(f"{zh.name}: {k} differ\n  en: {a[k]}\n  zh: {b[k]}")
        for l in left:
            print(f"{zh.name}: English left on line {l}")
        bad += bool(diffs or left)
        if not diffs and not left:
            print(f"{zh.name}: ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
