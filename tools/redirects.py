"""Post-render hook: write redirect pages for URLs from the book's first outline.

The book was restructured in Dec 2026 ("The Agentic Research Desk" outline was
replaced by the randomized-experiment-as-benchmark outline). Old chapter URLs
were already public, so each one gets a small page that forwards to the
closest chapter in the new outline. Run by Quarto via `project: post-render`.
"""

import html
import os
from pathlib import Path

# old page (relative to the site root) -> new page
REDIRECTS = {
    "chapters/01-pi-and-agent.html": "chapters/01-causal-questions.html",
    "chapters/03-agent-tools.html": "chapters/02-setup.html",
    "chapters/04-first-session.html": "chapters/03-first-analysis.html",
    "chapters/05-research-brief.html": "chapters/33-directing-agents.html",
    "chapters/06-reading-agent.html": "chapters/33-directing-agents.html",
    "chapters/07-cross-check.html": "chapters/32-tables-replication.html",
    "chapters/08-forking-paths.html": "chapters/31-forking-paths.html",
    "chapters/09-regression-inference.html": "chapters/14-outcome-regression.html",
    "chapters/10-panel-data.html": "chapters/22-panel-data.html",
    "chapters/11-beyond-linear.html": "index.html",
    "chapters/12-potential-outcomes-rct.html": "chapters/04-potential-outcomes.html",
    "chapters/13-causal-graphs.html": "chapters/11-causal-graphs.html",
    "chapters/14-bad-controls.html": "chapters/12-bias.html",
    "chapters/15-matching-weighting.html": "chapters/15-propensity-score.html",
    "chapters/16-instrumental-variables.html": "chapters/20-instrumental-variables.html",
    "chapters/17-regression-discontinuity.html": "chapters/21-regression-discontinuity.html",
    "chapters/18-difference-in-differences.html": "chapters/23-difference-in-differences.html",
    "chapters/19-staggered-did.html": "chapters/24-staggered-did.html",
    "chapters/20-synthetic-control.html": "chapters/25-synthetic-control.html",
    "chapters/21-double-ml.html": "chapters/17-double-ml.html",
    "chapters/22-heterogeneous-effects.html": "chapters/18-heterogeneous-effects.html",
    "chapters/23-g-methods.html": "chapters/26-g-methods.html",
    "chapters/24-sensitivity.html": "chapters/19-sensitivity.html",
    "chapters/25-tables-replication.html": "chapters/32-tables-replication.html",
    "chapters/26-writing-with-skills.html": "chapters/34-crews-evaluation.html",
    "chapters/27-research-crews.html": "chapters/34-crews-evaluation.html",
    "chapters/28-evaluating-agents.html": "chapters/34-crews-evaluation.html",
    "chapters/part-desk.html": "chapters/part-start.html",
    "chapters/part-directing.html": "chapters/part-paper.html",
    "chapters/part-regression.html": "chapters/part-unconfounded.html",
    "chapters/part-designs.html": "chapters/part-natural.html",
    "chapters/part-ml.html": "chapters/part-unconfounded.html",
}

SITE_URL = "https://brycewang-stanford.github.io/statspai-book/"

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Moved: Causal Inference with AI Agents</title>
<link rel="canonical" href="{abs_url}">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={rel_url}">
<script>window.location.replace("{rel_url}" + window.location.hash);</script>
</head>
<body>
<p>This chapter moved when the book was reorganized.
<a href="{rel_url}">Continue to the new page</a>.</p>
</body>
</html>
"""


def main() -> None:
    out_dir = Path(os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "_book"))
    if not out_dir.is_absolute():
        out_dir = Path(__file__).resolve().parent.parent / out_dir
    for old, new in REDIRECTS.items():
        target = out_dir / old
        if target.exists() and "Moved:" not in target.read_text(errors="ignore")[:500]:
            continue  # a real page lives here again; never overwrite it
        if not (out_dir / new).exists():
            raise SystemExit(f"redirects.py: target {new} for {old} was not rendered")
        rel = os.path.relpath(out_dir / new, (out_dir / old).parent)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(TEMPLATE.format(
            rel_url=html.escape(rel), abs_url=html.escape(SITE_URL + new)))


if __name__ == "__main__":
    main()
