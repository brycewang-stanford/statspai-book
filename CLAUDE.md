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
