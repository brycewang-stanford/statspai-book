# Causal Inference with AI Agents

**English** | [简体中文](README.zh-CN.md)

*Empirical Analysis in Python with StatsPAI*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25148345.svg)](https://doi.org/10.5281/zenodo.25148345)

<a href="https://brycewang-stanford.github.io/statspai-book/"><img src="cover/cover.png" alt="Book cover" width="220" align="right"></a>

A free online book on causal inference. It starts from the randomized
experiment, and it teaches you to direct AI agents and to check their work.
The code is in Python, Stata and R.

**Now on [StatsPAI 2.0](https://github.com/brycewang-stanford/StatsPAI/releases/tag/v2.0.0)**
(2 January 2027): 1,212 of its 1,355 estimators have been compared with a run of
R or Stata, each of the other 143 has a recorded reason, and every difference
above one part in a million is explained. Python is ready for empirical research,
across disciplines and from raw data to the tables of the paper.
[What that claim covers, and how to check it](https://brycewang-stanford.github.io/statspai-book/chapters/32-tables-replication.html#sec-full-alignment).

**[Read it online](https://brycewang-stanford.github.io/statspai-book/)** ·
[PDF](https://brycewang-stanford.github.io/statspai-book/downloads/causal-inference-with-ai-agents.pdf) ·
[EPUB](https://brycewang-stanford.github.io/statspai-book/downloads/causal-inference-with-ai-agents.epub) ·
[中文版](https://brycewang-stanford.github.io/statspai-book/zh/)

| You want to | Start here |
|:--|:--|
| Learn the methods | [Chapter 1](https://brycewang-stanford.github.io/statspai-book/chapters/01-causal-questions.html), or a route from the [preface](https://brycewang-stanford.github.io/statspai-book/#where-to-start) |
| Have an agent do the analysis | [Set it up](https://brycewang-stanford.github.io/statspai-book/chapters/02-setup.html), then [direct and audit it](https://brycewang-stanford.github.io/statspai-book/chapters/33-directing-agents.html) |
| See how far agents can be trusted | [Three models, 40 tasks with known answers](https://brycewang-stanford.github.io/statspai-book/chapters/34-crews-evaluation.html#sec-crew-agents) |
| Move from Stata or R to Python | [The translation table](https://brycewang-stanford.github.io/statspai-book/chapters/A-translation-table.html) |
| Teach a course | [Course plans, weekly slides and homework](https://brycewang-stanford.github.io/statspai-book/chapters/F-course-plans.html) |

All 37 chapters and the eight appendices are written, in English and in
Chinese. AI agents drafted the text and wrote the code; the authors planned
the book, and checked, ran and revised both. No outside expert has reviewed it
yet, and it is still being revised. Mistakes found so far are on the page of
[corrections](https://brycewang-stanford.github.io/statspai-book/corrections.html).
If you find one, please [open an issue](https://github.com/brycewang-stanford/statspai-book/issues).

## What is in this repository

The source of the book, built with [Quarto](https://quarto.org/).

- Code in three languages: every method is run in Python with StatsPAI, the
  default, and shown in Stata and in R in two further tabs. `tools/r_blocks.py`
  runs the R code and checks the printed output.
- Jupyter notebooks: [`notebooks/`](notebooks/) holds the code of every chapter
  and appendix as a notebook, in English and in Chinese (`notebooks/zh/`),
  generated from the `.qmd` sources by `python tools/notebooks.py`.
- Classroom slides: [`slides/`](slides/) has one Quarto reveal.js deck per
  week of the course plans in Appendix F, and [`slides/zh/`](slides/zh/) the
  same decks in Chinese.
- PDF and EPUB, in English and in Chinese, made from the site by
  `tools/downloads.py` at least once a month and linked from the preface.
- Table of contents: [`OUTLINE.md`](OUTLINE.md), generated from `tools/outline.py`
  (edit the outline there, then run `python tools/outline.py`; stubs with
  real text are never overwritten).
- Cover: `cover/make_cover.py` draws `cover/cover.svg` and renders `cover/cover.png`.

## Build locally

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python "statspai==2.0.0" jupyter ipykernel matplotlib pyyaml
.venv/bin/python -m ipykernel install --user --name statspai-book
quarto render        # output in _book/
```

Executed results are frozen in `_freeze/` (`execute: freeze: auto`), so the site
can be published without re-running the code.

## License

- Text, the book's own figures and the cover: [CC BY 4.0](LICENSE)
  (Creative Commons Attribution 4.0 International). The logos on the cover belong to their owners.
- Code (code cells in the chapters, `tools/`, `cover/make_cover.py`): [MIT](LICENSE-CODE).
- Pictures of other people's papers and books, in [`figures/papers/`](figures/papers/):
  **not covered** by either licence. Their rights stay with their authors and
  publishers, except where a work is in the public domain or openly licensed;
  [Picture Credits](https://brycewang-stanford.github.io/statspai-book/credits.html) lists the terms of each.

<!-- BEGIN statspai-ecosystem (generated from brycewang-stanford/ecosystem.json) -->

## StatsPAI ecosystem

- **Library.** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) (causal inference and econometrics in Python, checked against R and Stata)
- **Tools and evidence.** [stata-code](https://github.com/brycewang-stanford/stata-code) (lets coding agents, Jupyter and VS Code drive Stata) · [statspai-book](https://github.com/brycewang-stanford/statspai-book) (Causal Inference with AI Agents, a free online book in English and Chinese) · [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code) (econometrics textbooks redone in Python and checked against Stata, number by number) · [p-hacking-lab](https://github.com/brycewang-stanford/p-hacking-lab) (measures specification search by coding agents)
- **Skills and workflows.** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) (agent skills for empirical research) · [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills) (journal-specific skill packs) · [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew) (a crew of RA agents, you stay the PI) · [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) (staged workflow from idea to draft)

<!-- END statspai-ecosystem -->
