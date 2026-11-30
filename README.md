# Causal Inference and Econometrics with Python (StatsPAI)

Source of the online book, built with [Quarto](https://quarto.org/).
Work in progress: the table of contents is in place and the chapters are stubs.

- Table of contents: [`OUTLINE.md`](OUTLINE.md), generated from `tools/outline.py`
  (edit the outline there, then run `python tools/outline.py`; stubs with
  real text are never overwritten).
- Cover: `cover/make_cover.py` draws `cover/cover.svg` and renders `cover/cover.png`.

## Build locally

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python "statspai==1.47.0" jupyter ipykernel matplotlib pyyaml
.venv/bin/python -m ipykernel install --user --name statspai-book
quarto render        # output in _book/
```

Executed results are frozen in `_freeze/` (`execute: freeze: auto`), so the site
can be published without re-running the code.

## License

- Text, figures and the cover: [CC BY 4.0](LICENSE)
  (Creative Commons Attribution 4.0 International).
- Code (code cells in the chapters, `tools/`, `cover/make_cover.py`): [MIT](LICENSE-CODE).
