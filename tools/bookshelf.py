"""Write Appendix H, the annotated bookshelf, from tools/bookshelf.tsv.

    python tools/bookshelf.py            # write chapters/H-bookshelf.qmd and zh/H-bookshelf.qmd
    python tools/bookshelf.py --check    # exit 1 if a page is out of date
    python tools/bookshelf.py --links    # ask every free-text address whether it still answers

One row per book, tab-separated, in the order of the page: subject, slug (the
book's folder in the library), authors (separated by "; "), title, edition,
year, free_url, take_en, take_zh, chapters. free_url holds the author's or
publisher's own copy and nothing else: one address, or "label=address" pairs
separated by "; ". The groups, their introductions and the table "If you read
only one" are below. Edit the .tsv or this file, never the pages.
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "tools" / "bookshelf.tsv"
LIBRARY = "https://github.com/brycewang-stanford/awesome-econometric-books-with-code"
FOLDER = LIBRARY + "/tree/main/books/"
# The English commit the prose of the Chinese page follows.
ZH_SOURCE = "24ea145e"

# subject: English heading, English introduction, Chinese heading, Chinese introduction
SUBJECTS = {
    "first": (
        "First books",
        "One of these is enough. Take Cameron if the mathematics worries you, Wooldridge for a year's course, "
        "and Gelman, Hill and Vehtari if you have run regressions for years and want to know what they said.",
        "入门教材",
        "这一组读一本就够。担心数学，选 Cameron；要学一整年的课程，选 Wooldridge；"
        "如果做回归已经多年，想弄清它们究竟说了什么，就选 Gelman、Hill 和 Vehtari。"),
    "software": (
        "Companions and software",
        "Six of these books work through a textbook of the first group in Python, R or Julia. "
        "The others are about the program itself: data, precision, likelihoods.",
        "配套读本与软件",
        "其中六本用 Python、R 或 Julia 把第一组的某本教材做一遍，其余几本讲的是程序本身：数据、精度和似然函数。"),
    "design": (
        "Experiments and the evaluation of programmes",
        "Begin with Gertler and co-authors if a programme is about to start, and with Gerber and Green if you will run the lottery yourself.",
        "实验与项目评估",
        "如果有一个项目即将启动，从 Gertler 等人的书开始；如果抽签由你自己来做，从 Gerber 和 Green 开始。"),
    "causal": (
        "Courses in causal inference",
        "All of them teach several designs. The first half of the list asks for little beyond regression; "
        "Ding, Hernán and Robins, and Imbens and Rubin ask for more time and repay it with definitions that hold.",
        "因果推断教程",
        "这些书都讲多种设计。前半部分只要求学过回归；Ding、Hernán 和 Robins、Imbens 和 Rubin 这几本要花更多时间，"
        "换来的是站得住的定义。"),
    "single": (
        "One design at a time",
        "Open these once you know which design you have. They follow the order of our chapters, from graphs to mediation.",
        "专讲一种设计",
        "已经知道自己用哪种设计之后再打开这些书。排列顺序与本书各章一致，从因果图到中介。"),
    "ml": (
        "Prediction, and effects that lean on it",
        "Learn what a prediction error is from James and co-authors first; the other four assume it.",
        "预测，以及依靠预测的效应估计",
        "先从 James 等人的书里弄懂什么是预测误差，另外四本都以此为前提。"),
    "graduate": (
        "Graduate econometrics",
        "Reference books, to be consulted a chapter at a time. Verbeek is the shortest way in; "
        "Cameron and Trivedi's two volumes are the ones to keep beside Stata.",
        "研究生计量经济学",
        "这些是参考书，用到哪一章就查哪一章。入门最快的是 Verbeek；用 Stata 时，手边适合放 Cameron 和 Trivedi 的两部书。"),
    "outcomes": (
        "Outcomes with a shape: yes or no, ratings, counts, costs, choices",
        "The first three teach how to read a model, and the rest are arranged by outcome. "
        "[Chapter 36](@@36) is our own account of the subject.",
        "结果变量有自己的形状：是与否、评分、计数、费用、选择",
        "前三本教怎样解读模型，其余按结果变量的类型排列。本书[第 36 章](@@36)专讲这个题目。"),
    "panels": (
        "Many units: panels, levels, places",
        "Four books on units followed over time or nested in groups, two on units that have neighbours, "
        "and one on units judged against each other.",
        "许多单位：面板、层级与地理位置",
        "四本讲随时间追踪的单位或嵌套在组里的单位，两本讲有邻居的单位，一本讲相互评比的单位。"),
    "time": (
        "Time series and macroeconomics",
        "Read some of these before you draw a conclusion from one series and one date, the subject of [chapter 37](@@37). "
        "Start with forecasting: it is the part of the field where you are told that you were wrong.",
        "时间序列与宏观经济",
        "在根据一个序列和一个日期下结论之前，先读其中几本；那正是[第 37 章](@@37)的题目。"
        "从预测读起，因为在这个领域里，只有预测会告诉你错了。"),
    "bayes": (
        "Bayesian econometrics",
        "Ramírez-Hassan is free and covers the most models. Thompson is the one to read before trusting a sampler, "
        "your own or an agent's.",
        "贝叶斯计量经济学",
        "Ramírez-Hassan 的书免费，涵盖的模型也最多。在信任一个抽样程序之前，无论是你写的还是智能体写的，先读 Thompson。"),
    "finance": (
        "Finance",
        "Useful outside finance too, because returns show plainly what other data hide: dependence across units, "
        "heavy tails, and searches that find something every time.",
        "金融",
        "对金融以外的读者也有用，因为收益数据把别处看不清的东西摆在明面上：单位之间的相依、厚尾，以及每次都能搜出点什么的搜索。"),
}

# If you read only one: folder, the problem in English, the problem in Chinese
READ_ONE = [
    ("wooldridge-introductory-econometrics", "You need a first course", "需要一门入门课"),
    ("gelman-hill-vehtari-ros", "You run regressions and are not sure what they say", "会做回归，却说不准它说了什么"),
    ("the-effect", "You have a question and no design yet", "有了问题，还没有研究设计"),
    ("gerber-green-field-experiments", "You are planning a field experiment", "正在筹划一项实地实验"),
    ("causal-inference-what-if", "Treatment changes over time, or people drop out", "处理随时间变化，或者有人中途退出"),
    ("rosenbaum-design-observational-studies", "A referee asks about the confounder you did not measure", "审稿人追问那个没有测量的混杂因素"),
    ("causalml-book", "You have hundreds of controls", "有几百个控制变量"),
    ("practical-introduction-rd", "A cutoff decides who is treated", "由一条分数线决定谁受处理"),
    ("de-chaisemartin-dhaultfoeuille-did", "A policy arrived at different times or in different doses", "政策到来的时间不同，或者力度不同"),
    ("rabe-hesketh-skrondal-multilevel", "Your units sit inside groups", "研究单位嵌套在组里"),
    ("cameron-trivedi-count-data", "The outcome is a count with many zeros", "结果是计数，而且有许多零"),
    ("hyndman-fpp-pythonic", "You have one series and must say what would have happened", "只有一个序列，却要说出本来会怎样"),
]

ZH_TITLES = {"chen-econometrics-stata": ("计量经济学及Stata应用", "陈强")}
ZH_LABELS = {"Chapters 1 to 4": "第 1–4 章", "Foundations": "基础篇", "Extensions": "扩展篇"}

EN_HEAD = f"""# A Hundred Books, and What to Take from Each {{#sec-bookshelf}}

<!-- generated by tools/bookshelf.py from tools/bookshelf.tsv -->

A reader with a problem and one free weekend cannot open a hundred textbooks.
This appendix says, for each of a hundred, what we would open it for, which
idea we would carry away, and which of our chapters it goes with.

## How the list was made

The books are those of a public library that our group keeps,
[*Econometrics Textbooks with Code*]({LIBRARY}). Every book has a folder there
with examples of the book redone in Python with StatsPAI, the matching Stata
do-files, and a report that sets the results of the two programs side by side.
For 99 of the hundred the comparison has been made. The *Handbook on Impact
Evaluation* has its code written and still waits for data that must be
requested by hand. Some folders cover a part of the book only, and a few, such
as those for Verbeek and for Wooldridge's panel text, use the data of an
earlier edition; the folder's README says so.

A take is our reading of a book and no substitute for it. For about a third
of the books we had the text itself and read it, mostly in part. For the
others the take rests on the authors' programs, their data and the subject of
the book: it says what can be learned there, and does not claim to report the
argument of a chapter. Another reader would take something else, and the
authors might well choose a third thing.

Use the list from the side of your problem. The table gives one book for each
of a dozen situations. After it the books stand by subject, in the order of
our own chapters, and within a subject in the order in which we would open
them. "Free text" leads to a copy that the author or the publisher has put
online; where there is no such link, we know of no complete legitimate copy.
"""

ZH_HEAD = f"""---
lang: zh
zh-source: "{ZH_SOURCE}"
---

# 附录 H　一百本书，各取一点 {{#sec-zh-bookshelf .unnumbered}}

[English](../chapters/H-bookshelf.qmd) | **简体中文**

<!-- generated by tools/bookshelf.py from tools/bookshelf.tsv -->

手上有一个问题，只有一个周末空闲，谁也不可能翻开一百本教科书。本附录逐本说明：我们会为了什么打开它，会从中带走哪一个想法，它又与本书的哪几章搭配。

## 这份书单是怎么来的

这些书来自我们团队维护的一个公开书库：[*Econometrics Textbooks with Code*]({LIBRARY})（计量经济学教材及其代码）。每本书在那里都有一个目录，里面有用 StatsPAI 在 Python 中重做的书中例题、对应的 Stata do 文件，以及一份把两个程序的结果并排列出的报告。一百本中有 99 本已经做完比较。*Handbook on Impact Evaluation* 的代码已经写好，还在等需要人工申请的数据。有些目录只涵盖书的一部分；还有几个目录用的是较早版本的数据，例如 Verbeek 的书和 Wooldridge 的面板教材，目录里的 README 都有说明。

每条评语只是我们的读法，不能代替原书。大约三分之一的书，我们拿到了正文并读过，多数只读了一部分。其余的书，评语依据的是作者的程序、数据和书的主题：说的是从那里能学到什么，并不声称转述了某一章的论证。换一位读者，会带走别的东西；作者自己也许又会选第三样。

请从你的问题出发来用这份书单。下面的表为十二种情形各推荐一本书。表后按主题排列，顺序与本书各章一致；同一主题之内，按我们会打开它们的先后排列。“免费正文”指向作者或出版社自己放在网上的版本；没有这个链接的，就是我们没有找到完整而正当的免费版本。
"""


def rows() -> list[dict[str, str]]:
    with DATA.open(encoding="utf-8", newline="") as f:
        out = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    slugs = [r["slug"] for r in out]
    assert len(slugs) == len(set(slugs)), "a book is listed twice"
    assert {r["subject"] for r in out} == set(SUBJECTS), "a subject without books, or without a heading"
    assert {s for s, _, _ in READ_ONE} <= set(slugs), "the short table names a book that is not listed"
    for r in out:
        assert all(r[k] for k in ("authors", "title", "take_en", "take_zh", "chapters")), r["slug"]
    return out


def free_links(r: dict[str, str]) -> list[tuple[str, str]]:
    """(label, address) pairs; the label is empty for a single complete text."""
    out = []
    for part in filter(None, r["free_url"].split("; ")):
        m = re.match(r"([^=/]+)=(https?://.+)", part)
        out.append((m[1], m[2]) if m else ("", part))
    return out


def edition(r: dict[str, str], zh: bool) -> str:
    ed = r["edition"]
    if zh:
        ed = re.sub(r"(\d+)(?:st|nd|rd|th) ed\.", r"第 \1 版", ed)
        ed = re.sub(r"(\d+) vols\.", r"共 \1 卷", ed).replace("rev. ed.", "修订版").replace(", ", "，")
        return f"（{'，'.join(filter(None, [ed, r['year'].replace(', ', '、')])) or '在线'}）"
    return f" ({', '.join(filter(None, [ed, r['year']])) or 'online'})"


def names(r: dict[str, str], zh: bool) -> str:
    if zh and r["slug"] in ZH_TITLES:
        return ZH_TITLES[r["slug"]][1]
    who = r["authors"].split("; ")
    if zh:
        return "、".join(who)
    return who[0] if len(who) == 1 else ", ".join(who[:-1]) + " and " + who[-1]


def title(r: dict[str, str], zh: bool) -> str:
    return ZH_TITLES[r["slug"]][0] if zh and r["slug"] in ZH_TITLES else f"*{r['title']}*"


def pages() -> dict[Path, str]:
    stems = {int(p.name[:2]): p.name for p in (ROOT / "chapters").glob("[0-9][0-9]-*.qmd")}
    data = rows()
    by_slug = {r["slug"]: r for r in data}

    def page(ch: int, zh: bool) -> str:
        """The Chinese page, or the English one while a chapter has no translation."""
        name = stems[ch]
        return name if not zh or (ROOT / "zh" / name).exists() else f"../chapters/{name}"

    def entry(r: dict[str, str], zh: bool) -> str:
        chapters = [int(c) for c in r["chapters"].split(",")]
        linked = [f"[{c}]({page(c, zh)})" for c in chapters]
        code = FOLDER + r["slug"]
        if zh:
            line = [f"配合第 {'、'.join(linked)} 章", f"[Python 与 Stata 代码]({code})"]
            line += [f"[免费正文{'：' + ZH_LABELS[t] if t else ''}]({u})" for t, u in free_links(r)]
        else:
            word = "chapter" if len(linked) == 1 else "chapters"
            line = [f"With {word} {', '.join(linked)}", f"[code in Python and Stata]({code})"]
            line += [f"[free text{': ' + t if t else ''}]({u})" for t, u in free_links(r)]
        anchor = ("zh-" if zh else "") + "book-" + r["slug"]
        return (f"[{title(r, zh)}{edition(r, zh)}]{{#{anchor}}}\n\n"
                f":   {names(r, zh)}\n\n"
                f"    {r['take_zh' if zh else 'take_en']}\n\n"
                f"    {' · '.join(line)}\n")

    out = {}
    for zh in (False, True):
        text = [ZH_HEAD if zh else EN_HEAD]
        text.append("## 如果只读一本\n" if zh else "## If you read only one\n")
        text.append("| 你的情形 | 打开这本 |\n|:------|:------|" if zh else
                    "| Your situation | The book to open |\n|:------|:------|")
        for slug, en, cn in READ_ONE:
            r = by_slug[slug]
            who = [w.split()[-1] if "de Chaisemartin" not in w else "de Chaisemartin" for w in r["authors"].split("; ")]
            whole = ("causal-inference-what-if", "hyndman-fpp-pythonic")  # the first words alone are too general
            short = ": ".join(r["title"].split(": ")[:2]).removesuffix(", the Pythonic Way") if slug in whole else r["title"].split(": ")[0]
            if zh:
                by = "、".join(who) if len(who) < 4 else f"{who[0]} 等"
                text.append(f"| {cn} | [*{short}*](#zh-book-{slug})（{by}） |")
            else:
                by = (who[0] if len(who) == 1 else ", ".join(who[:-1]) + " and " + who[-1]
                      if len(who) < 4 else f"{who[0]} and co-authors")
                text.append(f"| {en} | [*{short}*](#book-{slug}), by {by} |")
        text.append('\n: {tbl-colwidths="[45,55]"}\n')
        for key, (en, en_intro, cn, cn_intro) in SUBJECTS.items():
            intro = re.sub(r"@@(\d+)", lambda m: page(int(m[1]), zh), cn_intro if zh else en_intro)
            text.append(f"## {cn if zh else en}\n\n{intro}\n")
            text += [entry(r, zh) for r in data if r["subject"] == key]
        out[ROOT / ("zh" if zh else "chapters") / "H-bookshelf.qmd"] = "\n".join(text)
    return out


def dead_links() -> int:
    """Free texts whose address no longer answers. Needs the network."""
    dead = 0
    for r in rows():
        for _, url in free_links(r):
            code = subprocess.run(["curl", "-sL", "-m", "60", "-A", "Mozilla/5.0", "-r", "0-2000", "-o", "/dev/null",
                                   "-w", "%{http_code}", url], capture_output=True, text=True).stdout
            if code not in ("200", "206"):
                dead += 1
                print(code, r["slug"], url)
    print(f"{dead} dead links")
    return int(bool(dead))


def main(argv: list[str]) -> int:
    if "--links" in argv:
        return dead_links()
    stale = [p for p, text in pages().items()
             if not p.exists() or p.read_text(encoding="utf-8") != text]
    if "--check" in argv:
        for p in stale:
            print("out of date:", p.relative_to(ROOT))
        return int(bool(stale))
    for p, text in pages().items():
        p.write_text(text, encoding="utf-8")
    print(f"{len(rows())} books")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
