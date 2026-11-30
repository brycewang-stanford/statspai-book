"""Single source for the book's table of contents.

Run ``python tools/outline.py`` to (re)generate the chapter stubs that do not
exist yet, the ``book.chapters`` block of ``_quarto.yml`` and ``OUTLINE.md``.
A stub is never overwritten once it holds real text (no ``stub: true`` line).
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Each chapter: (file stem, title, sections, data, functions, source material)
PARTS = [
    ("Getting Started", "part-getting-started", [
        ("why-statspai", "Why StatsPAI",
         ["One import, every design", "Numbers that match Stata and R",
          "Built for humans and for AI agents", "How to read this book",
          "What this book is not"],
         "none", ["sp.help", "sp.list_functions"],
         "README, JOSS paper"),
        ("first-steps", "Installing StatsPAI and First Steps",
         ["Installing with pip or uv", "Your first regression",
          "Finding a function: sp.help, sp.search_functions",
          "Reading a function card: sp.describe_function, sp.function_schema",
          "The datasets in sp.datasets"],
         "card_1995", ["sp.help", "sp.search_functions", "sp.describe_function",
                       "sp.function_schema", "sp.datasets.list_datasets", "sp.regress"],
         "docs/getting-started.md"),
        ("results-tables-figures", "Results, Tables and Figures",
         ["The result object", "summary, coefficients and diagnostics",
          "Regression tables with sp.regtable",
          "Exporting to LaTeX, Word and Excel", "Plots from results",
          "Citing the method: .cite() and sp.bibtex"],
         "card_1995", ["sp.regtable", "sp.outreg2", "sp.bibtex"],
         "docs/guides (export), notebook 13 (figure editor)"),
        ("coming-from-stata-r", "Coming from Stata or R",
         ["Running Stata syntax with sp.stata",
          "Translating do-files with sp.from_stata",
          "Translating R scripts with sp.from_r",
          "A side-by-side command table", "Where conventions differ"],
         "card_1995", ["sp.stata", "sp.from_stata", "sp.from_r"],
         "notebooks 01 and 14 (StatsPAI vs Stata), docs/dev/modules/stata_translation.md"),
    ]),
    ("Regression Foundations", "part-regression", [
        ("linear-regression", "Linear Regression",
         ["The conditional expectation function", "OLS by hand with NumPy",
          "OLS with sp.regress", "Formulas: transformations, factors, interactions",
          "Fitted values, residuals and goodness of fit",
          "Omitted-variable bias"],
         "card_1995", ["sp.regress", "sp.regtable"],
         "notebook 02"),
        ("inference", "Standard Errors and Hypothesis Tests",
         ["Classical, heteroskedasticity-robust and HC2/HC3",
          "Clustered standard errors and CR2",
          "Few clusters: the wild cluster bootstrap",
          "Wald tests and linear combinations",
          "A simulation of coverage"],
         "card_1995, simulated", ["sp.regress", "sp.test", "sp.lincom",
                                  "sp.wild_cluster_bootstrap"],
         "notebook 02, docs/guides/standard_errors.md"),
        ("limited-dependent", "Binary, Count and Limited Dependent Variables",
         ["The linear probability model", "Logit and probit",
          "Marginal effects with sp.margins", "Poisson and negative binomial",
          "Censoring and selection: Tobit and Heckman"],
         "thornton_hiv, simulated", ["sp.logit", "sp.probit", "sp.margins",
                                     "sp.poisson", "sp.nbreg", "sp.tobit", "sp.heckman"],
         "docs/guides/marginaleffects.md"),
        ("panel-data", "Panel Data and Fixed Effects",
         ["Panel structure and sp.xtsum", "Pooled OLS, within and first differences",
          "Random effects and the Hausman test", "The Mundlak device",
          "High-dimensional fixed effects with sp.feols",
          "Application: the castle doctrine"],
         "castle_doctrine, sasp_panel",
         ["sp.xtsum", "sp.panel", "sp.hausman_test", "sp.feols", "sp.hdfe_ols"],
         "notebook 07"),
        ("time-series", "Time Series and Dynamic Effects",
         ["Stationarity and unit roots", "ARIMA models", "Vector autoregressions",
          "Local projections", "Forecast evaluation"],
         "macro series via sp.datasets.from_fred (fetched)",
         ["sp.arima", "sp.var", "sp.local_projections"],
         "docs/dev/modules/timeseries.md"),
    ]),
    ("Designs for Causal Inference", "part-designs", [
        ("potential-outcomes-rct", "Potential Outcomes and Randomized Experiments",
         ["Potential outcomes and the estimand", "Why randomization identifies the ATE",
          "Balance tables", "Regression adjustment the right way: sp.lm_lin",
          "Randomization inference", "Power and sample size"],
         "thornton_hiv",
         ["sp.balance_table", "sp.ttest", "sp.lm_lin", "sp.fisher_exact",
          "sp.power_two_proportions"],
         "notebook 03"),
        ("matching-weighting", "Matching and Weighting",
         ["Selection on observables", "The propensity score",
          "Nearest-neighbour matching", "Inverse probability weighting",
          "Entropy balancing", "Doubly robust estimation",
          "Checking balance and overlap"],
         "nsw_lalonde, nsw_dw",
         ["sp.pscore", "sp.match", "sp.ipw", "sp.ebalance", "sp.aipw",
          "sp.love_plot"],
         "notebook 04"),
        ("instrumental-variables", "Instrumental Variables",
         ["Endogeneity and the IV idea", "First stage, reduced form and the Wald estimator",
          "Two-stage least squares with sp.ivreg", "Weak instruments and robust inference",
          "Overidentification, LIML", "LATE: what IV estimates",
          "Reporting checklist with sp.iv_diag"],
         "card_1995, angrist_krueger_1991",
         ["sp.ivreg", "sp.iv", "sp.estat", "sp.anderson_rubin_test", "sp.iv_diag"],
         "notebook 05"),
        ("regression-discontinuity", "Regression Discontinuity",
         ["Sharp designs and continuity", "Seeing the jump: sp.rdplot",
          "Local polynomial estimation with sp.rdrobust",
          "Bandwidth choice and robust bias correction",
          "Manipulation and placebo tests", "Fuzzy designs"],
         "lee_2008_senate",
         ["sp.rdplot", "sp.rdrobust", "sp.rdbwselect", "sp.rddensity",
          "sp.rdplacebo", "sp.rd_honest"],
         "notebook 06"),
        ("difference-in-differences", "Difference-in-Differences",
         ["The 2x2 design and parallel trends", "DiD as a regression",
          "Covariates and doubly robust DiD", "Inference with few treated groups",
          "Event-study plots and pre-trends"],
         "jel_medicaid (fetched), castle_doctrine",
         ["sp.did", "sp.event_study", "sp.feols"],
         "docs/dev/modules/did.md"),
        ("staggered-did", "Staggered Adoption and Modern DiD",
         ["What goes wrong with two-way fixed effects",
          "The Goodman-Bacon decomposition",
          "Callaway and Sant'Anna", "Sun and Abraham, imputation, ETWFE",
          "Sensitivity to parallel trends: sp.honest_did",
          "A graded protocol: sp.did_workflow"],
         "mpdta, castle_doctrine, bacon_divorce (fetched)",
         ["sp.bacon_decomposition", "sp.callaway_santanna", "sp.aggte",
          "sp.sun_abraham", "sp.did_imputation", "sp.etwfe", "sp.honest_did",
          "sp.did_workflow"],
         "notebook 08"),
        ("synthetic-control", "Synthetic Control",
         ["One treated unit, many donors", "The classic estimator",
          "In-time and leave-one-out placebos", "Inference by permutation",
          "Augmented, demeaned and synthetic DiD", "Comparing methods"],
         "california_prop99, basque_terrorism, german_reunification",
         ["sp.synth", "sp.sdid", "sp.synth_loo", "sp.synth_compare"],
         "notebook 09"),
    ]),
    ("Machine Learning and Heterogeneity", "part-ml", [
        ("double-ml", "Double/Debiased Machine Learning",
         ["Why plug-in ML is biased", "Orthogonal scores and cross-fitting",
          "Partially linear and interactive models with sp.dml",
          "Choosing learners", "Sensitivity to omitted confounders"],
         "401(k) data (fetched via DoubleML)", ["sp.dml", "sp.dml_sensitivity"],
         "notebook 12"),
        ("heterogeneous-effects", "Heterogeneous Effects and Causal Forests",
         ["From the ATE to the CATE", "Meta-learners", "Causal forests",
          "Is there heterogeneity? Calibration tests",
          "Targeting and policy learning"],
         "currency_union_panel, simulated",
         ["sp.metalearner", "sp.causal_forest", "sp.blp_test"],
         "notebook 11"),
        ("g-methods", "Time-Varying Treatments and G-Methods",
         ["Treatment-confounder feedback", "Inverse probability weighting of MSMs",
          "The parametric g-formula", "Targeted maximum likelihood",
          "Reproducing What If on NHEFS"],
         "nhefs", ["sp.ipw", "sp.msm", "sp.gformula", "sp.tmle"],
         "notebook 10, docs/guides/whatif_nhefs.md"),
    ]),
    ("Robustness, Reporting and Agents", "part-workflow", [
        ("sensitivity", "Sensitivity Analysis",
         ["How strong would a confounder have to be?",
          "Omitted variable bias with sp.sensemakr", "E-values",
          "Oster bounds", "Design-specific checks: DiD, RD, synthetic control",
          "Specification curves"],
         "nsw_lalonde, nhefs",
         ["sp.sensemakr", "sp.evalue", "sp.oster_bounds", "sp.honest_did",
          "sp.spec_curve"],
         "notebook 04"),
        ("from-estimate-to-paper", "From Estimate to Paper",
         ["Choosing a design: sp.detect_design and sp.recommend",
          "Pre-flight checks", "Robustness audits of a result",
          "Publication tables and figures", "A reproducible project layout"],
         "castle_doctrine",
         ["sp.detect_design", "sp.recommend", "sp.preflight", "sp.audit",
          "sp.regtable", "sp.paper"],
         "docs/guides/research_tasks.md"),
        ("agents", "StatsPAI for AI Agents",
         ["Why agent-native matters", "Self-describing functions and schemas",
          "The MCP server", "The statspai-analysis skill",
          "Letting an agent run a study, and checking it"],
         "any", ["sp.function_schema", "sp.describe_function", "sp.causal"],
         "docs/dev/modules/agent_mcp.md"),
        ("parity", "How We Know the Numbers Are Right",
         ["Evidence tiers T1 to T4", "Cross-language parity with R and Stata",
          "Known-truth simulations", "When references disagree",
          "Checking a result yourself"],
         "none", ["sp.citation"],
         "docs/parity.md, docs/claims-and-evidence.md"),
    ]),
]

APPENDICES = [
    ("translation-table", "Stata and R Translation Table",
     ["Regression and inference", "Panel and fixed effects",
      "Causal designs", "Post-estimation"],
     "none", ["sp.from_stata", "sp.from_r"], "docs/guides/migration-*.md"),
    ("datasets", "Datasets Used in This Book",
     ["Bundled datasets", "Fetched datasets", "Simulated data"],
     "all", ["sp.datasets.list_datasets"], "src/statspai/datasets"),
]


def stub(n_label: str, title: str, sections, data, funcs, source) -> str:
    secs = "\n".join(f"## {s}\n" for s in sections)
    funcs_md = ", ".join(f"`{f}`" for f in funcs)
    return f"""---
stub: true
---

# {title}

::: {{.callout-note appearance="simple"}}
## Planned for this {n_label}

- **Data:** {data}
- **Functions:** {funcs_md}
- **Starting material:** {source}
:::

{secs}"""


def main() -> None:
    chap_dir = ROOT / "chapters"
    chap_dir.mkdir(exist_ok=True)
    yml_lines = ["  chapters:", "    - index.qmd"]
    outline = ["# Outline", "",
               "Generated by `tools/outline.py`. Edit the outline there.", ""]
    n = 0

    def write(path: Path, text: str) -> None:
        if path.exists() and "stub: true" not in path.read_text(encoding="utf-8"):
            return
        path.write_text(text, encoding="utf-8")

    for p_i, (ptitle, pstem, chapters) in enumerate(PARTS, 1):
        ppath = chap_dir / f"{pstem}.qmd"
        write(ppath, f"# {ptitle} {{.unnumbered}}\n")
        yml_lines += [f"    - part: chapters/{pstem}.qmd", "      chapters:"]
        outline += [f"## Part {p_i}. {ptitle}", ""]
        for stem, title, sections, data, funcs, source in chapters:
            n += 1
            path = chap_dir / f"{n:02d}-{stem}.qmd"
            write(path, stub("chapter", title, sections, data, funcs, source))
            yml_lines.append(f"        - chapters/{path.name}")
            outline.append(f"{n}. **{title}**. " + "; ".join(sections) + ".")
        outline.append("")

    yml_lines.append("  appendices:")
    outline += ["## Appendices", ""]
    for a_i, (stem, title, sections, data, funcs, source) in enumerate(APPENDICES):
        path = chap_dir / f"{chr(65 + a_i)}-{stem}.qmd"
        write(path, stub("appendix", title, sections, data, funcs, source))
        yml_lines.append(f"    - chapters/{path.name}")
        outline.append(f"{chr(65 + a_i)}. **{title}**. " + "; ".join(sections) + ".")

    quarto = ROOT / "_quarto.yml"
    text = quarto.read_text(encoding="utf-8")
    block = "\n".join(yml_lines)
    text = re.sub(r"(?ms)^  chapters:.*?(?=^\S|\Z)", block + "\n\n", text)
    quarto.write_text(text, encoding="utf-8")
    (ROOT / "OUTLINE.md").write_text("\n".join(outline) + "\n", encoding="utf-8")
    print(f"{n} chapters, {len(APPENDICES)} appendices")


if __name__ == "__main__":
    main()
