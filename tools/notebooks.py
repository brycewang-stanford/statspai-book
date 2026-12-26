"""Build the book's Jupyter notebooks: the code of every page, in order.

    python tools/notebooks.py            # write notebooks/ (committed)
    python tools/notebooks.py --check    # exit 1 if notebooks/ is out of date
    python tools/notebooks.py --out DIR  # write the notebooks into DIR instead

Each English chapter or appendix with Python code becomes
``notebooks/<stem>.ipynb``; each Chinese page becomes
``notebooks/zh/<stem>.ipynb``. A notebook holds the page's Python cells, its
Stata and R (and shell/config) blocks as Markdown, the section headings, and the
exercise statements; the prose stays in the online book, which the first
cell links to. Interactive (OJS) figures run only on the web page.

As a Quarto post-render hook (see ``_quarto.yml``) it writes the notebooks
into the rendered site as well and adds "Jupyter notebook" and "Open in
Colab" links beside "Edit this page" on each page that has one.
Standard library only.
"""

from __future__ import annotations

import ast
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://brycewang-stanford.github.io/statspai-book/"
REPO = "brycewang-stanford/statspai-book"
# Colab opens the notebooks the publish workflow writes to gh-pages, which are
# always built from the source that was rendered.
COLAB = f"https://colab.research.google.com/github/{REPO}/blob/gh-pages/notebooks/"
BOOK = {"en": "Causal Inference with AI Agents",
        "zh": "用 AI 智能体做因果推断"}
REF_WORDS = {"en": {"fig": "Figure", "tbl": "Table", "sec": "Section",
                    "eq": "Equation", "exr": "Exercise"},
             "zh": {"fig": "图", "tbl": "表", "sec": "节", "eq": "式",
                    "exr": "习题"}}
TEXT = {
    "en": {
        "intro": "The code of this {kind} of *{book}*, cell by cell. The text, the "
                 "figures and the interactive versions are in the online book: "
                 "[{title}]({url}).",
        "chapter": "chapter", "appendix": "appendix",
        "install": "# Built with Python 3.12 and StatsPAI 1.64.0 (requirements.txt in the\n"
                   "# book's repository). In Colab or a fresh environment, uncomment:\n"
                   "# %pip install statspai==1.64.0",
        "not_run": "# Shown in the book but not run there.",
        "chdir": "# Some cells read the book's own .qmd files, so this notebook runs inside a\n"
                 "# clone of the book's repository, from its {top}/ folder. In Colab, first run\n"
                 "# !git clone --depth 1 https://github.com/{repo}",
        "exercises": "Exercises", "solution": "Solution",
        "figure": "Figure", "table": "Table", "stata": "Stata", "r": "R",
        "shell": "Shell", "config": "Configuration",
    },
    "zh": {
        "intro": "《{book}》本{kind}的代码，按书中顺序排列。正文、图形和交互图见在线版："
                 "[{title}]({url})。",
        "chapter": "章", "appendix": "附录",
        "install": "# 本书使用 Python 3.12 和 StatsPAI 1.64.0 构建（见本书仓库的 requirements.txt）。\n"
                   "# 在 Colab 或新环境中运行时，去掉下一行的注释：\n"
                   "# %pip install statspai==1.64.0",
        "not_run": "# 书中展示但未运行的代码。",
        "chdir": "# 有些单元格会读取本书自己的 .qmd 文件，因此本笔记本需要在本书仓库的克隆中、\n"
                 "# 从其 {top}/ 文件夹运行。在 Colab 中请先运行\n"
                 "# !git clone --depth 1 https://github.com/{repo}",
        "exercises": "习题", "solution": "解答",
        "figure": "图", "table": "表", "stata": "Stata", "r": "R",
        "shell": "命令行", "config": "配置",
    },
}
# Fenced blocks that are code a reader would type; ```text (program output)
# and ```markdown (prose templates) stay in the book.
SHOWN = {"stata": "stata", "r": "r", "bash": "shell", "json": "config", "toml": "config"}
FENCE = re.compile(r"^(`{3,})\s*(\{?)([\w-]*)\}?\s*$")
HEADING = re.compile(r"^(#{1,4})\s+(.*?)\s*$")
ATTRS = re.compile(r"\s*\{[^{}]*\}\s*$")
REF = re.compile(r"(?<![\w@])@((fig|tbl|sec|eq|exr)-[\w-]+)")
READS_BOOK = re.compile(r"""glob\(\s*f?["'][^"']*\.qmd""")
LABEL_DEFS = [re.compile(r"\{#((?:sec|eq|exr|fig|tbl)-[\w-]+)"),
              re.compile(r"^#\| label:\s*((?:fig|tbl)-[\w-]+)", re.M)]


def book_pages() -> list[tuple[str, str, str]]:
    """(lang, source path, number) for every page in _quarto.yml, in order."""
    pages, appendix = [], False
    for line in (ROOT / "_quarto.yml").read_text(encoding="utf-8").splitlines():
        if line.strip() == "appendices:":
            appendix = True
        m = re.match(r"\s*-\s+(?:part:\s+)?((chapters|zh)/[^\s]+\.qmd)\s*$", line)
        if not m:
            continue
        path, top = m.group(1), m.group(2)
        stem = Path(path).stem
        if not re.match(r"\d\d-|[A-Z]-", stem):   # part pages, contents
            continue
        if top == "zh":
            pages.append(("zh", path, ""))
        elif appendix:
            pages.append(("en", path, stem[0]))
        else:
            pages.append(("en", path, str(int(stem[:2]))))
    return pages


def label_pages() -> dict[str, str]:
    """Cross-reference label -> page path (relative to the site root)."""
    where = {}
    for top in ("chapters", "zh"):
        for qmd in sorted((ROOT / top).glob("*.qmd")):
            text = qmd.read_text(encoding="utf-8")
            for pat in LABEL_DEFS:
                for lab in pat.findall(text):
                    where.setdefault(lab, f"{top}/{qmd.stem}.html")
    return where


def page_url(path: str) -> str:
    return SITE + str(Path(path).with_suffix(".html"))


def plain(text: str, lang: str, where: dict[str, str]) -> str:
    """Markdown from the book made readable outside Quarto."""
    def ref(m):
        lab = m.group(1)
        word = REF_WORDS[lang][m.group(2)]
        page = where.get(lab)
        return f"[{word}]({SITE}{page}#{lab})" if page else word
    text = REF.sub(ref, text)
    text = re.sub(r"\[(-?@[\w:.-]+(?:;\s*-?@[\w:.-]+)*)\]",
                  lambda m: "(" + m.group(1).replace("@", "") + ")", text)
    text = re.sub(r"(?<![\w@`])@([A-Za-z][\w:-]*\d{4}\w*)", r"\1", text)
    text = re.sub(r"\{(?:\.|#)[^{}]*\}", "", text)
    text = re.sub(r"\[([^\]]+)\]\((?!https?:)([\w./-]+)\.qmd(#[\w-]+)?\)",
                  lambda m: f"[{m.group(1)}]({SITE}{_site_path(m.group(2))}.html"
                            f"{m.group(3) or ''})", text)
    return text.strip()


_CURRENT = {"dir": "chapters"}


def _site_path(rel: str) -> str:
    """A relative .qmd link target, resolved against the page being built."""
    parts = (Path(_CURRENT["dir"]) / rel).parts
    out = []
    for p in parts:
        if p == "..":
            if out:
                out.pop()
        elif p != ".":
            out.append(p)
    return "/".join(out)


def strip_ojs_define(code: str) -> str:
    """Remove ojs_define(...) calls, which feed the web page's interactive figures."""
    if "ojs_define" not in code:
        return code
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return code
    drop = set()
    for node in ast.walk(tree):
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                and isinstance(node.value.func, ast.Name)
                and node.value.func.id == "ojs_define"):
            drop.update(range(node.lineno, node.end_lineno + 1))
    lines = [l for i, l in enumerate(code.splitlines(), 1) if i not in drop]
    return "\n".join(lines)


def first_sentence(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip().strip('"').strip("'")
    m = re.match(r"(.+?[.!?。！？])(\s|$)", text)
    s = m.group(1) if m else text
    return s if len(s) <= 160 else s[:157].rstrip() + "..."


def python_cell(body: list[str], lang: str, where: dict[str, str],
                plain_fence: bool) -> str | None:
    opts, i = {}, 0
    while i < len(body) and body[i].startswith("#|"):
        m = re.match(r"#\|\s*([\w-]+):\s*(.*)", body[i])
        if m:
            opts[m.group(1)] = m.group(2).strip()
        i += 1
    code = strip_ojs_define("\n".join(body[i:]).strip("\n"))
    if not re.sub(r"(?m)^\s*#.*$", "", code).strip():
        return None
    head = []
    t = TEXT[lang]
    for key, word in (("fig-cap", t["figure"]), ("tbl-cap", t["table"])):
        if opts.get(key):
            cap = plain(first_sentence(opts[key]), lang, where)
            cap = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cap)
            head.append(f"# {word}: {cap}")
    if plain_fence or opts.get("eval") == "false":
        head.append(t["not_run"])
    return "\n".join(head + [code])


def md(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source}


def code(source: str) -> dict:
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": source}


def build(lang: str, path: str, number: str, where: dict[str, str]) -> dict | None:
    _CURRENT["dir"] = str(Path(path).parent)
    text = (ROOT / path).read_text(encoding="utf-8")
    text = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
    lines = text.splitlines()
    t = TEXT[lang]
    cells: list[dict] = []
    title = None
    divs: list[str] = []          # open fenced divs, by their attribute text
    pending_md: list[str] = []    # exercise statement lines being collected
    n_code = 0
    i = 0

    def inside(word: str) -> bool:
        return any(word in d for d in divs)

    def flush():
        if pending_md:
            body = plain("\n".join(pending_md), lang, where)
            if body:
                cells.append(md(body))
            pending_md.clear()

    while i < len(lines):
        line = lines[i]
        fence = FENCE.match(line)
        if fence:
            ticks, braced, kind = fence.groups()
            j = i + 1
            while j < len(lines) and not lines[j].startswith(ticks):
                j += 1
            body = lines[i + 1:j]
            i = j + 1
            if inside(".interactive"):
                continue
            if kind == "python":
                src = python_cell(body, lang, where, plain_fence=not braced)
                if src:
                    flush()
                    cells.append(code(src))
                    n_code += 1
            elif not braced and kind in SHOWN and not inside(".callout"):
                flush()
                label = t[SHOWN[kind]]
                cells.append(md(f"*{label}:*\n\n```{kind}\n" + "\n".join(body) + "\n```"))
            continue
        if line.startswith(":::"):
            rest = line.lstrip(":").strip()
            if rest:
                divs.append(rest)
            elif divs:
                closed = divs.pop()
                if closed.startswith("{#exr-"):
                    flush()
            i += 1
            continue
        h = HEADING.match(line)
        if h and not inside(".panel-tabset"):
            level, head = len(h.group(1)), ATTRS.sub("", h.group(2))
            if level == 1 and title is None:
                title = head
            elif divs and divs[-1].startswith("{#exr-"):
                flush()
                pending_md.append(f"### {plain(head, lang, where)}")
            elif not inside(".callout"):
                flush()
                cells.append(md("#" * level + " " + plain(head, lang, where)))
            i += 1
            continue
        if divs and divs[-1].startswith("{#exr-"):
            pending_md.append(line)
        i += 1
    flush()
    if n_code == 0:
        return None

    stem = Path(path).stem
    kind = t["appendix"] if number.isalpha() or stem[0].isalpha() else t["chapter"]
    if lang == "en":
        heading = (f"Appendix {number}. {title}" if number.isalpha()
                   else f"Chapter {number}. {title}")
    else:
        heading = title
    colab = f"{COLAB}{'zh/' if lang == 'zh' else ''}{stem}.ipynb"
    badge = (f"[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)]"
             f"({colab})")
    intro = t["intro"].format(kind=kind, book=BOOK[lang], title=title, url=page_url(path))
    head = [md(f"# {heading}\n\n{intro}\n\n{badge}"), code(t["install"])]
    if any(c["cell_type"] == "code" and READS_BOOK.search(c["source"]) for c in cells):
        top = Path(path).parent.name
        up = "../../" if lang == "zh" else "../"   # from notebooks/ or notebooks/zh/
        head.append(code(t["chdir"].format(top=top, repo=REPO) + "\n" + (
            "import os\n"
            "from pathlib import Path\n\n"
            f'for _d in [Path("{up}{top}"), Path("statspai-book/{top}")]:\n'
            "    if _d.is_dir():\n"
            "        os.chdir(_d)\n"
            "        break\n"
            "print(Path.cwd())")))
    cells = head + cells
    for c in cells:   # nbformat stores source as a list of lines
        c["source"] = c["source"].splitlines(keepends=True)
    return {"cells": cells,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                        "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def dumps(nb: dict) -> str:
    return json.dumps(nb, ensure_ascii=False, indent=1) + "\n"


def notebooks() -> dict[str, tuple[str, str | None]]:
    """Notebook path (relative to the notebooks folder) -> (text, page path)."""
    where = label_pages()
    out, heads = {}, {}
    for lang, path, number in book_pages():
        nb = build(lang, path, number, where)
        if nb:
            name = ("zh/" if lang == "zh" else "") + Path(path).stem + ".ipynb"
            out[name] = (dumps(nb), path)
            heads[name] = nb["cells"][0]["source"][0].lstrip("# ").strip()
    out["README.md"] = (readme(heads), None)
    return out


def readme(heads: dict[str, str]) -> str:
    """The index of notebooks/, one row per chapter."""
    rows = []
    for name, head in heads.items():
        if name.startswith("zh/"):
            continue
        zh = "zh/" + name
        cells = [head, f"[English]({name}) · [Colab]({COLAB}{name})"]
        cells.append(f"[中文]({zh}) · [Colab]({COLAB}{zh})" if zh in heads else "")
        rows.append("| " + " | ".join(cells) + " |")
    return "\n".join([
        "# Notebooks",
        "",
        "The code of every chapter and appendix of *Causal Inference with AI Agents*,",
        "one Jupyter notebook per page, in the order the book runs it. The notebooks",
        "hold the code, the section headings and the exercises; the text, the figures",
        f"and the interactive versions are in the [online book]({SITE}).",
        "Chinese notebooks (`zh/`) carry the Chinese edition's comments and labels.",
        "",
        "The book was built with Python 3.12 and StatsPAI 1.64.0",
        "(`pip install -r ../requirements.txt`). In Colab, uncomment the",
        "`%pip install` line at the top of a notebook. Cells marked",
        "\"Shown in the book but not run there\" write data files for the Stata and R",
        "examples, or repeat a call beside them. The Stata and R code appears as",
        "Markdown.",
        "",
        "These files are generated by `tools/notebooks.py` from the `.qmd` sources;",
        "edit the sources, not the notebooks.",
        "",
        "| Chapter | Notebook | 中文笔记本 |",
        "|---|---|---|",
        *rows,
        "",
    ])


def write(dest: Path, books: dict[str, tuple[str, str | None]]) -> None:
    for name, (text, _) in books.items():
        target = dest / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists() or target.read_text(encoding="utf-8") != text:
            target.write_text(text, encoding="utf-8")
    for old in owned(dest):
        if str(old.relative_to(dest)) not in books:
            old.unlink()


def owned(dest: Path) -> list[Path]:
    """The files of a notebooks folder that this script writes."""
    return list(dest.glob("*.ipynb")) + list(dest.glob("zh/*.ipynb")) + list(dest.glob("README.md"))


def link_pages(site: Path, books: dict[str, tuple[str, str | None]]) -> None:
    """Add the notebook links to each rendered page that has a notebook."""
    for name, (_, path) in books.items():
        if path is None:
            continue
        page = site / Path(path).with_suffix(".html")
        if not page.exists():
            continue
        html = page.read_text(encoding="utf-8")
        if "toc-action-notebook" in html:
            continue
        zh = name.startswith("zh/")
        items = (f'<li><a href="../notebooks/{name}" download class="toc-action '
                 f'toc-action-notebook"><i class="bi bi-journal-code"></i>'
                 f'{"Jupyter 笔记本" if zh else "Jupyter notebook"}</a></li>'
                 f'<li><a href="{COLAB}{name}" class="toc-action toc-action-notebook">'
                 f'<i class="bi empty"></i>{"在 Colab 中打开" if zh else "Open in Colab"}'
                 f'</a></li>')
        new = html.replace('<div class="toc-actions"><ul>',
                           '<div class="toc-actions"><ul>' + items, 1)
        if new != html:
            page.write_text(new, encoding="utf-8")


def main(argv: list[str]) -> int:
    books = notebooks()
    if "--check" in argv:
        dest = ROOT / "notebooks"
        stale = [n for n, (t, _) in books.items()
                 if not (dest / n).exists() or (dest / n).read_text(encoding="utf-8") != t]
        extra = [str(p.relative_to(dest)) for p in owned(dest)
                 if str(p.relative_to(dest)) not in books]
        for n in stale + extra:
            print(f"out of date: notebooks/{n}")
        if stale or extra:
            print("Run `python tools/notebooks.py` and commit notebooks/.")
        return 1 if stale or extra else 0
    if "--out" in argv:
        write(Path(argv[argv.index("--out") + 1]), books)
        return 0
    site = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR")
    if site:   # running as Quarto's post-render hook
        site = ROOT / site if not Path(site).is_absolute() else Path(site)
        write(site / "notebooks", books)
        link_pages(site, books)
        return 0
    write(ROOT / "notebooks", books)
    print(f"{len(books) - 1} notebooks in notebooks/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
