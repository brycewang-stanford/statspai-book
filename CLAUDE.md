# CLAUDE.md — statspai-book

## Communication rule

- After finishing any task in this project, close with a summary of the work **in Chinese (中文)**, then discuss it with the user in Chinese: what was done, what was verified, open issues or risks, and suggested next steps or questions for the user.
- Code, commit messages and book content stay in their usual language (English); only the end-of-task summary and discussion are in Chinese.

## Build and deploy

- Render: `quarto render` (output in `_book/`, which is gitignored; `execute: freeze: auto`, results cached in `_freeze/`).
- Deploy: `quarto publish gh-pages --no-render --no-prompt` pushes `_book/` to the `gh-pages` branch, which serves https://brycewang-stanford.github.io/statspai-book/
