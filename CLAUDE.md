# CLAUDE.md — statspai-book

## Communication rule

- After finishing any task in this project, close with a summary of the work **in Chinese (中文)**, then discuss it with the user in Chinese: what was done, what was verified, open issues or risks, and suggested next steps or questions for the user.
- Code, commit messages and book content stay in their usual language (English); only the end-of-task summary and discussion are in Chinese.

## Build and deploy

- Render: `quarto render` (output in `_book/`, which is gitignored; `execute: freeze: auto`, results cached in `_freeze/`).
- Deploy is automatic: every push to `main` runs `.github/workflows/publish.yml`, which renders the book and pushes it to the `gh-pages` branch that serves https://brycewang-stanford.github.io/statspai-book/
- Commit a chapter together with its `_freeze/` results (render it locally first). CI reuses them; without them CI re-executes the chapter.
- Python environment: `requirements.txt`, pinned to the versions that produced `_freeze/`. Jupyter kernel name: `statspai-book`.
- Render with the project's `.venv` first on `PATH` and `QUARTO_PYTHON` unset. Otherwise Quarto can pick another kernel on the machine with an older StatsPAI; the log's first line must be `Starting python3 kernel`.
- `corrections.qmd` lists mistakes found after a release. When a fix changes a number, a rule or the reading of a result, add a row under the date of the fix: where, what it said, what it says now. Rewording, typing errors and alt text are not listed.
- Manual deploy (only if CI is down): `quarto publish gh-pages --no-render --no-prompt` after `quarto render`.
- Pages load no script from a CDN. `theme/vendor/` holds MathJax and the libraries of Quarto's Observable runtime; `tools/vendor.py` (post-render hook) copies them to `site_libs/vendor/`, rewrites the pages and stops the render if a page would load a script from elsewhere. A chapter that needs another library (`require`, `import "npm:..."`) has to add it there.
- Interactive figures on a phone: `tools/vendor.py` wraps Plot's `plot` in the served copy with `theme/phone-plots.js`, which redraws a figure at the page's width with 11 px text, widens margins where text would be cut off, and breaks long axis and panel titles onto two lines. A figure whose labels inside the plot would still meet can ask for more room with `phoneWidth: <px>`. The wrapper does nothing where the panel is 500 px or wider. Check figures at 390 px.
- No page may scroll sideways on a phone: wide tables, formulas and code names are handled in `theme/book.scss` and `theme/local-refs.html`.
- `tools/links.py` (last post-render hook, full renders only) stops the render if a page links to a file or anchor the site lacks; `python tools/links.py` checks an existing `_book/`. Links to other sites are not checked.
- PDF and EPUB: `tools/downloads.py` (post-render hook, full renders only, before `tools/links.py`) makes `downloads/causal-inference-with-ai-agents[-zh].{pdf,epub}` from the rendered pages, because `_freeze/` holds HTML results only and another Quarto format would run every chapter again. It joins an edition's pages, replaces interactive figures with a line and their link, opens the solutions and points every link inside the file; Chrome prints it through DevTools once MathJax is done, pandoc makes the EPUB. Both prefaces link the four files. As a hook it makes them only with `BOOK_DOWNLOADS=1`; otherwise CI copies the published ones forward, because new copies on every deploy would pile up in the history of `gh-pages`. CI makes them anew on the 1st of each month and when "Run workflow" is started with "Make the PDF and EPUB downloads anew" ticked, and installs their fonts (Inter, JetBrains Mono, Noto CJK). Locally, `python tools/downloads.py [en|zh]` makes them after a full render; a plain local render has no `downloads/` and `tools/links.py` then skips links into it. Figures go into the files as 256-colour copies.
- Old-outline URLs are redirected by `tools/redirects.py` (post-render hook); add an entry there when a published page is renamed or removed.

## Short versions and glossary

- Every chapter opens with a callout titled "The short version", placed after the opening paragraphs: at most 330 words of prose and one self-contained ` ```python ` block with its ` ```text ` output. The blocks are static; `python tools/short_versions.py [NN ...]` runs them in a fresh interpreter and compares. Run it after editing a box, after changing a number the box quotes, and after any change of StatsPAI version. The Chinese pages carry the same callout under the title "本章速览", with printed labels and comments in Chinese; the script checks those too.
- Appendix E is generated: edit `tools/glossary.tsv`, then run `python tools/glossary.py` (writes `chapters/E-glossary.qmd` and `zh/E-glossary.qmd`). Its Chinese column is the book's one translation of each term; Chinese pages use it.

## Language tabs: Python (StatsPAI), Stata, R

- Where a method has code in several languages it stands in one tabset, `::: {.panel-tabset group="language"}`, with the tabs `## Python (StatsPAI)`, `## Stata` and `## R` in that order and with exactly those names: Quarto remembers the reader's choice by the label. StatsPAI is the book's language and the open tab; the other two are translations. No Stata or R block stands outside a tabset, except in Appendices and in setup instructions.
- Python cells are executed by the build. A Python pane that repeats something the page has already run is a static ` ```python ` block. Stata output is pasted from Stata 18 MP.
- R is shown, not executed by the build. Each ` ```r ` block is directly followed by the ` ```text ` block it prints, and `python tools/r_blocks.py [NN ...]` runs the blocks of a page in order in one fresh R session and compares (`--write` writes the output into the page, `--packages` lists packages and versions). Run it after editing a block and after an upgrade of R or a package, and correct the sentences around it if a number moves. It needs R; CI does not run it.
- Stata and R read the same `.dta` files. `python tools/r_blocks.py --data [NN ...]` makes them from the chapters' own frames in `~/.cache/statspai-book/dta/<NN>/`, from the recipes in `tools/r_data.tsv`; a new file needs a row there.
- R style: base R, `haven::read_dta`, `fixest::feols` for regressions, the method's reference package for the rest, no tidyverse. Use packages on CRAN; the four exceptions, with their install lines, and the versions are in chapter 2, "R beside Python", which changes with `--packages`. Where R differs from StatsPAI or Stata, find the cause and say it in the R tab.
- Appendix A has the Stata tables and one table of the three languages; each row is checked against the chapter's code when the page runs, so renaming a command in a chapter can stop that page.
- R blocks and their prose are prose-only edits for `tools/freeze_prose.py`: no chapter is executed again for them.

## Classic papers (`figures/papers/`)

- Chapters show the classic papers they rest on as crops of the typeset pages: a `::: {.classic-paper}` block with the label `[Classic paper]{.classic-paper-label}` (经典论文 on zh pages), a title strip (`<key>-title.png`: title, authors, abstract), the exhibit the paper is remembered for (`<key>-fig2.png`, `-tab5.png`, `-p231.png` for a passage) with a caption naming the authors in plain text (a `@key` in a caption shows raw in the lightbox), `fig-alt` on both, and a paragraph that cites `@key`. Unnumbered, so figure numbers do not move. Each paper appears in one chapter.
- `tools/paper_figures.tsv` lists every picture with its source URL, page and crop box in PDF points; `python tools/paper_figures.py crop [file]` cuts them again from sources cached in `~/.cache/statspai-book/papers/<key>.pdf`, `page <key> <n>` draws a page with a grid for choosing a box, and `check` fails on a picture that is unlisted, unused, undescribed or uncited.
- Appendix G (`chapters/G-nobel-studies.qmd`) lists every study by a Nobel laureate in economics with its chapter, what later work said, and the seven exercises that use the laureates' data. Add a row when a chapter takes up another one, and check the new prize each October.
- Adding a block is a prose-only edit: `python tools/freeze_prose.py <page.qmd>` carries it into the page's `_freeze` results and hash, so the page is not executed again; then a full `quarto render`.

## Jupyter notebooks (`notebooks/`)

- `python tools/notebooks.py` writes one code-only notebook per chapter and appendix: `notebooks/<stem>.ipynb` from `chapters/`, `notebooks/zh/<stem>.ipynb` from `zh/`, and the index `notebooks/README.md`. A notebook holds the page's Python cells (Quarto `#|` options dropped, `ojs_define` calls removed), its Stata/shell/config blocks as Markdown, the section headings and the exercise statements; the prose stays in the online book. Notebooks are generated: edit the `.qmd`, never the `.ipynb`.
- Rerun it and commit `notebooks/` with any change to a page's code or headings. `--check` reports stale notebooks (CI warns on them). It is also a post-render hook: every render writes fresh notebooks to `_book/notebooks/` and adds "Jupyter notebook" / "Open in Colab" links (Colab opens the copy on `gh-pages`) to each page's right margin.
- Pages whose code reads the book's own `.qmd` files (33, 34, A, B, D) get a cell that moves into the page's source folder of a repository clone.

## Classroom slides (`slides/`)

- One reveal.js deck per week of the course plans in Appendix F: `slides/week-NN.qmd`, numbered by the 15-week plan. `slides/` is a Quarto project of its own; `tools/slides.py` (post-render hook, full renders only) renders it into `_book/slides/`. After a full render, `python tools/slides.py` redoes only the decks.
- Chinese decks: `slides/zh/week-NN.qmd` (rendered to `slides/zh/`), translations of the English decks that show the Chinese pages' figures (`../../zh/<stem>_files/figure-html/fig-zh-…`) and link to the Chinese pages. `python tools/slides_zh_check.py [NN ...]` compares each with its English deck (slides, pauses, notes, figures, links, tables, formulas) and flags English left in it. Like `zh/`, they follow the English decks in sync passes; Appendix F (zh) links them.
- Decks execute no code and hold no pictures: they show the chapters' figures by their path on the site (`../chapters/<stem>_files/figure-html/<fig>-output-1.png`). A slide titled "The original: <authors> (<year>)" (原文 in zh) shows a classic paper from `../figures/papers/` (`../../figures/papers/` in zh), after the slide it illustrates; a figure too tall to read on a slide gets a crop of its own (a panel, a few rows), listed in `tools/paper_figures.tsv` like the others. The hook stops the render if a deck points at a figure, page or section that does not exist, so renaming a figure or heading can break a deck. Numbers on a slide come from the chapter; change both.
- A deck follows "How a week works" in Appendix F: two meetings, `.task` slides for what the class does, the answer to a by-hand exercise on the next slide, speaker notes on every slide with content, dividers as `## Meeting N: … {.meeting}` (a level-1 heading would nest the slides). Look at every slide at 1280×720: nothing may touch the footer. List a new deck in Appendix F.

## Chinese edition (`zh/`)

- English is the primary edition. Day-to-day work changes only the English files; do **not** update `zh/` alongside an English change unless the user asks for it. The Chinese pages are brought up to date in periodic sync passes.
- The whole book is translated: `zh/index.qmd` (preface and contents), the eight part pages, chapters 1–34 and appendices A–G (`zh/A-translation-table.qmd` … `zh/G-nobel-studies.qmd`). Appendices A, B and D read the English chapter files (`../chapters`) for their checks and link to the zh pages. Each zh page's front matter has `zh-source:`, the English commit it was translated from; a sync pass diffs the English file from that commit (`git diff <commit> -- chapters/<file>`), ports the changes and updates `zh-source`.
- Zh pages are unnumbered (`第 N 章` is written in the heading) so English chapter numbers are unchanged. Their `fig-`/`sec-`/`tbl-`/`eq-` labels carry a `zh-` prefix (`fig-zh-dags`), and links to other chapters are plain Markdown links, not `@sec-` references. The setup cell adds CJK fonts to `font.family`. To add a translated page, list it in `ZH_PAGES` in `tools/outline.py` and in `_quarto.yml`, and link it from the contents in `zh/index.qmd`.
- The sidebar shows one language per page: `theme/book.scss` hides the Chinese part on English pages, and on Chinese pages hides everything else (untranslated pages are reached from the contents in `zh/index.qmd`). `theme/local-refs.html` adds the 中文/EN link beside the sidebar title, puts the Chinese title there on Chinese pages, and keeps the previous/next links inside the visible sidebar.
- `zh/_metadata.yml` gives every zh page the Chinese bibliography heading (参考文献). Citations stay as `@key` in the translations.
- Chinese cover: `cover/make_cover.py` draws `cover/cover-zh.png` alongside the English cover.
