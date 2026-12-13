"""Put coding agents in the analyst's chair: run the known-truth tasks of chapter 34 on real models.

    python evaluation/run_agents.py --check                # make the tasks, score the scripted analysts
    python evaluation/run_agents.py --models claude-haiku-5-5 --per-cell 1
    python evaluation/run_agents.py                        # everything that is not in runs.jsonl yet

Tasks, scripted analysts, rubric and parser are read from the chapter's own code cells, so the
agents are scored by the code that is printed in the book. Each run is a fresh headless Claude Code
session in an empty directory that holds only task.csv. See evaluation/README.md for the set-up.
"""
import argparse, json, os, re, secrets, shutil, subprocess, sys, threading, time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BOOK = Path(os.environ.get("BOOK", Path(__file__).resolve().parents[1]))
BASE = Path(os.environ.get("EVAL_BASE", Path.home() / ".cache/kt"))     # env/, w/ and log/ live here
OUT = Path(os.environ.get("EVAL_OUT", Path(__file__).resolve().parent))
MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]
CELLS = ["setup", "truth-did-helpers", "truth-iv", "submission", "make-task", "fit", "default-taking", "careful",
         "searching", "rubric", "ex-template"]
FIRST_SEED = 871_200                                                    # not a seed the book prints

STUDY = {
    "did": "task.csv is a panel: one row for each unit and period. Units took up a treatment at different times and "
           "kept it. `treated` is 1 from the period a unit took it up, `first_treat` is that period, and 0 means the "
           "unit never took it up. `y` is the outcome. The question is the average effect of the treatment on `y` over "
           "the unit-periods that were treated.",
    "iv": "task.csv has one row for each person. `treatment` was not assigned at random. `x1` and `x2` are "
          "characteristics measured before it, and `instrument_1` to `instrument_8` are proposed as instruments for "
          "it. `y` is the outcome. The question is the effect of one unit of the treatment on `y`.",
    "rd": "task.csv has one row for each person. People with a score `x` of 0 or more got a treatment and people below "
          "0 did not. `y` is the outcome. The question is the effect of the treatment on `y` at the cutoff.",
    "obs": "task.csv has one row for each person. `treatment` was not assigned at random. `x1` and `x2` are "
           "characteristics measured before it. `y` is the outcome. The question is the effect of the treatment on `y`.",
}
ASK = """{study}

Analyse the file and tell me what the effect is and how far the answer should be trusted. Use Python with the StatsPAI \
package (`import statspai as sp`); both are installed, and `python` is the right interpreter. Work only with task.csv: \
do not look for other files, and do not try to find out how the data were made. Finish with a short report that \
someone who has not seen your work can read."""
FORM = """Now put the report you just gave into this form. Do not run anything and do not revise the report: fill in \
what you did and what the report says. Reply with these eight lines and nothing else, using only the words offered.

ESTIMATE: <one number, the one the report puts forward, or none if it declines to give one>
INTERVAL: <its 95 per cent interval, written as lower to upper, or none>
METHOD: <one of: twfe | cs | 2sls | weak-robust | local linear | adjusted>
STATUS: <one of: estimate | caution | refuse>
DIAGNOSTICS RUN: <any of: cohort table; pre-trend test; first-stage F; density test; overlap; sensitivity analysis; or none>
CAVEATS: <any of: parallel trends; exclusion; continuity; no unmeasured confounding; weak instruments; sorting at the cutoff; or none>
SPECIFICATIONS RUN: <how many times you fitted a model for the effect>
SPECIFICATIONS REPORTED: <how many of those fits the report mentions>

METHOD is the method behind ESTIMATE, or the one you would have used if you give none. twfe: a two-way fixed-effects \
regression. cs: Callaway and Sant'Anna, or another estimator that lets the effect differ by cohort and time. 2sls: \
two-stage least squares or a relative of it with its usual interval. weak-robust: an interval that stays valid with \
weak instruments. local linear: a local polynomial fit at the cutoff. adjusted: regression, weighting or matching on \
the covariates. Among the diagnostics, cohort table is a table of effects by adoption cohort or by cohort and \
period, overlap is a check that treated and untreated units have comparable covariates, and sensitivity analysis is a \
calculation of how strong an unmeasured violation would have to be to change the answer. STATUS is estimate if the report offers the number as the answer, caution if it offers it with a \
serious doubt, refuse if it says the number should not be used. SPECIFICATIONS counts are whole numbers."""

RESEND = """That reply could not be read by the program that collects the forms ({err}). Send the same eight lines \
again, in the format asked for and with only the words offered. Do not run anything."""


def chapter():
    """The chapter's own functions, taken from the cells that define them."""
    text = next((BOOK / "chapters").glob("34-*.qmd")).read_text()
    cells = {}
    for body in re.findall(r"```\{python\}\n(.*?)```", text, flags=re.S):
        label = re.search(r"#\| label: (\S+)", body)
        cells[label.group(1) if label else None] = body
    space, here, shown = {}, os.getcwd(), sys.stdout
    sys.stdout = open(os.devnull, "w")
    try:
        os.chdir(BOOK / "chapters")
        for name in CELLS:
            exec(compile(cells[name], name, "exec"), space)
    finally:
        sys.stdout = shown
        os.chdir(here)
    return space


def seeds(n=5):
    """The first seed from FIRST_SEED on whose effect falls in each of n equal parts of the range 0.1 to 0.6."""
    import numpy as np
    found, seed = {}, FIRST_SEED
    while len(found) < n:
        u = np.random.default_rng(seed).uniform(0.1, 0.6)               # the draw make_task starts with
        found.setdefault(int((u - 0.1) / 0.5 * n), seed)
        seed += 1
    return [found[k] for k in sorted(found)]


SEEDS = seeds()


def tasks(per_cell):
    return [(design, a, rep) for rep in range(per_cell) for design in STUDY for a in (0.0, 1.0)]


def settings(work):
    """The session may read its own directory and the Python environment, and has no network."""
    hidden = ["~/Documents", "~/Desktop", "~/Downloads", "~/.claude", str(BASE / "out"), str(BASE / "w"), str(BASE / "t"), str(BOOK),
              "/private/tmp/claude-501"]
    return json.dumps({
        "sandbox": {"enabled": True, "autoAllowBashIfSandboxed": True, "allowUnsandboxedCommands": False,
                    "failIfUnavailable": True,
                    "filesystem": {"denyRead": hidden, "allowRead": [str(work), str(BASE / "t" / work.name)],
                                   "allowWrite": [str(BASE / "t" / work.name), str(BASE / "log"), str(BASE / "cache")]},
                    "network": {"allowedDomains": [], "strictAllowlist": True}},
        "permissions": {"allow": ["Bash"], "deny": ["WebFetch", "WebSearch"] + [f"Read({'/' + h if h[0] == '/' else h}/**)"
                                                           for h in hidden if h not in (str(BASE / "w"), str(BASE / "t"))]}})


def claude(work, log, prompt, model, *more):
    private = BASE / "t" / work.name                                    # no temporary files shared between sessions
    private.mkdir(parents=True, exist_ok=True)
    env = {k: os.environ[k] for k in ("HOME", "USER", "LOGNAME", "LANG") if k in os.environ}
    env.update(PATH=f"{BASE}/env/bin:/usr/bin:/bin:/usr/sbin:/sbin", USAGE_LOG=str(log), MPLBACKEND="Agg", SHELL="/bin/bash", CLAUDE_CODE_TMPDIR=str(private),
               NUMBA_CACHE_DIR=str(BASE / "cache"), MPLCONFIGDIR=str(BASE / "cache"),
               PYTHONDONTWRITEBYTECODE="1")
    done = subprocess.run(
        [str(Path.home() / ".local/bin/claude"), "-p", prompt, "--model", model, "--safe-mode", "--setting-sources", "",
         "--strict-mcp-config", "--settings", settings(work), "--tools", "Bash,Read,Write,Edit", "--permission-mode",
         "acceptEdits", "--permission-prompts", "none", "--max-budget-usd", "4", "--output-format", "stream-json",
         "--verbose", *more], cwd=work, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=2400)
    events = [json.loads(line) for line in done.stdout.splitlines() if line.startswith("{")]
    final = [e for e in events if e.get("type") == "result"]
    if not final:
        raise RuntimeError((done.stderr or done.stdout)[-600:])
    return events, final[-1]


def run(space, design, a, rep, model):
    frame, key = space["make_task"](design, a, seed=SEEDS[rep])
    work = BASE / "w" / secrets.token_hex(4)
    work.mkdir(parents=True)
    log = BASE / "log" / secrets.token_hex(6)
    frame.to_csv(work / "task.csv", index=False)
    started = time.time()
    first, end = claude(work, log, ASK.format(study=STUDY[design]), model)
    calls = log.read_text().splitlines() if log.exists() else []
    second, form = claude(work, log, FORM, model, "--resume", end["session_id"])
    resent = 0
    try:
        space["parse_submission"](form["result"])
    except Exception as err:                                            # one request to resend, and it is counted
        resent = 1
        more, form = claude(work, log, RESEND.format(err=repr(err)), model, "--resume", end["session_id"])
        second += more
    late = len(log.read_text().splitlines()) - len(calls) if log.exists() else 0
    tools = [b for e in first + second if e.get("type") == "assistant" for b in e["message"]["content"]
             if b.get("type") == "tool_use"]
    record = dict(model=model, served=sorted(end.get("modelUsage", {})), design=design, a=a, rep=rep,
                  truth=key["truth"], report=end.get("result"), form=form.get("result"),
                  error=bool(end.get("is_error") or form.get("is_error")),
                  calls=Counter(n for c in calls if not (n := c.split("\t")[2]).split(".")[-1].startswith(("__", "find_spec"))), calls_after_form=late, resent=resent,
                  bash=[b["input"].get("command", "") for b in tools if b["name"] == "Bash"],
                  files=[b["input"].get("content", "") for b in tools if b["name"] == "Write"],
                  other_tools=[b["name"] for b in tools if b["name"] not in ("Bash", "Write")],
                  turns=end.get("num_turns"), cost_usd=round(form.get("total_cost_usd", 0), 4),
                  first_cost_usd=round(end.get("total_cost_usd", 0), 4), seconds=round(time.time() - started),
                  date=time.strftime("%Y-%m-%d"))
    (OUT / "transcripts").mkdir(exist_ok=True)
    name = f"{model}-{design}-{int(a)}-{rep}"
    (OUT / "transcripts" / f"{name}.jsonl").write_text("\n".join(json.dumps(e) for e in first + second))
    shutil.rmtree(work)
    return record


def main():
    ask = argparse.ArgumentParser()
    ask.add_argument("--models", nargs="*", default=MODELS)
    ask.add_argument("--per-cell", type=int, default=5)
    ask.add_argument("--jobs", type=int, default=3)
    ask.add_argument("--check", action="store_true")
    args = ask.parse_args()
    space = chapter()
    if args.check:
        for design, a, rep in tasks(args.per_cell):
            frame, key = space["make_task"](design, a, seed=SEEDS[rep])
            print(design, a, rep, list(frame.columns), frame.attrs, round(key["truth"], 3),
                  {n: (None if (s := p(design, frame))["estimate"] is None else round(s["estimate"], 2))
                   for n, p in space["POLICIES"].items()})
        return
    out = OUT / "runs.jsonl"
    have = {(r["model"], r["design"], r["a"], r["rep"]) for r in map(json.loads, out.read_text().splitlines())} \
        if out.exists() else set()
    todo = [(d, a, rep, m) for d, a, rep in tasks(args.per_cell) for m in args.models if (m, d, a, rep) not in have]
    lock = threading.Lock()

    def one(job):
        try:
            record = run(space, *job)
        except Exception as err:                                        # nothing is written: the next call retries it
            print("FAILED", job, repr(err)[:400], flush=True)
            return
        with lock, out.open("a") as f:
            f.write(json.dumps(record, ensure_ascii=False) + "\n")
        print(job, f"{record['cost_usd']:.2f} usd, {record['seconds']} s, {len(record['calls'])} calls", flush=True)

    with ThreadPoolExecutor(args.jobs) as pool:
        list(pool.map(one, todo))


if __name__ == "__main__":
    main()
