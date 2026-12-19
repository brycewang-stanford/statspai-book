"""Run the R code of the chapters and keep its printed output true.

    python tools/r_blocks.py --data [NN ...]    make the .dta files the blocks read
    python tools/r_blocks.py [NN ...]           run the blocks, compare with the page
    python tools/r_blocks.py --write [NN ...]   run the blocks, write their output into the page
    python tools/r_blocks.py --packages         the R packages the pages use, with versions
    python tools/r_blocks.py --zh [NN ...]      compare the Chinese pages' blocks with the English ones

R is shown in the book and not run when the book is built, like Stata: a page
has ```r blocks, and the ```text block that directly follows one is what that
code prints. This script is what keeps those true. Run it after editing a
block and after any change of R or of a package. It needs R with the packages
of the "R beside Python" section of chapter 2; CI has no R and does not run it.

The blocks of a page run in order in one fresh R session, so a later block may
use what an earlier one made. Output is what the console shows without the
echoed code: printed values, warnings and messages, but no package start-up
messages. A block that prints something must have a ```text block. A block that
starts with an install command is not run.

The Chinese pages carry the same blocks with the comments translated. `--zh`
needs no R: it checks that code and output are those of the English page. Use it
in a sync pass.

The .dta files are the ones the Stata blocks open. tools/r_data.tsv lists each
with its chapter and the Python expression that gives its rows in the
chapter's own code: `--data` executes the chapter's cells and writes them to
~/.cache/statspai-book/dta/<NN>/ (elsewhere with BOOK_DTA). An expression that
starts with `@label` is taken right after that cell, before later cells change
the frame. Needs the book's Python environment; the other modes need only the
standard library.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get("BOOK_DTA", Path.home() / ".cache/statspai-book/dta"))
RECIPES = ROOT / "tools" / "r_data.tsv"
# An ```r block, and the ```text block right after it, if there is one.
BLOCK = re.compile(r"^```r\n(?P<code>.*?)^```[ \t]*$(?P<out>\n\n```text\n(?P<text>.*?)^```[ \t]*$)?",
                   re.S | re.M)

DRIVER = r"""
options(width = 78, digits = 7, scipen = 0, warn = 1, cli.num_colors = 1L, crayon.enabled = FALSE,
        useFancyQuotes = FALSE, device = function(...) grDevices::pdf(NULL))
for (.block in commandArgs(trailingOnly = TRUE)) {
  cat("\n\001", basename(.block), "\n", sep = "")
  tryCatch(
    withCallingHandlers(
      source(.block, local = globalenv(), echo = FALSE, print.eval = TRUE, encoding = "UTF-8"),
      packageStartupMessage = function(m) invokeRestart("muffleMessage"),
      message = function(m) { cat(conditionMessage(m)); invokeRestart("muffleMessage") },
      warning = function(w) {
        # not about the code: the package was built under a newer patch release of R
        if (!grepl("was built under R version", conditionMessage(w))) cat("Warning: ", conditionMessage(w), "\n", sep = "")
        invokeRestart("muffleWarning")
      }),
    error = function(e) { cat("\002", conditionMessage(e), "\n", sep = ""); quit(status = 1) })
}
"""


def pages(numbers: list[str]) -> list[Path]:
    every = sorted((ROOT / "chapters").glob("[0-9][0-9]-*.qmd"))
    return [p for p in every if not numbers or p.name[:2] in numbers]


def blocks_of(text: str) -> list[re.Match]:
    """The R blocks of a page, without the ones that install packages."""
    return [m for m in BLOCK.finditer(text) if not re.match(r"(#.*\n)*(\w+::)?install[._]", m["code"])]


def tidy(text: str) -> str:
    """Printed output without trailing blanks and outer blank lines."""
    lines = [line.rstrip() for line in text.split("\n")]
    return "\n".join(lines).strip("\n")


def run(page: Path, blocks: list[re.Match]) -> list[str] | str:
    """The output of each block, or an error message."""
    data = CACHE / page.name[:2]
    data.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        driver = Path(tmp, "driver.R")
        driver.write_text(DRIVER)
        files = []
        for i, m in enumerate(blocks):
            files.append(Path(tmp, f"block{i:02d}.R"))
            files[-1].write_text(m["code"], encoding="utf-8")
        done = subprocess.run(["Rscript", "--vanilla", str(driver), *map(str, files)], cwd=data,
                              capture_output=True, text=True, timeout=3600,
                              env={**os.environ, "NO_COLOR": "1", "LC_ALL": "en_US.UTF-8"})
    parts = re.split(r"^\x01block\d\d\.R\n", done.stdout, flags=re.M)[1:]
    if "\x02" in done.stdout or done.returncode or len(parts) != len(blocks):
        line = page.read_text()[:blocks[max(len(parts) - 1, 0)].start()].count("\n") + 1
        return f"the block at line {line} fails: " + (done.stdout.split("\x02")[-1][-900:] + done.stderr[-900:]).strip()
    return [tidy(p) for p in parts]


def check(page: Path, write: bool) -> list[str]:
    text = page.read_text(encoding="utf-8")
    blocks = blocks_of(text)
    if not blocks:
        return []
    printed = run(page, blocks)
    if isinstance(printed, str):
        return [printed]
    problems, pieces, at = [], [], 0
    for m, new in zip(blocks, printed):
        if new != tidy(m["text"] or ""):
            line = text[:m.start()].count("\n") + 1
            problems.append(f"line {line}: the output differs; the code prints:\n{new}")
        pieces += [text[at:m.start()], "```r\n", m["code"], "```"]
        if new:
            pieces += ["\n\n```text\n", new, "\n```"]
        at = m.end()
    if write and problems:
        if page.read_text(encoding="utf-8") != text:
            return ["the page was edited while its code ran; run this again"]
        page.write_text("".join(pieces) + text[at:], encoding="utf-8")
        return [f"{len(problems)} output(s) written"]
    return problems


def packages() -> None:
    used: dict[str, set[str]] = {}
    for page in pages([]):
        for m in blocks_of(page.read_text(encoding="utf-8")):
            for name in re.findall(r"library\((\w[\w.]*)\)|(\w[\w.]*)::\w", m["code"]):
                used.setdefault(name[0] or name[1], set()).add(page.name[:2])
    script = ("cat(R.version.string, '\\n'); for (p in commandArgs(TRUE)) "
              "cat(p, as.character(packageVersion(p)), '\\n')")
    found = subprocess.run(["Rscript", "--vanilla", "-e", script, *sorted(used, key=str.lower)],
                           capture_output=True, text=True, check=True).stdout.splitlines()
    print(found[0])
    for line in found[1:]:
        print(f"{line.strip():<32} chapters {', '.join(sorted(used[line.split()[0]]))}")


def code_only(code: str) -> str:
    """R code without its comments, which the Chinese pages translate."""
    lines = [re.sub(r"(^|\s)#(?=\s).*$", "", line).rstrip() for line in code.split("\n")]
    return "\n".join(line for line in lines if line)


def compare_zh(page: Path) -> list[str]:
    """Where the R blocks of the Chinese page differ from those of the English one."""
    chinese = ROOT / "zh" / page.name
    english, other = (list(BLOCK.finditer(p.read_text(encoding="utf-8"))) for p in (page, chinese))
    if len(english) != len(other):
        return [f"{len(english)} block(s) in English, {len(other)} in Chinese"]
    return [f"block {i}: the {what} differs" for i, (a, b) in enumerate(zip(english, other), 1)
            for what, x, y in (("code", code_only(a["code"]), code_only(b["code"])),
                               ("output", tidy(a["text"] or ""), tidy(b["text"] or ""))) if x != y]


def to_dta(frame, path: Path) -> None:
    """Write a frame, with the column types Stata does not have turned into ones it has."""
    import pandas as pd
    frame = frame.copy()
    for name, column in frame.items():
        if pd.api.types.is_bool_dtype(column):
            frame[name] = column.astype("int8")
        elif pd.api.types.is_extension_array_dtype(column.dtype) and pd.api.types.is_numeric_dtype(column):
            frame[name] = column.astype("float64")
        elif not pd.api.types.is_numeric_dtype(column):
            frame[name] = column.astype(object).where(column.notna(), "").astype(str)
    frame.to_stata(path, write_index=False, version=118)


def make_data(numbers: list[str]) -> int:
    """Run a chapter's Python cells and write the .dta files listed for it."""
    recipes: dict[str, list[tuple[str, str, str]]] = {}
    for line in RECIPES.read_text().splitlines():
        if line and not line.startswith("#"):
            number, name, expression = line.split("\t")
            label, _, rest = expression.partition(" ") if expression.startswith("@") else ("", "", expression)
            recipes.setdefault(number, []).append((name, label.lstrip("@"), rest))
    todo = [n for n in sorted(recipes) if not numbers or n in numbers]
    if len(todo) > 1:                       # one interpreter per chapter
        return max(subprocess.run([sys.executable, __file__, "--data", n]).returncode for n in todo)
    for number in todo:
        import matplotlib
        matplotlib.use("Agg")
        import warnings
        import matplotlib.pyplot as plt
        from IPython.core.interactiveshell import InteractiveShell
        warnings.filterwarnings("ignore", message=".*non-interactive.*")
        out = CACHE / number
        out.mkdir(parents=True, exist_ok=True)
        page = pages([number])[0]
        os.chdir(page.parent)
        shell = InteractiveShell.instance()
        shell.user_ns["ojs_define"] = lambda **_: None
        waiting = list(recipes[number])

        def save(done: str) -> None:
            for item in list(waiting):
                name, label, expression = item
                if label == done:
                    to_dta(eval(expression, shell.user_ns), out / f"{name}.dta")
                    waiting.remove(item)
                    print(f"{number}: {name}.dta", flush=True)

        for cell in re.findall(r"^```\{python\}\n(.*?)^```\s*$", page.read_text(), re.S | re.M):
            if not waiting:
                break
            label = re.search(r"^#\| label: (\S+)", cell, re.M)
            label = label[1] if label else ""
            if re.search(r"^#\| eval: false", cell, re.M) or label.startswith("ex-"):
                continue
            result = shell.run_cell(cell, silent=True)
            plt.close("all")
            if result.error_in_exec or result.error_before_exec:
                print(f"{number}: the cell {label} fails")
                return 1
            if label:
                save(label)
        save("")
        if waiting:
            print(f"{number}: no such cell:", ", ".join(w[1] for w in waiting))
            return 1
    return 0


def main(argv: list[str]) -> int:
    numbers = [a for a in argv if not a.startswith("-")]
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if "--packages" in argv:
        packages()
        return 0
    if "--data" in argv:
        return make_data(numbers)
    if "--zh" in argv:
        found = {p.stem: compare_zh(p) for p in pages(numbers)}
        for stem, problems in found.items():
            print("\n".join(f"zh/{stem}: {x}" for x in problems), end="\n" if problems else "")
        print(f"{len(found)} Chinese page(s) compared, {sum(map(bool, found.values()))} with differences")
        return int(any(found.values()))
    bad = 0
    for page in pages(numbers):
        problems = check(page, "--write" in argv)
        count = len(blocks_of(page.read_text(encoding="utf-8")))
        if count:
            print(f"{page.stem}: {count} block(s), " + ("ok" if not problems else "\n".join(problems)), flush=True)
        bad += bool(problems)
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
