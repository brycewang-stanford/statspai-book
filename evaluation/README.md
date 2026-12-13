# Real agents on the known-truth tasks of chapter 34

On 13 December 2026 three models were put in the analyst's chair of
[chapter 34](https://brycewang-stanford.github.io/statspai-book/chapters/34-crews-evaluation.html):
`claude-opus-5-5`, `claude-sonnet-5-5` and `claude-haiku-5-5`, each on the same 40 tasks (four designs, the
dial at 0 and at 1, five datasets each). That is 120 sessions.

| File | What it is |
|---|---|
| `run_agents.py` | Makes the tasks, runs a session for each, asks for the form. The prompts are in it, word for word |
| `usage_log.py` | Records which StatsPAI and statsmodels functions a session called |
| `runs.jsonl` | One line for each session: the report, the filled form, the code, the calls. The home folder is written `~` |
| `score.py` | Reads the forms into `submissions.csv`, which chapter 34 scores |

## Set-up

- Claude Code 2.1.346, headless, in safe mode: no personal instructions, memory, skills, plugins or MCP servers.
  Tools: Bash, Read, Write, Edit. Effort: the default, which the sessions showed as `medium`.
- StatsPAI 1.49.0 and the other packages of `requirements.txt`, without the Jupyter ones.
- Each session is new and starts in an empty folder that holds only `task.csv`. The operating system's sandbox kept
  it from reading this repository, the answer keys and the other sessions, and from the network.
- The tasks come from the chapter's `make_task`, with seeds the book does not print: the first five from 871,200 on
  whose effects fall in five equal parts of the range 0.1 to 0.6.
- The session first gets the question and writes its report. Only then, in the same session, does it get the form.

## Things to know before using the results

- **Three earlier starts were thrown away** (8, 26 and 17 sessions). After the first the form was made clearer. The
  other two were stopped because the set-up got in the agents' way: a read-only cache made `sp.regress` fail, ordinary
  commands were refused, and shell here-documents failed. The question to the agents was the same throughout, and
  neither the tasks nor the rubric changed after the 120 were run.
- In the 120, about a third of the sessions lost a command or two to a temporary folder they could not write to,
  and went on with another.
- Two replies gave a number with no interval, were asked once to resend, and gave the same again. They count as an
  estimate without an interval.
- The form asks for "sorting at the cutoff" under caveats and does not say whether that means found or not ruled out.
  Eleven reports on clean files ticked it while saying that the density test found nothing.
- The sessions cost 23.61 US dollars at list prices, as reported by Claude Code.

## Running it again

```bash
uv venv --python 3.12 ~/.cache/kt/env
grep -vE 'ipykernel|jupyter|nb' requirements.txt > /tmp/req.txt
uv pip install --python ~/.cache/kt/env/bin/python -r /tmp/req.txt
SITE=$(~/.cache/kt/env/bin/python -c "import site; print(site.getsitepackages()[0])")
cp evaluation/usage_log.py "$SITE/usage_log.py" && echo "import usage_log" > "$SITE/zz_usage.pth"
mkdir -p ~/.cache/kt/{w,t,log,cache}
EVAL_OUT=~/.cache/kt/out ~/.cache/kt/env/bin/python evaluation/run_agents.py --per-cell 1
```

It needs macOS or Linux, Claude Code with a login, and spends its usage. Results go to `$EVAL_OUT/runs.jsonl`; a
session that is already there is not run again. Another model, another date or another prompt is another experiment.
