# CLAUDE.md — statspai-book

## Communication rule

- After finishing any task in this project, close with a summary of the work **in Chinese (中文)**, then discuss it with the user in Chinese: what was done, what was verified, open issues or risks, and suggested next steps or questions for the user.
- Code, commit messages and book content stay in their usual language (English); only the end-of-task summary and discussion are in Chinese.

## Build and deploy

- Render: `quarto render` (output in `_book/`, which is gitignored; `execute: freeze: auto`, results cached in `_freeze/`).
- Deploy is automatic: every push to `main` runs `.github/workflows/publish.yml`, which renders the book and pushes it to the `gh-pages` branch that serves https://brycewang-stanford.github.io/statspai-book/
- Commit a chapter together with its `_freeze/` results (render it locally first). CI reuses them; without them CI re-executes the chapter.
- Python environment: `requirements.txt`, pinned to the versions that produced `_freeze/`. Jupyter kernel name: `statspai-book`.
- Manual deploy (only if CI is down): `quarto publish gh-pages --no-render --no-prompt` after `quarto render`.
- Old-outline URLs are redirected by `tools/redirects.py` (post-render hook); add an entry there when a published page is renamed or removed.

## Chinese edition (`zh/`)

- English is the primary edition. Day-to-day work changes only the English files; do **not** update `zh/` alongside an English change unless the user asks for it. The Chinese pages are brought up to date in periodic sync passes.
- Translated so far: `zh/index.qmd` (preface and contents), Part I (`zh/part-start.qmd`, chapters 1–3), Part II (`zh/part-experiments.qmd`, chapters 4–9), Part III (`zh/part-bridge.qmd`, chapters 10–13), Part IV (`zh/part-unconfounded.qmd`, chapters 14–19), Part V (`zh/part-natural.qmd`, chapters 20–25), Part VI (`zh/part-time.qmd`, chapters 26–28) and Part VII (`zh/part-beyond.qmd`, chapters 29–30). Each zh page's front matter has `zh-source:`, the English commit it was translated from; a sync pass diffs the English file from that commit (`git diff <commit> -- chapters/<file>`), ports the changes and updates `zh-source`.
- Zh pages are unnumbered (`第 N 章` is written in the heading) so English chapter numbers are unchanged. Their `fig-`/`sec-`/`tbl-`/`eq-` labels carry a `zh-` prefix (`fig-zh-dags`), and links to other chapters are plain Markdown links, not `@sec-` references. The setup cell adds CJK fonts to `font.family`. To add a translated page, list it in `ZH_PAGES` in `tools/outline.py` and in `_quarto.yml`, and link it from the contents in `zh/index.qmd`.
- The sidebar shows one language per page: `theme/book.scss` hides the Chinese part on English pages, and on Chinese pages hides everything else (untranslated pages are reached from the contents in `zh/index.qmd`). `theme/local-refs.html` adds the 中文/EN link beside the sidebar title, puts the Chinese title there on Chinese pages, and keeps the previous/next links inside the visible sidebar.
- `zh/_metadata.yml` gives every zh page the Chinese bibliography heading (参考文献). Citations stay as `@key` in the translations.
- Chinese cover: `cover/make_cover.py` draws `cover/cover-zh.png` alongside the English cover.
