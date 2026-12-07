"""Energy data agent: answers plain-English questions by writing and running SQL.

Usage, from the project root:
    python src/agent.py "How has Texas gas production changed since 2022?"
    python src/agent.py                      # interactive: type questions, blank line to quit
    python src/agent.py --no-schema-tool "..."   # error-recovery demo (see README)

The model gets two tools:
    get_schema  - describes the tables, columns and a few sample rows
    run_query   - runs one read-only SELECT and returns the rows (or the error)

Error handling (design choice A): if a query fails, the SQLite error text goes
back to the model so it can fix the query and try again, up to MAX_TOOL_CALLS
tool calls per question. If it hits the cap, the agent stops and says so.
"""
import os
import sqlite3
import sys
from pathlib import Path

import anthropic

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "data" / "energy.db"

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-5-5")
MAX_TOOL_CALLS = 8      # schema look-ups + queries, per question
MAX_ROWS = 100          # longer results are cut off, with a note to the model
MAX_TOKENS = 2048       # per model response

# Dollars per million tokens (input, output), from Anthropic's pricing page.
# Used only to print an estimated cost per question.
PRICES = {
    "claude-sonnet-5-5": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
    "claude-opus-5-5": (4.00, 20.00),
}

SYSTEM_PROMPT = """You are an energy data analyst. You answer questions about US natural gas \
by writing SQLite queries against a small database, running them, and explaining the result.

How to work:
- Start by calling get_schema unless you already know the tables from this conversation.
- Use run_query for every number you report. Never state a figure you did not get from a query.
- Prefer one query that aggregates in SQL over pulling many raw rows.
- If a query fails, read the error message, fix the query and try again.
- If you cannot answer from this data, say so plainly instead of guessing.

About the data:
- production: monthly totals by state, in MMcf (million cubic feet). gross_withdrawals_mmcf is \
gas taken out of the ground; marketed_production_mmcf is what is left to sell after gas that is \
reinjected, vented, flared or removed. For some states (such as PA and WV) EIA reports the two as equal.
- prices: monthly average Henry Hub spot price in dollars per MMBtu. It is one national price, not by state.
- states: a lookup table with each state's name, region and main basin.
- period is text in 'YYYY-MM-01' form. Compare with half-open ranges, for example \
period >= '2022-01-01' AND period < '2023-01-01'. strftime('%Y', period) gives the year as text.
- The latest year in each table may be incomplete, and production ends earlier than prices. \
Check how many months a year has before comparing years, and say so when a year is partial.
- February has fewer days, so month-to-month changes are distorted; prefer year-over-year comparisons.

How to answer:
- Lead with the direct answer, including the key numbers and their units.
- Then explain briefly what the numbers show. If you add context that is not in the data \
(for example, why production changed), label it as context, not as a finding.
- Units: report volumes in MMcf, as the data stores them. Don't convert to Bcf, Tcf or daily rates \
unless the question asks. If it does, do the conversion in SQL, never in your head: 1 Bcf = 1,000 MMcf, \
1 Tcf = 1,000,000 MMcf, and a daily rate is the total divided by the number of days in the period.
- Before you answer, check every sentence against your query results. Don't describe a table in a way \
its rows don't show.
- Finish with the SQL you used for the final answer, copied exactly from a query you ran, in a ```sql block."""

SCHEMA_TOOL = {
    "name": "get_schema",
    "description": (
        "Describe the database: every table's CREATE statement, its row count, "
        "and three sample rows. Call this before writing your first query."
    ),
    "input_schema": {"type": "object", "properties": {}, "required": []},
}

QUERY_TOOL = {
    "name": "run_query",
    "description": (
        "Run one read-only SQLite query (SELECT or WITH ... SELECT) and return the rows. "
        f"Results longer than {MAX_ROWS} rows are cut off, so aggregate in SQL where you can. "
        "If the query fails, the SQLite error message is returned so you can fix it."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {"type": "string", "description": "A single SQLite SELECT statement."}
        },
        "required": ["sql"],
    },
}


# ---------------------------------------------------------------- tools

def connect_read_only():
    """Open the database in read-only mode: SQLite itself refuses any write."""
    return sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True)


def get_schema():
    conn = connect_read_only()
    parts = []
    tables = conn.execute(
        "SELECT name, sql FROM sqlite_master WHERE type = 'table' ORDER BY name"
    ).fetchall()
    for name, create_sql in tables:
        (count,) = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()
        cursor = conn.execute(f"SELECT * FROM {name} LIMIT 3")
        sample = format_rows([c[0] for c in cursor.description], cursor.fetchall())
        parts.append(f"{create_sql};\n-- {count} rows. Sample:\n{sample}")
    conn.close()
    return "\n\n".join(parts)


def check_read_only(sql):
    """Second safety layer: allow a single SELECT or WITH statement only."""
    statement = sql.strip().rstrip(";").strip()
    first_word = statement.split(None, 1)[0].upper() if statement else ""
    if first_word not in ("SELECT", "WITH"):
        raise ValueError("Only SELECT (or WITH ... SELECT) queries are allowed.")
    if ";" in statement:
        raise ValueError("Send one statement at a time (no semicolons inside the query).")
    return statement


def run_query(sql):
    statement = check_read_only(sql)
    conn = connect_read_only()
    try:
        cursor = conn.execute(statement)
        columns = [c[0] for c in cursor.description]
        rows = cursor.fetchmany(MAX_ROWS + 1)
    finally:
        conn.close()
    note = ""
    if len(rows) > MAX_ROWS:
        rows = rows[:MAX_ROWS]
        note = f"\n(Result cut off at {MAX_ROWS} rows. Aggregate or filter to see everything.)"
    return f"{len(rows)} row(s)\n{format_rows(columns, rows)}{note}"


def format_rows(columns, rows):
    """Plain-text table: a header line, then one line per row, columns separated by ' | '."""
    lines = [" | ".join(columns)]
    lines += [" | ".join("NULL" if v is None else str(v) for v in row) for row in rows]
    return "\n".join(lines)


def call_tool(name, tool_input):
    """Run a tool. Returns (text, is_error); errors become text for the model to read."""
    try:
        if name == "get_schema":
            return get_schema(), False
        if name == "run_query":
            return run_query(tool_input.get("sql", "")), False
        return f"Unknown tool: {name}", True
    except Exception as exc:                      # sqlite3 errors and our own checks
        return f"{type(exc).__name__}: {exc}", True


# ---------------------------------------------------------------- agent loop

def ask(question, use_schema_tool=True, verbose=True, client=None):
    """Answer one question. Returns a dict the evaluation script can score on Day 6."""
    client = client or anthropic.Anthropic()
    tools = [SCHEMA_TOOL, QUERY_TOOL] if use_schema_tool else [QUERY_TOOL]
    system = SYSTEM_PROMPT
    if not use_schema_tool:
        system = system.replace(
            "- Start by calling get_schema unless you already know the tables from this conversation.\n",
            "- There is no schema tool. Write your first query from your best guess of the column names.\n",
        )

    messages = [{"role": "user", "content": question}]
    result = {"question": question, "queries": [], "tool_calls": 0, "errors": 0,
              "input_tokens": 0, "output_tokens": 0, "answer": "", "stopped": False}

    while True:
        response = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=system,
            tools=tools, messages=messages,
        )
        result["input_tokens"] += response.usage.input_tokens
        result["output_tokens"] += response.usage.output_tokens
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            result["answer"] = "\n".join(b.text for b in response.content if b.type == "text")
            break

        # The model wants more tools but has used its allowance. Give it one chance to
        # answer from the results it already has; if it still asks for tools, stop.
        if result["tool_calls"] >= MAX_TOOL_CALLS:
            if result["stopped"]:
                result["answer"] = (f"Stopped: reached the limit of {MAX_TOOL_CALLS} tool calls "
                                    "without a final answer.")
                break
            result["stopped"] = True
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": b.id, "is_error": True,
                 "content": "Not run: tool call limit reached. Answer now using only the results "
                            "you already have, and say if anything is missing."}
                for b in response.content if b.type == "tool_use"]})
            continue

        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue
            result["tool_calls"] += 1
            if result["tool_calls"] > MAX_TOOL_CALLS:
                text, is_error = "Not run: tool call limit reached. Answer with what you have.", True
            else:
                text, is_error = call_tool(block.name, block.input)
                if block.name == "run_query":
                    result["queries"].append({"sql": block.input.get("sql", ""), "error": is_error})
                if is_error:
                    result["errors"] += 1
                if verbose:
                    show_tool_call(block, text, is_error)
            tool_results.append({"type": "tool_result", "tool_use_id": block.id,
                                 "content": text, "is_error": is_error})
        messages.append({"role": "user", "content": tool_results})

    result["cost_usd"] = estimate_cost(result)
    return result


def show_tool_call(block, text, is_error):
    label = "ERROR" if is_error else "ok"
    if block.name == "get_schema":
        print(f"  [get_schema] {label}")
    else:
        sql = " ".join(block.input.get("sql", "").split())
        print(f"  [run_query] {label}: {sql[:110]}{'...' if len(sql) > 110 else ''}")
        if is_error:
            print(f"      -> {text}")


def estimate_cost(result):
    price_in, price_out = PRICES.get(MODEL, (0.0, 0.0))
    return (result["input_tokens"] * price_in + result["output_tokens"] * price_out) / 1_000_000


# ---------------------------------------------------------------- command line

def load_env():
    """Read KEY=value lines from .env into the environment (no extra package needed)."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def print_result(result):
    print()
    print(result["answer"])
    print(f"\n[{result['tool_calls']} tool call(s), {result['errors']} error(s), "
          f"{result['input_tokens']:,} in / {result['output_tokens']:,} out tokens, "
          f"about ${result['cost_usd']:.3f} with {MODEL}]")


def main():
    load_env()
    args = sys.argv[1:]
    use_schema_tool = "--no-schema-tool" not in args
    args = [a for a in args if a != "--no-schema-tool"]
    client = anthropic.Anthropic()

    if args:
        print_result(ask(" ".join(args), use_schema_tool, client=client))
        return
    print("Ask a question about the gas data (blank line to quit).")
    while True:
        question = input("\n> ").strip()
        if not question:
            break
        print_result(ask(question, use_schema_tool, client=client))


if __name__ == "__main__":
    main()