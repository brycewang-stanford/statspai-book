"""Single source for the book's table of contents.

Run ``python tools/outline.py`` to (re)generate the chapter stubs, the part
pages, the ``book.chapters`` block of ``_quarto.yml`` and ``OUTLINE.md``.
A stub is never overwritten or deleted once it holds real text (no
``stub: true`` line). Stubs the outline no longer names are removed.
"""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Each chapter: (file stem, title, sections, data, functions, Stata
# counterpart, source material)

# The book's rule: every design is read against the randomized experiment it
# stands in for. Observational and quasi-experimental chapters share this shape.
DESIGN = ["The question", "The target trial", "What replaces randomization",
          "Doing it by hand", "In StatsPAI, Stata and R",
          "Asking the agent, and where agents go wrong",
          "Against the experimental benchmark", "Checklist"]

# Chapters about experiments themselves share this shape.
EXPERIMENT = ["The question", "The design", "Doing it by hand",
              "In StatsPAI, Stata and R",
              "Asking the agent, and where agents go wrong",
              "Where this returns in observational data", "Checklist"]


def _shaped(shape, stem, title, tails, data, funcs, stata, source):
    tails = list(tails) + [None]
    assert len(tails) == len(shape), stem
    sections = [f"{h}: {t}" if t else h for h, t in zip(shape, tails)]
    return (stem, title, sections, data, funcs, stata, source)


def design(stem, title, question, trial, replaces, by_hand, code, agent,
           benchmark, data, funcs, stata, source, extra=()):
    """An observational or quasi-experimental design chapter.

    `extra` sections come between the benchmark and the checklist.
    """
    chapter = _shaped(DESIGN, stem, title,
                      [question, trial, replaces, by_hand, code, agent, benchmark],
                      data, funcs, stata, source)
    chapter[2][-1:-1] = list(extra)
    return chapter


def experiment(stem, title, question, the_design, by_hand, code, agent,
               returns, data, funcs, stata, source):
    """A chapter about a randomized design."""
    return _shaped(EXPERIMENT, stem, title,
                   [question, the_design, by_hand, code, agent, returns],
                   data, funcs, stata, source)


# Each part: (title, file stem, one-paragraph description, chapters)
PARTS = [
    ("Questions, Tools and a First Analysis", "part-start",
     "A causal question can be written as potential outcomes, as a causal "
     "graph, or as the protocol of a trial. This part introduces the three, "
     "sets up StatsPAI, Stata and a coding agent, and runs one analysis in "
     "all of them.",
     [
        ("causal-questions", "Causal Questions in Three Languages",
         ["Association is not causation: one dataset, two answers",
          "Potential outcomes: the language of economics and statistics",
          "Causal graphs: the language of computer science",
          "The target trial: the language of epidemiology",
          "One question written three ways",
          "The rule of this book: compare every estimate with an experiment",
          "Who this book is for, and how to read it", "Summary"],
         "simulated", ["sp.regress", "sp.dag", "sp.target_trial_protocol",
                       "sp.causal_question"],
         "regress",
         "What If ch. 1, Imbens and Rubin ch. 1, Mostly Harmless Econometrics "
         "ch. 1"),
        ("setup", "Setting Up: StatsPAI, Stata and a Coding Agent",
         ["A Python environment with StatsPAI",
          "Stata and R beside Python: stata-code",
          "Claude Code and Codex",
          "The StatsPAI MCP server, skills and plugins",
          "A research project layout and project instructions",
          "Protecting raw data: permissions and version control",
          "Checklist"],
         "none",
         ["sp.help", "sp.function_schema", "sp.describe_function",
          "sp.search_functions"],
         "none (installation)",
         "statspai-plugin, stata-code, docs/dev/modules/agent_mcp.md, "
         "Paper-WorkFlow workspace layout"),
        ("first-analysis", "A First Analysis, Three Ways",
         ["The question: returns to schooling",
          "In StatsPAI: sp.regress",
          "In Stata and in R: regress and feols",
          "Reading the two outputs side by side",
          "Asking the agent for the same regression",
          "What the agent called, and why",
          "How this book shows Stata and R code",
          "What this regression does not tell us", "Summary"],
         "card_1995",
         ["sp.regress", "sp.regtable", "sp.datasets.list_datasets"],
         "regress, esttab",
         "docs/getting-started.md, notebook 01 (StatsPAI vs Stata)"),
     ]),
    ("The Randomized Experiment: The Benchmark", "part-experiments",
     "Randomization is the one assignment rule under which a comparison of "
     "means is a causal effect without further assumptions. This part teaches "
     "experiments in full: design, inference, regression adjustment, and the "
     "ways experiments break. Every later chapter is compared with them.",
     [
        ("potential-outcomes", "Potential Outcomes and Causal Estimands",
         ["Potential outcomes and the individual effect nobody observes",
          "Average effects: ATE, ATT and conditional effects",
          "Effect measures: risk difference, risk ratio and odds ratio",
          "The assignment mechanism",
          "Selection bias: why a comparison of means can mislead",
          "Consistency, no interference and well-defined treatments",
          "In StatsPAI, Stata and R: effect measures from a 2x2 table",
          "Checklist"],
         "simulated, thornton_hiv",
         ["sp.dgp_rct", "sp.risk_difference", "sp.relative_risk",
          "sp.odds_ratio", "sp.number_needed_to_treat"],
         "cs, csi, tabulate",
         "What If ch. 1 and 4, Ding ch. 1-2, Imbens and Rubin ch. 1 and 3"),
        experiment("randomized-experiments", "The Completely Randomized Experiment",
                   "do cash incentives make people collect their HIV test results?",
                   "complete randomization and exchangeability",
                   "the difference in means, Neyman's variance and Fisher's "
                   "randomization test",
                   "sp.ttest and sp.ri_test; ttest and ritest",
                   "testing balance as if it were a hypothesis",
                   "exchangeability becomes an assumption",
                   "thornton_hiv",
                   ["sp.ttest", "sp.ri_test", "sp.balance_table", "sp.randomize"],
                   "ttest, ritest (community), permute",
                   "What If ch. 2, Ding ch. 3-4, Imbens and Rubin ch. 5-6, "
                   "notebook 03"),
        experiment("regression-in-experiments", "Regression in Experiments",
                   "does adjusting for covariates change the answer, or only "
                   "the precision?",
                   "randomization justifies the regression, not the reverse",
                   "OLS as a difference in means, and the interacted (Lin) "
                   "adjustment",
                   "sp.regress and sp.ancova; regress with vce(robust)",
                   "controlling for post-treatment variables",
                   "outcome regression and omitted-variable bias",
                   "thornton_hiv, simulated",
                   ["sp.regress", "sp.lm_lin", "sp.ancova", "sp.regtable"],
                   "regress, vce(robust), margins",
                   "Ding ch. 5-6 and 9, Mostly Harmless Econometrics ch. 2-3, "
                   "notebook 02, docs/guides/standard_errors.md"),
        experiment("cluster-block-power",
                   "Blocked and Cluster-Randomized Experiments, and Power",
                   "how many villages does the trial need?",
                   "blocks, matched pairs and clusters as the unit of "
                   "randomization",
                   "the design effect and the minimum detectable effect",
                   "sp.power_rct and sp.wild_cluster_bootstrap; power and "
                   "boottest",
                   "standard errors at the wrong level",
                   "clustering in panels and matched designs",
                   "simulated with sp.dgp_cluster_rct",
                   ["sp.power_rct", "sp.power_cluster_rct", "sp.dgp_cluster_rct",
                    "sp.cluster_matched_pair", "sp.wild_cluster_bootstrap"],
                   "power twomeans, vce(cluster), boottest (community)",
                   "Ding ch. 5 and 7, Imbens and Rubin ch. 9-10, Gerber and "
                   "Green ch. 3-4"),
        experiment("broken-experiments",
                   "When Experiments Break: Noncompliance, Attrition and "
                   "Interference",
                   "does learning your HIV status change behaviour?",
                   "an encouragement that not everyone takes up",
                   "intention-to-treat, the Wald ratio and the complier "
                   "average effect",
                   "sp.ivreg and sp.lee_bounds; ivregress and leebounds",
                   "per-protocol comparisons and dropped attriters",
                   "instrumental variables, selection bias and spillovers",
                   "thornton_hiv",
                   ["sp.ivreg", "sp.lee_bounds", "sp.attrition_test",
                    "sp.principal_strat", "sp.spillover"],
                   "ivregress 2sls, leebounds (community)",
                   "Gerber and Green ch. 5-8, Ding ch. 21, Imbens and Rubin "
                   "ch. 23-24"),
        experiment("online-experiments", "Online Experiments: A/B Tests at Scale",
                   "did the new ranking raise engagement?",
                   "randomized traffic, checked for sample ratio mismatch",
                   "CUPED as regression adjustment with a pre-period outcome",
                   "sp.cuped, sp.srm_test and sp.group_sequential; regress "
                   "and gsbounds",
                   "peeking at results and stopping early",
                   "off-policy evaluation and geo-level designs",
                   "simulated",
                   ["sp.cuped", "sp.srm_test", "sp.group_sequential", "sp.msprt",
                    "sp.bandit_experiment", "sp.switchback"],
                   "regress (CUPED by hand), gsbounds",
                   "Facure, Causal Inference in Python ch. 2 and 10"),
     ]),
    ("From Experiments to Observational Data", "part-bridge",
     "Without randomization, the experiment has to be written down and then "
     "argued for. This part gives the three tools for that argument: the "
     "target trial protocol, the causal graph and the list of biases. It ends "
     "by measuring how far observational estimates fall from an experiment "
     "run on the same programme.",
     [
        ("target-trial", "The Target Trial",
         ["An observational study as a trial you could not run",
          "The protocol: eligibility, strategies, assignment, follow-up, "
          "outcome, contrast",
          "Time zero and immortal time bias",
          "Exchangeability, positivity and consistency",
          "Writing and checking a protocol with sp.target_trial",
          "In Stata and in R: splitting the follow-up",
          "Asking the agent, and where agents go wrong: a protocol written "
          "after the results",
          "Checklist"],
         "nhefs",
         ["sp.target_trial_protocol", "sp.target_trial_emulate",
          "sp.immortal_time_check", "sp.clone_censor_weight",
          "sp.causal_question"],
         "stset, stsplit (no single command)",
         "What If ch. 3 and 22, docs/guides/whatif_nhefs.md"),
        ("causal-graphs", "Causal Graphs and Structural Causal Models",
         ["Drawing assumptions as a graph",
          "Structural causal models and the do-operator",
          "Paths, d-separation and the backdoor criterion",
          "What randomization does to a graph: it deletes the arrows into "
          "treatment",
          "Finding adjustment sets with sp.dag",
          "Single-world intervention graphs: graphs and potential outcomes "
          "together",
          "Can a graph be learned from data? Causal discovery",
          "Asking the agent, and where agents go wrong: a graph nobody "
          "checked",
          "Checklist"],
         "simulated (sp.dag_simulate), sp.dag_examples",
         ["sp.dag", "sp.dag_examples", "sp.dag_simulate", "sp.identify",
          "sp.swig", "sp.llm_dag", "sp.pc_algorithm", "sp.notears"],
         "none (DAGitty outside Stata)",
         "What If ch. 6-7, Applied Causal Inference Powered by ML and AI "
         "ch. 6-8, The Mixtape ch. 3"),
        ("bias", "Confounding, Selection Bias and Measurement Bias",
         ["Three ways to differ from an experiment",
          "Confounding: open backdoor paths",
          "Selection bias is collider bias",
          "Sample selection and the Heckman model",
          "Bad controls: conditioning on an outcome of treatment",
          "M-bias and the kitchen-sink regression",
          "Measurement error in treatment, outcome and confounders",
          "In StatsPAI, Stata and R",
          "Checklist"],
         "sp.dag_examples (bad_control_earnings, m_bias), simulated",
         ["sp.dag", "sp.dag_examples", "sp.heckman", "sp.simex",
          "sp.negative_control_outcome"],
         "heckman, simex (community)",
         "What If ch. 7-9, Angrist and Pischke (2009) on bad controls, Ding "
         "ch. 16"),
        ("experimental-benchmark",
         "The Experimental Benchmark: How Far Off Is Observational Data?",
         ["The question: did job training raise earnings?",
          "The experiment: the NSW randomized evaluation",
          "Replacing the control group with survey data",
          "Naive comparisons against the experimental answer",
          "What a benchmark comparison can and cannot show",
          "Known-truth simulation when no experiment exists",
          "In StatsPAI, Stata and R",
          "How later chapters use this benchmark"],
         "nsw_dw, nsw_lalonde",
         ["sp.ttest", "sp.regress", "sp.balance_vs_randomization",
          "sp.rwd_rct_concordance", "sp.dgp_observational"],
         "ttest, regress, teffects",
         "LaLonde (1986), Dehejia and Wahba (1999), notebook 04"),
     ]),
    ("Emulating a Conditionally Randomized Experiment", "part-unconfounded",
     "If treatment is as good as random among units with the same covariates, "
     "an observational study is a stratified experiment whose assignment "
     "probabilities must be estimated. The chapters in this part differ only "
     "in what they model: the outcome, the treatment, or both.",
     [
        design("outcome-regression", "Outcome Regression and Standardization",
               "what if everyone had quit smoking?",
               "randomize quitting within levels of the confounders",
               "conditional exchangeability and a correct outcome model",
               "standardization: predict under each treatment, then average",
               "sp.g_computation and sp.margins; teffects ra and margins",
               "reporting a logit coefficient as the effect",
               "the NSW experiment and a known-truth simulation",
               "nhefs, nsw_lalonde",
               ["sp.g_computation", "sp.regress", "sp.logit", "sp.poisson",
                "sp.margins"],
               "teffects ra, logit, poisson, margins",
               "What If ch. 11, 13 and 15, docs/guides/marginaleffects.md"),
        design("propensity-score", "The Propensity Score: Matching and Weighting",
               "did job training raise earnings?",
               "a stratified experiment with unknown assignment probabilities",
               "unconfoundedness and overlap",
               "the propensity score, stratification and inverse probability "
               "weights",
               "sp.match, sp.ipw and sp.ebalance; teffects psmatch and "
               "teffects ipw",
               "matching on post-treatment variables and ignoring overlap",
               "balance as in a trial, and the NSW experimental estimate",
               "nsw_dw, nsw_lalonde",
               ["sp.match", "sp.ipw", "sp.ebalance", "sp.propensity_score",
                "sp.love_plot", "sp.overlap_plot", "sp.balance_vs_randomization"],
               "teffects psmatch, teffects ipw, tebalance, psmatch2 and "
               "ebalance (community)",
               "What If ch. 12 and 15, Ding ch. 11 and 15, Imbens and Rubin "
               "ch. 12-18, notebook 04"),
        design("doubly-robust", "Doubly Robust Estimation: AIPW and TMLE",
               "what if both of our models are a little wrong?",
               "the same trial as the last two chapters",
               "unconfoundedness, with either the outcome model or the "
               "treatment model correct",
               "the augmented inverse probability weighted estimator",
               "sp.aipw and sp.tmle; teffects aipw and eltmle",
               "choosing the estimator after seeing the estimates",
               "four estimators against the NSW experiment",
               "nhefs, nsw_lalonde",
               ["sp.aipw", "sp.tmle", "sp.super_learner"],
               "teffects aipw, teffects ipwra, eltmle (community)",
               "Ding ch. 12, Targeted Learning in R, What If ch. 13"),
        design("double-ml", "Double/Debiased Machine Learning",
               "what is the effect once many controls enter flexibly?",
               "randomize within cells too many to list",
               "unconfoundedness given high-dimensional controls",
               "orthogonal scores and cross-fitting",
               "sp.dml; ddml and xporegress",
               "tuning learners until the estimate is significant",
               "machine-learning adjustment in a trial, where the truth is known",
               "401(k) data (fetched via DoubleML), simulated",
               ["sp.dml", "sp.dml_diagnostics", "sp.dml_sensitivity",
                "sp.rlasso"],
               "ddml and pdslasso (community), dsregress, xporegress",
               "Applied Causal Inference Powered by ML and AI ch. 4, 5 and 10, "
               "notebook 12, StatsPAI-Paper-ML4CI-JAE"),
        design("heterogeneous-effects",
               "Heterogeneous Effects and Policy Learning",
               "who benefits most from treatment?",
               "a trial large enough to estimate effects by subgroup",
               "unconfoundedness within each subgroup",
               "effect modification by stratification, then meta-learners: "
               "S, T and X",
               "sp.metalearner, sp.causal_forest and sp.policy_tree; "
               "interactions with margins",
               "subgroup fishing",
               "pre-specified subgroups in a trial, and calibration on "
               "experimental data",
               "thornton_hiv, simulated",
               ["sp.metalearner", "sp.causal_forest", "sp.auto_cate",
                "sp.cate_eval", "sp.policy_tree", "sp.conformal_ite"],
               "regress with interactions, margins, cate (Stata 19)",
               "What If ch. 4, Applied Causal Inference Powered by ML and AI "
               "ch. 14-15, Facure ch. 18-21, notebook 11"),
        ("sensitivity", "Sensitivity to Unmeasured Confounding",
         ["Randomization balances what you did not measure; adjustment "
          "does not",
          "How strong would a confounder have to be? sp.sensemakr",
          "E-values",
          "Rosenbaum bounds for matched studies",
          "Negative controls and proximal inference",
          "Partial identification: bounds without the assumption",
          "In StatsPAI, Stata and R",
          "Asking the agent, and where agents go wrong: sensitivity "
          "analysis as decoration",
          "Checklist"],
         "nsw_lalonde, nhefs",
         ["sp.sensemakr", "sp.evalue", "sp.oster_bounds", "sp.rosenbaum_bounds",
          "sp.negative_control_outcome", "sp.proximal", "sp.manski_bounds"],
         "sensemakr, evalue, psacalc and rbounds (all community)",
         "Ding ch. 17-19, Rosenbaum, Design of Observational Studies, "
         "AER-Skills aer-robustness"),
     ]),
    ("Natural Experiments", "part-natural",
     "Sometimes someone else randomized, or something close to it: a lottery, "
     "a cutoff, the timing of a law. Each chapter in this part names the "
     "experiment the design resembles and the assumption that stands where "
     "randomization would be.",
     [
        design("instrumental-variables", "Instrumental Variables",
               "what is the return to schooling?",
               "an encouragement design that randomizes the instrument, not "
               "the treatment",
               "relevance, exclusion and monotonicity",
               "the Wald ratio and two-stage least squares with NumPy",
               "sp.ivreg; ivregress 2sls and ivreg2",
               "weak instruments and an exclusion story nobody checked",
               "the noncompliance experiment of Chapter 8, where the "
               "instrument was randomized",
               "card_1995, angrist_krueger_1991, thornton_hiv, china_shock (fetched)",
               ["sp.ivreg", "sp.iv", "sp.anderson_rubin_test", "sp.iv_bounds",
                "sp.mendelian_randomization"],
               "ivregress 2sls, estat firststage, ivreg2 and weakiv "
               "(community)",
               "What If ch. 16, Ding ch. 21-25, Mostly Harmless Econometrics "
               "ch. 4, notebook 05",
               extra=["An instrument made of many shocks: shift-share "
                      "designs with sp.bartik",
                      "An instrument made of people: the magistrate on duty"]),
        design("regression-discontinuity", "Regression Discontinuity",
               "does incumbency help win the next election?",
               "randomize treatment among units at the cutoff",
               "continuity at the cutoff, or local randomization near it",
               "local linear regression at the cutoff",
               "sp.rdrobust; rdrobust",
               "bandwidth shopping and high-order polynomials",
               "randomization inference in a window, and density and "
               "covariate checks as balance tests",
               "lee_2008_senate",
               ["sp.rdrobust", "sp.rdplot", "sp.rddensity", "sp.rdrandinf",
                "sp.rdbwsensitivity"],
               "rdrobust, rdplot, rddensity, rdlocrand (all community)",
               "Cattaneo, Idrobo and Titiunik, Foundations and Extensions, "
               "notebook 06"),
        ("panel-data", "Panel Data and Fixed Effects",
         ["Within and between variation",
          "What fixed effects adjust for, and what they cannot",
          "The experiment a fixed-effects regression imitates",
          "High-dimensional fixed effects: sp.feols and reghdfe",
          "Clustering in panels",
          "Random effects and the Hausman test",
          "Asking the agent, and where agents go wrong: fixed effects that "
          "absorb the treatment",
          "Checklist"],
         "castle_doctrine, sasp_panel",
         ["sp.feols", "sp.hausman_test", "sp.regtable"],
         "xtreg, reghdfe (community), hausman",
         "Mostly Harmless Econometrics ch. 5, notebook 07"),
        design("difference-in-differences", "Difference-in-Differences",
               "did Medicaid expansion change outcomes?",
               "randomize which states expand",
               "parallel trends and no anticipation",
               "the 2x2 table of means",
               "sp.did and sp.event_study; didregress",
               "treating a passed pre-trend test as proof",
               "simulated data where expansion is randomized, then selected",
               "jel_medicaid (fetched), simulated with sp.dgp_did",
               ["sp.did", "sp.did_2x2", "sp.event_study", "sp.power_did",
                "sp.dgp_did"],
               "didregress, xtdidregress, reghdfe (community)",
               "Mostly Harmless Econometrics ch. 5, de Chaisemartin and "
               "D'Haultfoeuille ch. 3, docs/dev/modules/did.md",
               extra=["Where there should be no effect: falsification tests",
                      "A second comparison group: triple differences with "
                      "sp.ddd",
                      "When treatment comes in doses: "
                      "sp.cgs_continuous_did"]),
        design("staggered-did", "Staggered Adoption and Event Studies",
               "did castle doctrine laws change homicides?",
               "a stepped-wedge trial that randomizes when each state adopts",
               "parallel trends and no anticipation, cohort by cohort",
               "the Goodman-Bacon decomposition of two-way fixed effects",
               "sp.callaway_santanna and sp.sun_abraham; csdid and "
               "eventstudyinteract",
               "defaulting to two-way fixed effects",
               "a simulated staggered rollout with randomized timing, and "
               "sp.honest_did",
               "mpdta, castle_doctrine, bacon_divorce (fetched)",
               ["sp.callaway_santanna", "sp.sun_abraham",
                "sp.bacon_decomposition", "sp.honest_did",
                "sp.cluster_staggered_rollout"],
               "csdid, eventstudyinteract, bacondecomp, did_multiplegt_dyn, "
               "honestdid (all community)",
               "de Chaisemartin and D'Haultfoeuille ch. 4-6, notebook 08, "
               "StatsPAI-Paper-DiD-JAE"),
        design("synthetic-control", "Synthetic Control",
               "what did Proposition 99 do to smoking?",
               "randomize which one state passes the law",
               "a good pre-period fit stands in for the counterfactual",
               "donor weights by constrained least squares",
               "sp.synth and sp.sdid; synth and sdid",
               "overfitting the pre-period and choosing donors after the fact",
               "placebo-in-space as a randomization test",
               "california_prop99, basque_terrorism, german_reunification",
               ["sp.synth", "sp.sdid", "sp.augsynth",
                "sp.synth_experimental_design"],
               "synth, synth_runner, sdid (all community)",
               "The Mixtape ch. 10, notebook 09"),
     ]),
    ("Treatments over Time and Mechanisms", "part-time",
     "Treatments that change over time, outcomes that are times to an event, "
     "and questions about why an effect occurs. The benchmark here is a "
     "sequentially randomized trial.",
     [
        design("g-methods", "Time-Varying Treatments and G-Methods",
               "what if everyone had stayed on treatment throughout "
               "follow-up?",
               "a sequentially randomized trial",
               "sequential exchangeability, under treatment-confounder "
               "feedback",
               "the g-formula on a two-period example",
               "sp.gformula, sp.msm and sp.ltmle; gformula and weighted "
               "regression",
               "adjusting for time-varying confounders by regression",
               "simulated data from a sequentially randomized trial with a "
               "known answer",
               "nhefs, simulated",
               ["sp.gformula", "sp.msm", "sp.g_estimation", "sp.ltmle",
                "sp.clone_censor_weight"],
               "gformula (community), logit with pweights",
               "What If ch. 12-14 and 19-21, notebook 10, "
               "docs/guides/whatif_nhefs.md"),
        design("survival", "Causal Survival Analysis",
               "does quitting smoking delay death?",
               "randomize at time zero and follow everyone to the end",
               "exchangeability at baseline and independent censoring",
               "survival curves from a pooled logistic model",
               "sp.kaplan_meier, sp.cox and sp.ipcw; sts, stcox and stcrreg",
               "reading a hazard ratio as a causal effect",
               "survival curves by arm in a trial, and why hazard ratios "
               "carry built-in selection",
               "nhefs",
               ["sp.kaplan_meier", "sp.cox", "sp.cuminc", "sp.ipcw",
                "sp.causal_survival", "sp.ltmle_survival"],
               "stset, sts graph, stcox, stcrreg, stteffects",
               "What If ch. 17"),
        ("mediation", "Mediation and Mechanisms",
         ["The question: how much of the effect runs through the mediator?",
          "Why randomizing treatment does not randomize the mediator",
          "Controlled, natural and interventional effects",
          "What replaces randomization: sequential ignorability",
          "Mediation analysis: sp.mediate, and mediate in Stata",
          "The front-door criterion",
          "Principal stratification",
          "Asking the agent, and where agents go wrong: controlling for the "
          "mediator",
          "Checklist"],
         "sp.dag_examples (frontdoor, discrimination), simulated",
         ["sp.mediate", "sp.mediate_interventional", "sp.mediate_sensitivity",
          "sp.frontdoor", "sp.principal_strat"],
         "mediate (Stata 18), paramed and medeff (community)",
         "What If ch. 23, Ding ch. 26-28, Gerber and Green ch. 10"),
     ]),
    ("Beyond One Study", "part-beyond",
     "An experiment answers its question for the people in it. This part "
     "moves results to other populations, combines trials with observational "
     "data, and evaluates a new policy from logged data.",
     [
        ("transport", "From the Trial to the Target Population",
         ["Internal and external validity",
          "Generalizing a trial to the population it was sampled from",
          "Transporting a trial to a different population",
          "Do trials and observational studies agree? "
          "sp.rwd_rct_concordance",
          "Combining studies: meta-analysis",
          "In StatsPAI, Stata and R",
          "Asking the agent, and where agents go wrong: treating a trial "
          "estimate as universal",
          "Checklist"],
         "nsw_dw, nsw_lalonde, simulated",
         ["sp.transport", "sp.rwd_rct_concordance", "sp.meta_analysis",
          "sp.meta_regression"],
         "meta (transport by hand with weights)",
         "What If ch. 4, Gerber and Green ch. 11"),
        design("off-policy", "Off-Policy Evaluation",
               "how would a new targeting rule have performed?",
               "an A/B test of the new policy against the old",
               "logged assignment probabilities and overlap",
               "inverse propensity scoring on logged data",
               "sp.ope; no Stata counterpart",
               "evaluating a policy outside the support of the logs",
               "logs from a randomized policy, where the A/B answer is known",
               "simulated",
               ["sp.ope", "sp.policy_value", "sp.policy_learning"],
               "none",
               "Facure, Causal Inference in Python ch. 6-7, "
               "docs/dev/modules (ope)"),
     ]),
    ("From Estimate to Paper, with Agents", "part-paper",
     "An agent can run a hundred specifications in the time it takes to read "
     "one. This part covers the discipline that keeps the result honest: "
     "pre-specification, cross-checks against Stata, a replication package, "
     "and how to direct and evaluate the agent.",
     [
        ("forking-paths", "The Garden of Forking Paths at Machine Speed",
         ["Why this chapter p-hacks on purpose: teaching use only",
          "A trial has a protocol; an observational study has forking paths",
          "Watching an agent p-hack data with a true effect of zero",
          "Specification curves",
          "Honest p-values after a search",
          "Pre-registration and design cards as guardrails",
          "Prompts that invite p-hacking, and prompts that prevent it"],
         "null_panel (fetched from p-hacking-skills), simulated with sp.dgp_did",
         ["sp.dgp_did", "sp.did", "sp.spec_curve", "sp.preregister",
          "sp.romano_wolf"],
         "speccurve and rwolf (community)",
         "p-hacking-skills, Asher et al. (2026)"),
        ("tables-replication", "Tables, Replication and Cross-Checks Against Stata",
         ["Publication tables: sp.regtable and esttab",
          "Figures from results",
          "Running the same model in Stata with stata-code",
          "How StatsPAI is checked: evidence tiers T1 to T4",
          "When StatsPAI and Stata disagree",
          "Citing the methods you used: sp.bibtex",
          "A replication package from day one",
          "Meeting the AEA data and code policy"],
         "castle_doctrine, card_1995, mpdta",
         ["sp.regtable", "sp.paper_tables", "sp.replication_pack",
          "sp.verify_replication_pack", "sp.bibtex"],
         "esttab, etable, collect",
         "docs/parity.md, docs/claims-and-evidence.md, notebooks 01 and 14 "
         "(StatsPAI vs Stata), AER-Skills aer-replication and "
         "aer-tables-figures"),
        ("directing-agents", "Directing and Auditing an Agent",
         ["A prompt is not a brief",
          "The brief as a trial protocol: sp.causal_question",
          "What the agent may decide, and what it may not",
          "Design before outcome: a run in three files",
          "The transcript as a lab notebook",
          "Pre-flight checks and audits: sp.preflight and sp.audit",
          "Reading the report block: estimate, caution, refuse",
          "Red flags in an agent's summary"],
         "castle_doctrine",
         ["sp.causal_question", "sp.detect_design", "sp.recommend",
          "sp.preflight", "sp.audit", "sp.assumption_audit"],
         "none",
         "docs/guides/research_tasks.md, docs/dev/modules/agent_mcp.md, "
         "Paper-WorkFlow Stage 0-3"),
        ("crews-evaluation", "Writing, Research Crews and Evaluating Agents",
         ["Writing the paper with skills",
          "Simulated referees, and keeping the agent's prose honest",
          "From one agent to a crew: PI, research assistant, reviewer",
          "Known-truth tasks: simulated data with a known effect",
          "Scoring an agent: the estimate, the design choice and the report",
          "Three real agents in the analyst's chair",
          "What agents get right, and what they get wrong"],
         "simulated with sp.dgp_did, sp.dgp_iv, sp.dgp_rd and sp.dag_simulate",
         ["sp.paper", "sp.workflow", "sp.dgp_did", "sp.dgp_iv", "sp.dgp_rd",
          "sp.dgp_observational"],
         "none",
         "AER-Skills, Free-Research-Crew, CausalAgentBench (in preparation)"),
        ("machine-made-data",
         "Machine-Made Data: Texts, Images and Language Models",
         ["Four jobs for a model", "Measurement before language models",
          "A label that is 98 per cent right",
          "When the errors follow the outcome", "Which model, which prompt",
          "The text as a confounder", "Forecasting, or reciting",
          "Simulated respondents", "A model as the estimator",
          "Asking an agent for a column"],
         "simulated",
         ["sp.llm_annotator_correct", "sp.ppi_mean",
          "sp.text_treatment_effect"],
         "none",
         "Ludwig, Mullainathan and Rambachan (2025), Battaglia et al. (2025), "
         "Egami et al. (2023)"),
     ]),
    ("Scales and Clocks", "part-scales",
     "Every dataset has a unit of measurement and a calendar, and both can "
     "make an effect or hide one. This part is a second reading of the book's "
     "methods from those two sides: the scale the outcome is written on, and "
     "the case where time itself is the only comparison.",
     [
        ("outcome-scale",
         "The Outcome and Its Scale: Logs, Counts, Ratios and Ratings",
         ["One experiment, eight answers",
          "Per cent for the typical person, per cent on the bill",
          "Zero has no logarithm", "Poisson without Poisson data",
          "In StatsPAI, Stata and R", "A dummy for every person",
          "Those who did, and those who did not",
          "Per cent for whom, when there is an instrument",
          "Standard deviations of whom",
          "When the denominator is itself an estimate",
          "A scale with no unit",
          "Asking the agent, and where agents go wrong", "Checklist"],
         "RAND health insurance experiment, Tennessee STAR, card_1995 and others",
         ["sp.poisson", "sp.nbreg", "sp.logit", "sp.clogit", "sp.ivpoisson",
          "sp.margins", "sp.nlcom"],
         "poisson, nbreg, clogit, ivpoisson, margins, nlcom",
         "the bookshelf of Appendix H; chapters 4, 14, 20 and 22"),
        ("time-comparison", "When Time Is the Only Comparison",
         ["One series, before and after",
          "Memory: why more years can make it worse",
          "A counterfactual whose error grows", "Hide the date",
          "A window short enough", "The date inside the average",
          "One shock, many units", "When the policy answers the problem",
          "What one series can support",
          "Asking the agent, and where agents go wrong", "Checklist"],
         "california_prop99, simulated",
         ["sp.its", "sp.regress", "sp.unitroot", "sp.granger_causality"],
         "itsa, newey, dfuller",
         "the bookshelf of Appendix H; chapters 22, 23 and 25"),
     ]),
]

APPENDICES = [
    ("translation-table", "Stata, R and StatsPAI Translation Table",
     ["How to read the table", "Experiments and power",
      "Regression and inference", "Matching, weighting and doubly robust",
      "Instrumental variables and regression discontinuity",
      "Panel data, difference-in-differences and synthetic control",
      "G-methods and survival", "Post-estimation and tables",
      "R equivalents", "MCP tool names"],
     "none", ["sp.function_schema"], "all commands used in the book",
     "docs/guides/migration-*.md"),
    ("datasets", "Datasets Used in This Book",
     ["Bundled datasets", "Fetched datasets", "Simulated data",
      "Which datasets come with an experimental benchmark"],
     "all", ["sp.datasets.list_datasets"], "use, webuse",
     "src/statspai/datasets"),
    ("templates", "Prompt, Brief and Project Instruction Templates",
     ["CLAUDE.md for an empirical project", "AGENTS.md for Codex",
      "A target trial protocol", "A research brief", "A design card",
      "A review prompt"],
     "none", ["sp.causal_question"], "none", "Paper-WorkFlow, AER-Skills"),
    ("mcp-reference", "StatsPAI MCP Tool Reference",
     ["Data tools", "Estimator tools", "Diagnostic and audit tools",
      "Sensitivity tools", "Citation tools"],
     "none", ["sp.all_schemas"], "none", "docs/dev/modules/agent_mcp.md"),
    # Written by tools/glossary.py from tools/glossary.tsv.
    ("glossary", "Glossary", ["Terms in English and Chinese, from A to W"],
     "none", [], "none", "tools/glossary.tsv"),
    ("course-plans", "Course Plans",
     ["Who the course is for", "How a week works", "Fifteen weeks", "Ten weeks",
      "Changes for other courses", "Grading when every student has an agent",
      "The project", "Before the first class", "A course description to copy"],
     "none", [], "none", "the chapters and their exercises"),
    ("nobel-studies", "The Laureates' Studies in This Book",
     ["The prizes", "Experiments",
      "Natural experiments and other observational studies",
      "Methods and arguments", "What came after", "Working with their data"],
     "none", [], "none", "the chapters that discuss the studies"),
    # Written by tools/bookshelf.py from tools/bookshelf.tsv.
    ("bookshelf", "A Hundred Books, and What to Take from Each",
     ["How the list was made", "The shelf, by subject"],
     "none", [], "none", "tools/bookshelf.tsv"),
]

GENERATED = "<!-- generated by tools/outline.py -->"


def stub(n_label: str, stem: str, title: str, sections, data, funcs, stata,
         source) -> str:
    secs = "\n".join(f"## {s}\n" for s in sections)
    funcs_md = ", ".join(f"`{f}`" for f in funcs)
    return f"""---
stub: true
---

# {title} {{#sec-{stem}}}

::: {{.callout-note appearance="simple"}}
## Planned for this {n_label}

- **Data:** {data}
- **Functions:** {funcs_md}
- **Stata counterpart:** {stata}
- **Starting material:** {source}
:::

{secs}"""


# Chinese translations, listed in the book under the zh/index.qmd part. They are
# unnumbered, so the English chapter numbers do not change. Add a page here when
# it is translated.
ZH_PAGES = ["part-start.qmd", "01-causal-questions.qmd", "02-setup.qmd",
            "03-first-analysis.qmd", "part-experiments.qmd", "04-potential-outcomes.qmd",
            "05-randomized-experiments.qmd", "06-regression-in-experiments.qmd",
            "07-cluster-block-power.qmd", "08-broken-experiments.qmd",
            "09-online-experiments.qmd", "part-bridge.qmd", "10-target-trial.qmd",
            "11-causal-graphs.qmd", "12-bias.qmd", "13-experimental-benchmark.qmd",
            "part-unconfounded.qmd", "14-outcome-regression.qmd", "15-propensity-score.qmd",
            "16-doubly-robust.qmd", "17-double-ml.qmd", "18-heterogeneous-effects.qmd",
            "19-sensitivity.qmd", "part-natural.qmd", "20-instrumental-variables.qmd",
            "21-regression-discontinuity.qmd", "22-panel-data.qmd",
            "23-difference-in-differences.qmd", "24-staggered-did.qmd",
            "25-synthetic-control.qmd", "part-time.qmd", "26-g-methods.qmd",
            "27-survival.qmd", "28-mediation.qmd", "part-beyond.qmd", "29-transport.qmd",
            "30-off-policy.qmd", "part-paper.qmd", "31-forking-paths.qmd",
            "32-tables-replication.qmd", "33-directing-agents.qmd",
            "34-crews-evaluation.qmd", "35-machine-made-data.qmd", "part-scales.qmd", "36-outcome-scale.qmd",
            "37-time-comparison.qmd", "A-translation-table.qmd", "B-datasets.qmd",
            "C-templates.qmd", "D-mcp-reference.qmd", "E-glossary.qmd",
            "F-course-plans.qmd", "G-nobel-studies.qmd", "H-bookshelf.qmd", "corrections.qmd", "credits.qmd"]


def main() -> None:
    chap_dir = ROOT / "chapters"
    chap_dir.mkdir(exist_ok=True)
    yml_lines = ["  chapters:", "    - index.qmd", "    - part: zh/index.qmd",
                 "      chapters:"] + [f"        - zh/{name}" for name in ZH_PAGES]
    outline = ["# Outline", "",
               "Generated by `tools/outline.py`. Edit the outline there.", ""]
    n = 0
    kept = set()

    def generated(path: Path) -> bool:
        """True for a file this script wrote and nobody has filled in."""
        text = path.read_text(encoding="utf-8")
        return ("stub: true" in text or GENERATED in text
                or (path.name.startswith("part-") and len(text.splitlines()) <= 1))

    def write(path: Path, text: str) -> None:
        kept.add(path.name)
        if path.exists() and not generated(path):
            return
        path.write_text(text, encoding="utf-8")

    for p_i, (ptitle, pstem, pdesc, chapters) in enumerate(PARTS, 1):
        ppath = chap_dir / f"{pstem}.qmd"
        write(ppath, f"# {ptitle} {{.unnumbered}}\n\n{GENERATED}\n\n{pdesc}\n")
        yml_lines += [f"    - part: chapters/{pstem}.qmd", "      chapters:"]
        outline += [f"## Part {p_i}. {ptitle}", "", pdesc, ""]
        for stem, title, sections, data, funcs, stata, source in chapters:
            n += 1
            path = chap_dir / f"{n:02d}-{stem}.qmd"
            write(path, stub("chapter", stem, title, sections, data, funcs,
                             stata, source))
            yml_lines.append(f"        - chapters/{path.name}")
            outline.append(f"{n}. **{title}**. " + "; ".join(sections) + ".")
        outline.append("")

    # Every work cited in the book; each chapter also lists its own at its end.
    yml_lines.append("    - references.qmd")
    yml_lines.append("    - corrections.qmd")
    yml_lines.append("    - credits.qmd")
    yml_lines.append("  appendices:")
    outline += ["## Appendices", ""]
    for a_i, (stem, title, sections, data, funcs, stata, source) in enumerate(
            APPENDICES):
        path = chap_dir / f"{chr(65 + a_i)}-{stem}.qmd"
        write(path, stub("appendix", stem, title, sections, data, funcs, stata,
                         source))
        yml_lines.append(f"    - chapters/{path.name}")
        outline.append(f"{chr(65 + a_i)}. **{title}**. " + "; ".join(sections) + ".")

    # Drop stubs the outline no longer names. A file with real text is kept
    # and reported, so that renumbering never deletes writing.
    for path in sorted(chap_dir.glob("*.qmd")):
        if path.name in kept:
            continue
        if generated(path):
            path.unlink()
        else:
            print(f"not in the outline, kept because it has text: {path.name}")

    quarto = ROOT / "_quarto.yml"
    text = quarto.read_text(encoding="utf-8")
    block = "\n".join(yml_lines)
    text = re.sub(r"(?ms)^  chapters:.*?(?=^\S|\Z)", block + "\n\n", text)
    quarto.write_text(text, encoding="utf-8")
    (ROOT / "OUTLINE.md").write_text("\n".join(outline) + "\n", encoding="utf-8")
    print(f"{n} chapters, {len(APPENDICES)} appendices")


if __name__ == "__main__":
    main()
