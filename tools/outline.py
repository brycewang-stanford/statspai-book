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

# The design chapters in Parts IV and V share one shape, the book's signature.
SIGNATURE = ["The question", "The identifying assumption", "Doing it by hand",
             "Asking the agent", "Reading the agent's work",
             "Where agents go wrong", "Checklist"]


def design(stem, title, question, assumption, by_hand, agent, reading, wrong,
           data, funcs, source):
    """A chapter in the signature shape: each step gets a chapter-specific tail."""
    tails = [question, assumption, by_hand, agent, reading, wrong, None]
    sections = [f"{h}: {t}" if t else h for h, t in zip(SIGNATURE, tails)]
    return (stem, title, sections, data, funcs, source)


PARTS = [
    ("The Agentic Research Desk", "part-desk", [
        ("pi-and-agent", "The PI and the Agent",
         ["What a coding agent is: Claude Code and Codex",
          "What changes in empirical research, and what does not",
          "The division of labour: you decide, the agent executes, you check",
          "Why an agent needs econometrics it can call",
          "How to read this book", "What this book is not"],
         "none", ["sp.help", "sp.agent_card"],
         "StatsPAI README, Free-Research-Crew README"),
        ("setup", "Setting Up Claude Code and Codex for Research",
         ["Installing Claude Code and Codex",
          "A research project layout",
          "Project instructions: CLAUDE.md and AGENTS.md",
          "Permissions, sandboxes and protecting raw data",
          "A Python environment with StatsPAI",
          "Version control as the agent's safety net"],
         "none", ["sp.help"],
         "Paper-WorkFlow workspace layout, Appendix C"),
        ("agent-tools", "Giving Agents Econometric Tools: MCP, Skills and Plugins",
         ["Why an agent needs tools, not just a Python prompt",
          "Self-describing functions: sp.function_schema and sp.describe_function",
          "The StatsPAI MCP server",
          "The statspai-analysis skill and the Claude Code plugin",
          "Driving Stata from an agent with stata-code",
          "Skill libraries for empirical research",
          "The same setup in Claude Code and in Codex"],
         "none",
         ["sp.function_schema", "sp.describe_function", "sp.search_functions",
          "sp.all_schemas"],
         "statspai-plugin, stata-code, Auto-Empirical-Research-Skills, "
         "docs/dev/modules/agent_mcp.md"),
        ("first-session", "Your First Agent Session",
         ["The question: returns to schooling",
          "Loading and describing the data",
          "Asking for a regression",
          "What the agent called, and why",
          "Reading the result object",
          "Asking for a table",
          "Checking the agent's answer by hand"],
         "card_1995",
         ["sp.regress", "sp.regtable", "sp.datasets.list_datasets"],
         "docs/getting-started.md"),
    ]),
    ("Directing and Checking an Agent", "part-directing", [
        ("research-brief", "Writing a Research Brief an Agent Can Follow",
         ["A prompt is not a brief",
          "Stating the causal question: sp.causal_question",
          "Putting the design and its DAG in the brief",
          "Pre-specifying the analysis plan",
          "What the agent may decide, and what it may not",
          "Brief templates that work"],
         "castle_doctrine",
         ["sp.causal_question", "sp.detect_design", "sp.recommend"],
         "docs/guides/research_tasks.md, Paper-WorkFlow Stage 0-3"),
        ("reading-agent", "Reading What the Agent Did",
         ["The transcript as a lab notebook",
          "Tool calls, arguments and result handles",
          "Data provenance and lineage",
          "Pre-flight checks: sp.preflight",
          "Auditing a result: sp.audit",
          "Reading the report block: estimate, caution, refuse",
          "Red flags in an agent's summary"],
         "castle_doctrine",
         ["sp.preflight", "sp.audit", "sp.assumption_audit"],
         "docs/dev/modules/agent_mcp.md"),
        ("cross-check", "Trust but Verify: Cross-Checking Against Stata and R",
         ["Why one implementation is not enough",
          "Running the same model in Stata with stata-code",
          "Translating do-files and R scripts",
          "How StatsPAI is checked: evidence tiers T1 to T4",
          "Known-truth simulations",
          "When references disagree"],
         "card_1995, mpdta",
         ["sp.regress", "sp.callaway_santanna", "sp.citation"],
         "docs/parity.md, docs/claims-and-evidence.md, notebooks 01 and 14 "
         "(StatsPAI vs Stata), docs/dev/modules/stata_translation.md, stata-code"),
        ("forking-paths", "The Garden of Forking Paths at Machine Speed",
         ["Why this chapter p-hacks on purpose: teaching use only",
          "How many defensible specifications are there?",
          "Watching an agent p-hack data with a true effect of zero",
          "Specification curves",
          "Honest p-values after a search",
          "Design cards and pre-registration as guardrails",
          "Prompts that invite p-hacking, and prompts that prevent it"],
         "null_panel (fetched from p-hacking-skills), simulated with sp.dgp_did",
         ["sp.dgp_did", "sp.did", "sp.sensitivity_dashboard"],
         "p-hacking-skills, Asher et al. (2026)"),
    ]),
    ("Regression with an Agent", "part-regression", [
        ("regression-inference", "Linear Regression and Inference",
         ["The conditional expectation function",
          "OLS by hand, then with sp.regress",
          "Robust and clustered standard errors",
          "Few clusters: the wild cluster bootstrap",
          "Omitted-variable bias",
          "Where agents go wrong: default standard errors",
          "Checklist"],
         "card_1995, simulated", ["sp.regress", "sp.regtable"],
         "notebook 02, docs/guides/standard_errors.md"),
        ("panel-data", "Panel Data and Fixed Effects",
         ["Within and between variation",
          "High-dimensional fixed effects with sp.feols",
          "Clustering in panels",
          "Random effects and the Hausman test",
          "Where agents go wrong: fixed effects that absorb the treatment",
          "Checklist"],
         "castle_doctrine, sasp_panel", ["sp.feols", "sp.regtable"],
         "notebook 07"),
        ("beyond-linear", "Beyond Linear: Limited Dependent Variables and Time Series",
         ["Binary outcomes: logit, probit and marginal effects",
          "Counts: Poisson and PPML",
          "Sample selection: the Heckman model",
          "Time series: ARIMA and VAR",
          "Local projections and dynamic effects",
          "Where agents go wrong: reporting coefficients as effects",
          "Checklist"],
         "thornton_hiv, macro series via sp.from_fred (fetched)",
         ["sp.logit", "sp.probit", "sp.poisson", "sp.selection", "sp.arima",
          "sp.svar"],
         "docs/guides/marginaleffects.md, docs/dev/modules/timeseries.md"),
    ]),
    ("Causal Designs, Agent-Driven", "part-designs", [
        design("potential-outcomes-rct", "Potential Outcomes and Randomized Experiments",
               "does learning your HIV status change behaviour?",
               "random assignment",
               "the difference in means and its standard error",
               "sp.ttest and sp.regress",
               "balance tables and the unit of randomization",
               "controlling for post-treatment variables",
               "thornton_hiv", ["sp.ttest", "sp.regress", "sp.power_ttest"],
               "What If ch. 1-3, notebook 03"),
        ("causal-graphs", "Causal Graphs: DAGs, Confounders and Colliders",
         ["Drawing assumptions as a graph",
          "Paths, d-separation and the backdoor criterion",
          "Confounders: the paths you must block",
          "Colliders: the paths you must not open",
          "Finding adjustment sets with sp.dag",
          "Testing what a graph implies",
          "Letting an agent draft the DAG, and checking it",
          "Checklist"],
         "simulated (sp.dag_simulate), sp.dag_examples",
         ["sp.dag", "sp.dag_examples", "sp.dag_simulate", "sp.llm_dag",
          "sp.dag_recommend_estimator"],
         "What If ch. 6-7, The Mixtape ch. 3"),
        ("bad-controls", "Bad Controls and Selection Bias",
         ["The kitchen-sink regression agents love",
          "Bad controls: conditioning on an outcome of treatment",
          "M-bias",
          "Selection bias is collider bias",
          "Mediators: when the direct effect is the question",
          "Mediation analysis with sp.mediate",
          "The front-door criterion",
          "Checklist"],
         "sp.dag_examples (bad_control_earnings, m_bias, discrimination, frontdoor)",
         ["sp.dag", "sp.dag_examples", "sp.mediate", "sp.selection", "sp.swig"],
         "What If ch. 8, Angrist and Pischke (2009) on bad controls"),
        design("matching-weighting", "Matching and Weighting",
               "did job training raise earnings?",
               "unconfoundedness and overlap, read off the DAG",
               "the propensity score and stratification",
               "sp.match, sp.ipw, sp.aipw and sp.ebalance",
               "balance and overlap diagnostics",
               "matching on post-treatment variables and ignoring overlap",
               "nsw_dw, nsw_lalonde",
               ["sp.match", "sp.ipw", "sp.aipw", "sp.ebalance"],
               "notebook 04"),
        design("instrumental-variables", "Instrumental Variables",
               "what is the return to schooling?",
               "relevance, exclusion and monotonicity",
               "two-stage least squares with NumPy",
               "sp.ivreg",
               "the first stage and weak-IV-robust inference",
               "weak instruments and an exclusion story nobody checked",
               "card_1995, angrist_krueger_1991", ["sp.ivreg", "sp.iv"],
               "notebook 05"),
        design("regression-discontinuity", "Regression Discontinuity",
               "does incumbency help win the next election?",
               "continuity at the cutoff",
               "local linear regression at the cutoff",
               "sp.rdrobust",
               "bandwidth, density test and covariate balance",
               "bandwidth shopping and high-order polynomials",
               "lee_2008_senate", ["sp.rdrobust", "sp.rdbwsensitivity"],
               "notebook 06"),
        design("difference-in-differences", "Difference-in-Differences",
               "did Medicaid expansion change outcomes?",
               "parallel trends",
               "the 2x2 table of means",
               "sp.did",
               "pre-trends and the event-study plot",
               "treating a passed pre-trend test as proof",
               "jel_medicaid (fetched), castle_doctrine", ["sp.did", "sp.event_study"],
               "docs/dev/modules/did.md"),
        design("staggered-did", "Staggered Adoption and Event Studies",
               "did castle doctrine laws change homicides?",
               "parallel trends and no anticipation, cohort by cohort",
               "the Goodman-Bacon decomposition of TWFE",
               "sp.callaway_santanna and sp.sun_abraham",
               "group-time effects, aggregation and sp.honest_did",
               "defaulting to two-way fixed effects",
               "mpdta, castle_doctrine, bacon_divorce (fetched)",
               ["sp.callaway_santanna", "sp.sun_abraham", "sp.event_study",
                "sp.honest_did"],
               "notebook 08, StatsPAI-Paper-DiD-JAE"),
        design("synthetic-control", "Synthetic Control",
               "what did Proposition 99 do to smoking?",
               "a good pre-period fit stands in for the counterfactual",
               "donor weights by constrained least squares",
               "sp.synth and sp.sdid",
               "pre-period fit and placebo inference",
               "overfitting the pre-period and choosing donors after the fact",
               "california_prop99, basque_terrorism, german_reunification",
               ["sp.synth", "sp.sdid", "sp.augsynth"],
               "notebook 09"),
    ]),
    ("Machine Learning, Heterogeneity and Time-Varying Treatments", "part-ml", [
        design("double-ml", "Double/Debiased Machine Learning",
               "what is the effect once many controls enter flexibly?",
               "unconfoundedness given high-dimensional controls",
               "orthogonal scores and cross-fitting",
               "sp.dml",
               "learner choice and sp.dml_diagnostics",
               "tuning learners until the estimate is significant",
               "401(k) data (fetched via DoubleML)",
               ["sp.dml", "sp.dml_diagnostics", "sp.dml_sensitivity"],
               "notebook 12, StatsPAI-Paper-ML4CI-JAE"),
        design("heterogeneous-effects", "Heterogeneous Effects and Causal Forests",
               "who benefits most from treatment?",
               "unconfoundedness, now for each subgroup",
               "meta-learners: S, T and X",
               "sp.metalearner, sp.auto_cate and sp.policy_tree",
               "calibration tests and gain curves",
               "subgroup fishing",
               "currency_union_panel, simulated",
               ["sp.metalearner", "sp.auto_cate", "sp.cate_eval", "sp.policy_tree"],
               "notebook 11"),
        design("g-methods", "Time-Varying Treatments and G-Methods",
               "what if everyone had quit smoking?",
               "sequential exchangeability, under treatment-confounder feedback",
               "the g-formula and target trial emulation",
               "sp.ipw, sp.msm and sp.ltmle",
               "weights, positivity and the emulated trial",
               "adjusting for time-varying confounders by regression",
               "nhefs", ["sp.ipw", "sp.msm", "sp.tmle", "sp.ltmle"],
               "What If ch. 12-22, notebook 10, docs/guides/whatif_nhefs.md"),
    ]),
    ("From Estimate to Paper, with Agents", "part-paper", [
        ("sensitivity", "Sensitivity and Robustness, Audited",
         ["How strong would a confounder have to be?",
          "Omitted variable bias with sp.sensemakr",
          "E-values and Oster bounds",
          "Design-specific checks: DiD, RD and synthetic control",
          "Robustness the agent should run without being asked",
          "Checklist"],
         "nsw_lalonde, nhefs",
         ["sp.sensemakr", "sp.evalue", "sp.oster_bounds", "sp.honest_did",
          "sp.sensitivity_dashboard"],
         "notebook 04, AER-Skills aer-robustness"),
        ("tables-replication", "Tables, Figures and the Replication Package",
         ["Publication tables with sp.regtable",
          "Figures from results",
          "Citing the methods you used: sp.bibtex",
          "A replication package from day one",
          "Verifying the package",
          "Meeting the AEA data and code policy"],
         "castle_doctrine",
         ["sp.regtable", "sp.paper_tables", "sp.replication_pack",
          "sp.verify_replication_pack", "sp.bibtex"],
         "docs/guides (export), AER-Skills aer-replication and aer-tables-figures"),
        ("writing-with-skills", "Writing the Paper with Skills",
         ["What a skill is, and what it is not",
          "Literature review with agents",
          "Journal skills: what AER, QJE and others expect",
          "A staged workflow with quality gates",
          "Simulated referees and responses",
          "Keeping the agent's prose honest"],
         "castle_doctrine", ["sp.paper"],
         "AER-Skills, Awesome-Journal-Skills, Paper-WorkFlow, lit-review-agent-tools"),
        ("research-crews", "Research Crews: Multiple Agents, One PI",
         ["From one agent to a crew",
          "Roles: PI, research assistant, reviewer",
          "Handing work between agents",
          "Running analyses in parallel without losing track",
          "Where crews go wrong"],
         "any", ["sp.workflow"],
         "Free-Research-Crew"),
        ("evaluating-agents", "Evaluating Research Agents",
         ["Why causal inference needs agent benchmarks",
          "Known-truth tasks: simulated data with a known effect",
          "Scoring an agent: the estimate, the design choice and the report",
          "Running the same task many times",
          "What agents get right, and what they get wrong",
          "CausalAgentBench: a benchmark in preparation",
          "What this means for your own work"],
         "simulated with sp.dgp_did, sp.dgp_iv, sp.dgp_rd and sp.dag_simulate",
         ["sp.dgp_did", "sp.dgp_iv", "sp.dgp_rd", "sp.dgp_observational",
          "sp.dag_simulate"],
         "CausalAgentBench (in preparation), p-hacking-skills eval/"),
    ]),
]

APPENDICES = [
    ("translation-table", "Stata, R, StatsPAI and MCP Translation Table",
     ["Regression and inference", "Panel and fixed effects",
      "Causal designs", "Post-estimation", "MCP tool names"],
     "none", ["sp.function_schema"], "docs/guides/migration-*.md"),
    ("datasets", "Datasets Used in This Book",
     ["Bundled datasets", "Fetched datasets", "Simulated data"],
     "all", ["sp.datasets.list_datasets"], "src/statspai/datasets"),
    ("templates", "Prompt, Brief and Project Instruction Templates",
     ["CLAUDE.md for an empirical project", "AGENTS.md for Codex",
      "A research brief", "A design card", "A review prompt"],
     "none", ["sp.causal_question"], "Paper-WorkFlow, AER-Skills"),
    ("mcp-reference", "StatsPAI MCP Tool Reference",
     ["Data tools", "Estimator tools", "Diagnostic and audit tools",
      "Sensitivity tools", "Citation tools"],
     "none", ["sp.all_schemas"], "docs/dev/modules/agent_mcp.md"),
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
