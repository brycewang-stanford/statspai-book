# 用 AI 智能体做因果推断

[English](README.md) | **简体中文**

*Causal Inference with AI Agents：用 Python 与 StatsPAI 做实证分析*

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25148345.svg)](https://doi.org/10.5281/zenodo.25148345)

<a href="https://brycewang-stanford.github.io/statspai-book/zh/"><img src="cover/cover-zh.png" alt="本书中文封面" width="220" align="right"></a>

一本免费的因果推断在线教材。本书从随机实验讲起，教你指挥 AI 智能体做实证分析，
也教你检查它的工作。代码有 Python、Stata 和 R 三种。

**本书已升级到 [StatsPAI 2.0](https://github.com/brycewang-stanford/StatsPAI/releases/tag/v2.0.0)**
（2027 年 1 月 2 日发布）：1,355 个估计量中，1,212 个与 R 或 Stata 的实际运行结果对照过，
其余 143 个逐一记录了原因，每一处超过百万分之一的差异都有解释。用 Python 做实证研究的时机已经成熟，
可以跨学科，也可以从原始数据一直做到论文中的表格。
[这个说法覆盖了什么，怎样自己核对](https://brycewang-stanford.github.io/statspai-book/zh/32-tables-replication.html#sec-zh-full-alignment)。

**[在线阅读中文版](https://brycewang-stanford.github.io/statspai-book/zh/)** ·
[PDF](https://brycewang-stanford.github.io/statspai-book/downloads/causal-inference-with-ai-agents-zh.pdf) ·
[EPUB](https://brycewang-stanford.github.io/statspai-book/downloads/causal-inference-with-ai-agents-zh.epub) ·
[English edition](https://brycewang-stanford.github.io/statspai-book/)

| 你想 | 从这里开始 |
|:--|:--|
| 学方法 | [第 1 章](https://brycewang-stanford.github.io/statspai-book/zh/01-causal-questions.html)，或按[序言](https://brycewang-stanford.github.io/statspai-book/zh/)里的阅读路线 |
| 让智能体做分析 | [配置环境](https://brycewang-stanford.github.io/statspai-book/zh/02-setup.html)，再学怎样[指挥和审计它](https://brycewang-stanford.github.io/statspai-book/zh/33-directing-agents.html) |
| 看看智能体有多可信 | [三个模型，40 道已知答案的题](https://brycewang-stanford.github.io/statspai-book/zh/34-crews-evaluation.html) |
| 从 Stata 或 R 转到 Python | [命令对照表](https://brycewang-stanford.github.io/statspai-book/zh/A-translation-table.html) |
| 教课 | [教学计划、每周幻灯片和作业](https://brycewang-stanford.github.io/statspai-book/zh/F-course-plans.html) |

全书 37 章和八个附录都已写完，中英文齐全。文字和代码由 AI 智能体起草，
作者负责规划，并逐一验证、运行和修改。本书尚未经过外部专家审阅，仍在修订之中。
迄今发现的错误列在[更正](https://brycewang-stanford.github.io/statspai-book/zh/corrections.html)页上，发现新的错误请[提交 issue](https://github.com/brycewang-stanford/statspai-book/issues)。

## 仓库内容

本仓库是这本书的源文件，使用 [Quarto](https://quarto.org/) 构建。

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
uv pip install --python .venv/bin/python "statspai==2.0.0" jupyter ipykernel matplotlib pyyaml
.venv/bin/python -m ipykernel install --user --name statspai-book
quarto render        # 输出在 _book/
```

代码的运行结果冻结保存在 `_freeze/` 中（`execute: freeze: auto`），
因此发布网站时无需重新运行代码。

## 许可协议

- 正文、本书自制的图表与封面：[CC BY 4.0](LICENSE)
  （知识共享 署名 4.0 国际许可协议）。封面上的标志归各自所有者。
- 代码（各章中的代码单元、`tools/`、`cover/make_cover.py`）：[MIT](LICENSE-CODE)。
- 他人论文和著作的截图（[`figures/papers/`](figures/papers/)）：**不在**上述两种许可范围内。
  除已进入公有领域或采用开放许可的作品外，权利归原作者和出版方所有，
  每部作品的条款见[图片出处与许可](https://brycewang-stanford.github.io/statspai-book/zh/credits.html)。

## StatsPAI 生态

- **核心库。** [StatsPAI](https://github.com/brycewang-stanford/StatsPAI)（Python 因果推断与计量经济学库，结果与 R 和 Stata 交叉核验）
- **工具与证据。** [stata-code](https://github.com/brycewang-stanford/stata-code)（让编程智能体、Jupyter 和 VS Code 驱动 Stata）· [statspai-book](https://github.com/brycewang-stanford/statspai-book)（《用 AI 智能体做因果推断》，中英双语免费在线书）· [awesome-econometric-books-with-code](https://github.com/brycewang-stanford/awesome-econometric-books-with-code)（计量教材的 Python 复现，逐个数字与 Stata 核对）· [p-hacking-lab](https://github.com/brycewang-stanford/p-hacking-lab)（度量编程智能体的模型设定搜索）
- **技能与工作流。** [Auto-Empirical-Research-Skills](https://github.com/brycewang-stanford/Auto-Empirical-Research-Skills)（面向实证研究的智能体技能）· [Awesome-Journal-Skills](https://github.com/brycewang-stanford/Awesome-Journal-Skills)（按期刊定制的技能包）· [Free-Research-Crew](https://github.com/brycewang-stanford/Free-Research-Crew)（一支 RA 智能体团队，你仍是 PI）· [Paper-WorkFlow](https://github.com/brycewang-stanford/Paper-WorkFlow)（从选题到初稿的分阶段工作流）
