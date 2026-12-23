# Causal Inference with AI Agents

**English** | [简体中文](README.zh-CN.md)

*Empirical Analysis in Python with StatsPAI*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25148345.svg)](https://doi.org/10.5281/zenodo.25148345)

Source of the online book, built with [Quarto](https://quarto.org/).
All 35 chapters and the seven appendices are written; the book is still being revised.
Read it at <https://brycewang-stanford.github.io/statspai-book/>.
The Chinese edition (`zh/`) covers the whole book.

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
uv pip install --python .venv/bin/python "statspai==1.49.0" jupyter ipykernel matplotlib pyyaml
.venv/bin/python -m ipykernel install --user --name statspai-book
quarto render        # output in _book/
```

Executed results are frozen in `_freeze/` (`execute: freeze: auto`), so the site
can be published without re-running the code.

## License

- Text, figures and the cover: [CC BY 4.0](LICENSE)
  (Creative Commons Attribution 4.0 International).
- Code (code cells in the chapters, `tools/`, `cover/make_cover.py`): [MIT](LICENSE-CODE).

<!-- BEGIN statspai-ecosystem (generated from brycewang-stanford/ecosystem.json) -->

## StatsPAI ecosystem

- **Library.** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI) (causal inference and econometrics in Python, checked against R and Stata)
- **Tools and evidence.** [stata-code](https://github.com/brycewang-stanford/stata-code) (lets coding agents, Jupyter and VS Code drive Stata) · [statspai-book](https://github.com/brycewang-stanford/statspai-book) (Causal Inference with AI Agents, a free online book in English and Chinese) · [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code) (econometrics textbooks redone in Python and checked against Stata, number by number) · [p-hacking-lab](https://github.com/brycewang-stanford/p-hacking-lab) (measures specification search by coding agents)
- **Skills and workflows.** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills) (agent skills for empirical research) · [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills) (journal-specific skill packs) · [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew) (a crew of RA agents, you stay the PI) · [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow) (staged workflow from idea to draft)

<!-- END statspai-ecosystem -->
