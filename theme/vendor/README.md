# Libraries served with the book

Copies of the JavaScript libraries the pages load, so that formulas and
interactive figures work for readers who cannot reach the public CDNs. The
folders are named as on npm, `<package>@<version>/<path>`, and the files are
unchanged. `tools/vendor.py` copies them into the site after a render and
points the pages at them; in the copy it also wraps Plot's `plot` function with
`theme/phone-plots.js`, for readable figures on a phone.

| Library | Licence | Used for |
|:--|:--|:--|
| MathJax 3.2.2 | Apache-2.0 | formulas |
| D3 7.8.5 | ISC | interactive figures |
| Observable Plot 0.6.11 | ISC | interactive figures |
| Observable Inputs 0.10.6 | ISC | sliders and buttons |
| htl 0.3.1 | ISC | `html` blocks in interactive figures |
| marked 0.3.12 | MIT | `md` blocks in interactive figures |
| highlight.js 2.0.0 (Observable build) | BSD-3-Clause | code in `md` blocks |
| KaTeX 0.11.1 (Observable build) | ISC (package), MIT (KaTeX) | `tex` in interactive figures |

The versions are the ones Quarto's Observable runtime asks for. When Quarto
is upgraded, `tools/vendor.py` stops the render if a needed file is missing.
