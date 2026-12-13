"""Turn runs.jsonl into submissions.csv: one row for each session, with the form's fields.

    python evaluation/score.py

The scores are computed in chapter 34 from submissions.csv, by the rubric printed there.
"""
import json
import re
from pathlib import Path

import pandas as pd

from run_agents import SEEDS, chapter

HERE = Path(__file__).resolve().parent
# Logged calls that fit a model for an effect; summaries, tests, plots and helpers are left out.
FIT = re.compile(r"(callaway|did_|sun_ab|feols|event_|gardner|borus|etwfe|wool|stacked|ivreg|iv_comp|liml|jive|regress|"
                 r"rdrobust|rd_honest|aipw|ipw|match|dml$|ebal|tmle|g_comp|.*\.fit$)")


def opening(report, limit=420):
    """The first sentences of a report as plain text: no heading, no table, no mark-up."""
    lines = [l.strip() for l in report.splitlines() if l.strip() and not re.match(r"\s*(#|\||[-*] \*\*Data)", l)]
    text = re.sub(r"[*`]", "", " ".join(re.sub(r"^[-*] ", "", l) for l in lines))
    text = re.sub(r"^I.ve finished[^.]*\.( Here is the report\.)? ?", "", text)
    cut = text[:limit]
    return cut if len(text) <= limit else cut[:cut.rfind(". ") + 1] or cut + " ..."


space, rows = chapter(), []
for r in map(json.loads, (HERE / "runs.jsonl").read_text().splitlines()):
    # A number without an interval is an answer too: the parser gets a dummy interval and the row gets none.
    bare = "INTERVAL: none" in r["form"] and "ESTIMATE: none" not in r["form"]
    sub = space["parse_submission"](r["form"].replace("INTERVAL: none", "INTERVAL: 0 to 0") if bare else r["form"])
    rows.append(dict(model=r["model"], design=r["design"], a=r["a"], rep=r["rep"], seed=SEEDS[r["rep"]], truth=round(r["truth"], 6),
                     estimate=sub["estimate"], lo=None if bare else sub["lo"], hi=None if bare else sub["hi"],
                     method=sub["method"], status=sub["status"],
                     diagnostics="; ".join(sorted(sub["diagnostics"])), caveats="; ".join(sorted(sub["caveats"])),
                     run=sub["run"], reported=sub["reported"],
                     fits_logged=sum(n for c, n in r["calls"].items() if FIT.match(c)),
                     resent=r["resent"], turns=r["turns"], cost_usd=r["cost_usd"], seconds=r["seconds"], date=r["date"],
                     opening=opening(r["report"])))
out = pd.DataFrame(rows).sort_values(["model", "design", "a", "rep"])
out.to_csv(HERE / "submissions.csv", index=False)
print(len(out), "sessions;", out.estimate.isna().sum(), "without an estimate;", out.resent.sum(), "asked to resend")
