# 用 AI 智能体做因果推断

[English](README.md) | **简体中文**

*Causal Inference with AI Agents：用 Python 与 StatsPAI 做实证分析*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25148345.svg)](https://doi.org/10.5281/zenodo.25148345)

本仓库是这本在线书的源文件，使用 [Quarto](https://quarto.org/) 构建。
全书 35 章和七个附录都已写完，仍在修订之中（第 35 章目前只有英文版）。在线阅读：<https://brycewang-stanford.github.io/statspai-book/>。
中文版（`zh/`）已覆盖全书。

- 三种语言的代码：每种方法都用 Python 和 StatsPAI 实际运行（默认标签页），
  另外两个标签页给出 Stata 和 R 代码。`tools/r_blocks.py` 运行其中的 R 代码
  并核对印出的输出。
- Jupyter 笔记本：[`notebooks/`](notebooks/) 收录每一章和每个附录的代码，
  英文版和中文版（`notebooks/zh/`）各一份，由 `python tools/notebooks.py`
  从 `.qmd` 源文件生成。
- 课堂幻灯片：[`slides/zh/`](slides/zh/) 按附录 F 的课程安排每周一套，
  英文原版在 [`slides/`](slides/)。
- PDF 与 EPUB：中英文各一份，由 `tools/downloads.py` 从网站生成，
  至少每月更新一次，链接在序言中。
- 目录：[`OUTLINE.md`](OUTLINE.md)，由 `tools/outline.py` 生成
  （请在该脚本中修改大纲，然后运行 `python tools/outline.py`；已写入正文的
  章节文件不会被覆盖）。
- 封面：`cover/make_cover.py` 绘制 `cover/cover.svg`，并渲染出 `cover/cover.png`。

## 本地构建

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python "statspai==1.49.0" jupyter ipykernel matplotlib pyyaml
.venv/bin/python -m ipykernel install --user --name statspai-book
quarto render        # 输出在 _book/
```

代码的运行结果冻结保存在 `_freeze/` 中（`execute: freeze: auto`），
因此发布网站时无需重新运行代码。

## 许可协议

- 正文、图表与封面：[CC BY 4.0](LICENSE)
  （知识共享 署名 4.0 国际许可协议）。
- 代码（各章中的代码单元、`tools/`、`cover/make_cover.py`）：[MIT](LICENSE-CODE)。

## StatsPAI 生态

- **核心库。** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI)（Python 因果推断与计量经济学库，结果与 R 和 Stata 交叉核验）
- **工具与证据。** [stata-code](https://github.com/brycewang-stanford/stata-code)（让编程智能体、Jupyter 和 VS Code 驱动 Stata）· [statspai-book](https://github.com/brycewang-stanford/statspai-book)（在线书，写作中）· [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code)（十二本计量教材的 Python 复现，结果与 Stata 核对）· [p-hacking-skills](https://github.com/brycewang-stanford/p-hacking-skills)（度量编程智能体的模型设定搜索）
- **技能与工作流。** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills)（面向实证研究的智能体技能）· [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills)（按期刊定制的技能包）· [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew)（一支 RA 智能体团队，你仍是 PI）· [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow)（从选题到初稿的分阶段工作流）
