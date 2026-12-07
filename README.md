# Energy Data Agent

I built an agent that answers questions about US natural gas data in plain English. You ask something like "How has Texas gas production changed since prices spiked in 2022?" and it writes the SQL, runs it against a SQLite database of EIA data, fixes its own mistakes, and explains what it found.

On a 25-question test set I wrote and checked by hand, it got 80% right on the first version. All of the number errors had the same cause. After I fixed that, it got all 25 right (more on that below, including why the 100% needs an asterisk).

Demo: [watch the 90-second demo](https://youtu.be/VUtfVmW_2yA)

## Why I built this

I'm a math and statistics major applying for data and analytics roles, interested in energy and healthcare. I'm comfortable in Python and R, but SQL was my weak spot, so I wanted a project that would make me write a lot of it on real data. I was also just curious on how SQL works in real time. I was familiar with the terms like GROUPING and WHERE, but I never actually saw them in action before. I wrote and tested 10 analysis queries, from basic filters up to joins, window functions and CTEs, before building the agent on top. I also wanted to get familiar with the process of building an agentic system, from giving a model tools to testing whether it actually works, instead of just showing a nice demo. This matters to me because AI tools are becoming a big part of how data teams work.

## Example

```
$ python src/agent.py "In what year did Pennsylvania overtake Louisiana as the larger producer of marketed gas?"
  [get_schema] ok
  [run_query] ok: SELECT strftime('%Y',period) y, SUM(CASE WHEN state_code='PA' ...

Pennsylvania overtook Louisiana in 2013. That year Pennsylvania's marketed production was
3,259,043 MMcf, against 2,360,202 MMcf for Louisiana. ...
```

## How it works

The agent uses the Claude API (Claude Sonnet 5.5) and has two tools. `get_schema` shows it the tables, columns and a few sample rows. `run_query` runs a single read-only query and returns either the rows or the SQLite error. The model looks at the schema, writes a query, and if the query fails it gets the error message back and tries again, up to 8 tool calls per question. If it reaches that limit, it gets one last turn to answer from the results it already has, and says what's missing instead of guessing.

The system prompt passes along the things I learned about this data the hard way: units, how dates are stored, that the latest year is usually incomplete, that February makes month-to-month comparisons misleading, and that it shouldn't report any number it didn't get from a query.

The database is opened read-only, and the query tool only accepts `SELECT` statements, so the model can't change the data even if it tried.

## The data

Everything comes from the [EIA API](https://www.eia.gov/opendata/), monthly, from January 2010:

- `production`: gross withdrawals and marketed production (MMcf) for Texas, Pennsylvania, Louisiana, New Mexico, Oklahoma and West Virginia, one row per state per month (1,200 rows)
- `prices`: the Henry Hub natural gas spot price ($/MMBtu), one row per month (202 rows)
- `states`: a small lookup table I made by hand with each state's region and main basin

Production goes through August 2026 and prices through October 2026, because EIA's state data runs a couple of months behind. I checked the row counts, date ranges and several individual values against EIA's own published tables.

One thing I caught while loading: the raw production data had three records per state per month instead of two. EIA publishes one of the measures twice, as a monthly total and as a daily rate, so I filter on units to keep only the monthly totals.

## Running it

You'll need Python 3 and an Anthropic API key.

```bash
git clone https://github.com/brianaacox/energy-data-agent.git
cd energy-data-agent
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # add your API keys here

python src/load.py                # builds data/energy.db from the raw JSON in data/raw/
python src/agent.py "your question here"
```

The raw data is already in the repo, so you only need `python src/collect.py` (and an EIA key) if you want fresh data. Running `python src/agent.py` with no question starts an interactive session. Adding `--no-schema-tool` hides the schema from the model so you can watch it guess a column name, hit an error, and recover. A question costs about 2 to 5 cents with Sonnet.

## What's in the repo

```
src/collect.py        pulls the data from the EIA API
src/load.py           loads it into SQLite and prints a check report
src/agent.py          the agent
sql/queries/          the 10 analysis queries
sql/practice/         queries I rewrote from scratch for interview practice
eval/questions.json   the 25 test questions
eval/run_eval.py      runs the evaluation and summarizes my review
eval/results/         every answer and review from both evaluation runs
```

## Some decisions I made

For the production table I went with one row per state per month, with a separate column for each measure, instead of EIA's format of one row per measure. That matches how people actually ask questions about this data. It also means a query can't accidentally add the two measures together and double a total, which seemed like an easy mistake for an AI writing SQL.

For errors, I let the model see the error message and retry instead of stopping at the first failure. That's basically how I debugged my own queries all week, and it's what let the agent recover when it guessed a column name wrong. The 8-call limit is there so a confused model can't keep looping and spending API credits. I started at 5, but after the evaluation fix the agent checked its work more carefully, and a broad question used all 5 calls without answering. So I raised the limit and added a final turn where it answers from what it already has.

## How I tested it

I wrote 25 questions covering simple lookups, totals, joins, rankings and year-over-year changes, plus some trick questions (partial years, states where two measures are reported as equal) and two questions the data can't answer at all. Each question has a reference SQL query, and the evaluation script runs it to get the correct answer, so the answer key comes straight from data I'd already checked against EIA.

Scoring has two parts. The script automatically checks that the right numbers show up in each answer. Then I read every answer myself and only counted it as correct if the numbers and the conclusion were both right. I used a strict rule: any false statement fails the answer, even if it corrects itself later.

Reading the answers turned out to be the important part. In the first run the automatic check passed every question, but five answers had a wrong statement sitting next to the correct numbers. Checking that the right number is there doesn't tell you whether a wrong one is there too.

| Run | Accuracy (my review) | Automatic number check |
| --- | --- | --- |
| First version | 80% (20/25) | 23/23 |
| After the fix | 100% (25/25) | 23/23 |

(The two unanswerable questions don't have numbers to check, so the automatic check covers 23.)

The five failures in the first run:

| Question | What went wrong |
| --- | --- |
| Pennsylvania's 2025 total | Turned 7.68 million MMcf into "7.7 Bcf per day." It's actually about 21 Bcf per day. |
| Appalachian basin, 2025 | Said "11.3 Bcf per day." It's actually about 30.9. |
| Permian basin, 2025 | Said "16.8 Bcf" before correcting itself to Tcf |
| Top region, 2025 | Headline said "16.8 Bcf per day" before correcting itself |
| Lowest price since 2020 | Right answer, but described its own results table wrong |

Every number that came from SQL was correct. The mistakes all happened when the model converted units in its head afterward. So I added three rules to the system prompt: keep volumes in MMcf unless asked, do any conversion in SQL, and check every sentence against the query results. On the second run it got all 25.

The asterisk: I wrote that fix after reading these exact failures, so the second run is testing it on the questions it was designed around. The real test would be a new set of questions it hasn't seen.

All the answers and my review sheets are in [`eval/results/`](eval/results/).

## Limitations

- Basin totals are really state totals. Texas produces gas outside the Permian, and Ohio's share of the Appalachian basin isn't in the data. The agent mentions this when it comes up.
- EIA reports gross withdrawals and marketed production as equal for some states (Pennsylvania, West Virginia, Oklahoma), so comparing the two only means something for states like Texas.
- Monthly totals depend on how many days are in the month, so February always looks low. EIA's daily-rate series would fix that.
- There's no oil price data. Texas gas production probably follows oil drilling more than gas prices, but this project can't test that, and the agent says so when asked.
- 25 questions is a small test, and I ran each version once. The model's answers vary from run to run.
- I raised the tool-call limit from 5 to 8 after the evaluation, when a broad question ran out of calls. The reported scores were measured with the limit at 5. One basin question in the second run used all 5 after recovering from an error.

## What I'd do next

- Add an AI judge, a second model call that grades each answer's conclusion, checked against my own reviews, so the evaluation could scale past 25 questions
- Write a new set of test questions the fix was never tuned on
- Run each version several times to see how much the accuracy moves
- Add oil prices and rig counts to test the oil-drilling explanation, plus the daily-rate data and more states