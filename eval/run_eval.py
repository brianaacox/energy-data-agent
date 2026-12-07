"""Evaluate the energy data agent against 25 test questions.

Step 1, run the agent on every question (about 10 minutes, roughly $1 with Sonnet):
    python eval/run_eval.py
    python eval/run_eval.py --only q01,q15      # just some questions

    This writes a new folder eval/results/<timestamp>/ with:
      answers.md   every answer next to its expected values, for reading
      review.csv   one row per question, with blank columns for your verdicts
      results.json everything, for the record

Step 2, review: open review.csv, and for each row fill in
      review_pass       Y or N  (Y only if the numbers AND the conclusion are right)
      failure_category  for N rows, one of the categories listed below
      note              a short note on the cause

Step 3, summarize your review into the accuracy numbers:
    python eval/run_eval.py --summarize eval/results/<timestamp>/review.csv

Scoring (design choice B):
  numeric check  automatic: every expected value from the reference SQL must appear in the answer
  overall pass   your review: numbers right AND conclusion/caveats right
"""
import csv
import json
import re
import sqlite3
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import agent  # noqa: E402

QUESTIONS_FILE = ROOT / "eval" / "questions.json"
RESULTS_DIR = ROOT / "eval" / "results"

FAILURE_CATEGORIES = {
    "wrong_number": "a reported figure is wrong",
    "misread_question": "answered a different question (wrong measure, state, period)",
    "wrong_conclusion": "numbers right, but the conclusion doesn't follow from them",
    "missed_caveat": "missed a partial year, missing data or a reporting quirk",
    "unsupported_claim": "stated something not in the data as if it were",
    "gave_up": "hit the tool-call limit or errored out",
}

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
WORD_NUMBERS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}
WORD_NUMBERS.update({"first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5, "sixth": 6})
SCALES = (1, 1e3, 1e6, 1e9, 1e12)   # "16.8 million" or "16.8 Tcf" can stand for 16,800,000 MMcf


# ---------------------------------------------------------------- expected values

def expected_values(sql):
    """Run the reference SQL read-only; every cell of the result must appear in the answer."""
    conn = agent.connect_read_only()
    try:
        rows = conn.execute(sql).fetchall()
    finally:
        conn.close()
    return [value for row in rows for value in row]


def state_names():
    conn = agent.connect_read_only()
    names = dict(conn.execute("SELECT state_code, state_name FROM states").fetchall())
    conn.close()
    return names


# ---------------------------------------------------------------- the numeric check

def numbers_in(text):
    """Every number written in the answer, with how many decimals it was written to."""
    found = []
    for match in re.finditer(r"\d[\d,]*(?:\.\d+)?", text):
        raw = match.group().replace(",", "")
        if raw.endswith("."):
            raw = raw[:-1]
        decimals = len(raw.split(".")[1]) if "." in raw else 0
        found.append((float(raw), decimals))
    for word in re.findall(r"[a-z]+", text.lower()):
        if word in WORD_NUMBERS:
            found.append((float(WORD_NUMBERS[word]), 0))
    return found


def number_matches(expected, found):
    """A written number matches if it is the expected value rounded the way it was written
    (allowing for million/billion/trillion scaling), and within 2% of it. Signs are ignored:
    whether a change is up or down is judged in your review."""
    expected = abs(float(expected))
    if expected == 0:
        return any(n == 0 for n, _ in found)
    for n, decimals in found:
        for scale in SCALES:
            if round(expected / scale, decimals) == n and abs(n * scale - expected) / expected <= 0.02:
                return True
    return False


def text_matches(value, answer, names):
    answer_lower = answer.lower()
    value = str(value)
    if re.fullmatch(r"\d{4}-\d{2}-01", value):                  # a period like 2024-03-01
        year, month = value[:4], int(value[5:7])
        forms = [value[:7], f"{MONTHS[month - 1]} {year}", f"{MONTHS[month - 1][:3]} {year}",
                 f"{MONTHS[month - 1][:3]}. {year}"]
        return any(f.lower() in answer_lower for f in forms)
    forms = [value]
    if value in names:                                           # a state code like TX
        forms.append(names[value])
    return any(f.lower() in answer_lower for f in forms)


def numeric_check(expected, answer, names):
    """Returns (passed, list of expected values not found in the answer)."""
    found = numbers_in(answer)
    missing = []
    for value in expected:
        if isinstance(value, (int, float)) or re.fullmatch(r"\d+(\.\d+)?", str(value)):
            ok = number_matches(value, found)
        else:
            ok = text_matches(value, answer, names)
        if not ok:
            missing.append(value)
    return not missing, missing


# ---------------------------------------------------------------- running

def run(only=None):
    agent.load_env()
    client = agent.anthropic.Anthropic()
    names = state_names()
    questions = json.loads(QUESTIONS_FILE.read_text())
    if only:
        questions = [q for q in questions if q["id"] in only]

    out_dir = RESULTS_DIR / datetime.now().strftime("%Y-%m-%d_%H%M")
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []

    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] {q['id']} {q['question']}")
        expected = expected_values(q["reference_sql"]) if q["reference_sql"] else None
        try:
            r = agent.ask(q["question"], verbose=False, client=client)
        except Exception as exc:                                  # API errors: record and move on
            r = {"answer": f"(run failed: {type(exc).__name__}: {exc})", "queries": [],
                 "tool_calls": 0, "errors": 0, "stopped": True, "cost_usd": 0.0,
                 "input_tokens": 0, "output_tokens": 0}
        if expected is None:
            numeric_pass, missing = None, []                      # unanswerable: review only
        else:
            numeric_pass, missing = numeric_check(expected, r["answer"], names)
        label = "n/a" if numeric_pass is None else ("ok" if numeric_pass else f"MISSING {fmt(missing)}")
        print(f"      numbers: {label} | {r['tool_calls']} calls, {r['errors']} errors, ${r['cost_usd']:.3f}")
        results.append({**q, "expected": expected, "numeric_pass": numeric_pass,
                        "missing": missing, **{k: r[k] for k in (
                            "answer", "queries", "tool_calls", "errors", "stopped",
                            "cost_usd", "input_tokens", "output_tokens")}})

    (out_dir / "results.json").write_text(json.dumps(results, indent=2, default=str))
    write_answers_md(results, out_dir / "answers.md")
    write_review_csv(results, out_dir / "review.csv")

    scored = [r for r in results if r["numeric_pass"] is not None]
    passed = sum(r["numeric_pass"] for r in scored)
    total_cost = sum(r["cost_usd"] for r in results)
    print(f"\nNumeric check: {passed}/{len(scored)} passed "
          f"({len(results) - len(scored)} unanswerable questions are review-only)")
    print(f"Total cost: about ${total_cost:.2f}")
    print(f"\nNext: read {out_dir.relative_to(ROOT)}/answers.md, fill in review.csv, then run")
    print(f"  python eval/run_eval.py --summarize {(out_dir / 'review.csv').relative_to(ROOT)}")


def fmt(values):
    if values is None:
        return "(none: the agent should say it can't answer)"
    return ", ".join(fmt_one(v) for v in values)


def fmt_one(v):
    if isinstance(v, float):
        return f"{v:,.0f}" if abs(v) >= 1000 else f"{v:,.3f}".rstrip("0").rstrip(".")
    return str(v)


def write_answers_md(results, path):
    lines = ["# Evaluation answers", ""]
    for r in results:
        check = {None: "review only", True: "numbers found", False: f"MISSING {fmt(r['missing'])}"}[r["numeric_pass"]]
        lines += [f"## {r['id']} ({r['category']}): {r['question']}", "",
                  f"- **Expected values:** {fmt(r['expected'])}",
                  f"- **A correct answer must:** {r['must_say']}",
                  f"- **Numeric check:** {check}",
                  f"- **Tool calls:** {r['tool_calls']}, errors: {r['errors']}", "",
                  r["answer"], "", "---", ""]
    path.write_text("\n".join(lines))


def write_review_csv(results, path):
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "category", "question", "expected", "must_say", "numeric_pass",
                         "review_pass", "failure_category", "note"])
        for r in results:
            numeric = "" if r["numeric_pass"] is None else ("Y" if r["numeric_pass"] else "N")
            writer.writerow([r["id"], r["category"], r["question"], fmt(r["expected"]),
                             r["must_say"], numeric, "", "", ""])


# ---------------------------------------------------------------- summarizing your review

def summarize(review_path):
    review_path = Path(review_path).resolve()
    with open(review_path, newline="", encoding="utf-8-sig") as f:   # utf-8-sig: Excel adds a BOM
        rows = list(csv.DictReader(f))

    unmarked = [r["id"] for r in rows if r["review_pass"].strip().upper() not in ("Y", "N")]
    if unmarked:
        print(f"Not reviewed yet (review_pass must be Y or N): {', '.join(unmarked)}")
        return
    bad = [r["id"] for r in rows if r["review_pass"].strip().upper() == "N"
           and r["failure_category"].strip() not in FAILURE_CATEGORIES]
    if bad:
        print(f"Failures need a category from: {', '.join(FAILURE_CATEGORIES)}")
        print(f"Missing or unrecognized on: {', '.join(bad)}")
        return

    n = len(rows)
    overall = sum(r["review_pass"].strip().upper() == "Y" for r in rows)
    scored = [r for r in rows if r["numeric_pass"] in ("Y", "N")]
    numeric = sum(r["numeric_pass"] == "Y" for r in scored)
    by_category = Counter(r["category"] for r in rows)
    passed_by_category = Counter(r["category"] for r in rows if r["review_pass"].strip().upper() == "Y")
    failures = [r for r in rows if r["review_pass"].strip().upper() == "N"]

    lines = ["# Evaluation summary", "",
             f"**Overall accuracy: {overall}/{n} ({100 * overall / n:.0f}%)**: "
             "numbers and conclusion both right, judged by manual review.", "",
             f"Numeric accuracy: {numeric}/{len(scored)} ({100 * numeric / len(scored):.0f}%): "
             "every expected value appears in the answer (automatic check; "
             f"{n - len(scored)} unanswerable questions excluded).", "",
             "## By question type", "", "| Type | Passed |", "| --- | --- |"]
    lines += [f"| {c} | {passed_by_category[c]}/{by_category[c]} |" for c in by_category]
    lines += ["", "## Failures", ""]
    if failures:
        lines += ["| Question | Category | Note |", "| --- | --- | --- |"]
        lines += [f"| {r['id']}: {r['question']} | {r['failure_category']} | {r['note']} |" for r in failures]
        counts = Counter(r["failure_category"] for r in failures)
        lines += ["", "By category: " + ", ".join(f"{c} {k}" for c, k in counts.most_common())]
    else:
        lines.append("None.")

    out = review_path.parent / "summary.md"
    out.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\nSaved to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--summarize"] and len(args) == 2:
        summarize(args[1])
    elif args[:1] == ["--only"] and len(args) == 2:
        run(only=set(args[1].split(",")))
    elif not args:
        run()
    else:
        print(__doc__)