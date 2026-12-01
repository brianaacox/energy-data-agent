"""Load the raw EIA JSON files into a SQLite database.

Run from the project root:  python src/load.py
Safe to re-run: it rebuilds the three tables from scratch each time.
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
DB_PATH = ROOT / "data" / "energy.db"

SCHEMA = """
DROP TABLE IF EXISTS production;
DROP TABLE IF EXISTS prices;
DROP TABLE IF EXISTS states;

CREATE TABLE states (
    state_code  TEXT PRIMARY KEY,      -- 'TX'
    state_name  TEXT NOT NULL,
    region      TEXT NOT NULL,
    main_basin  TEXT NOT NULL
);

CREATE TABLE production (
    state_code                TEXT NOT NULL REFERENCES states(state_code),
    period                    TEXT NOT NULL,   -- first of month, 'YYYY-MM-01'
    gross_withdrawals_mmcf    REAL,            -- million cubic feet; NULL if EIA has no value
    marketed_production_mmcf  REAL,
    PRIMARY KEY (state_code, period)
);

CREATE TABLE prices (
    period               TEXT PRIMARY KEY,     -- first of month, 'YYYY-MM-01'
    henry_hub_usd_mmbtu  REAL                  -- dollars per million Btu
);
"""

# Hand-built lookup table. Region and basin labels are your call: edit freely.
STATES = [
    ("TX", "Texas",         "Southwest",    "Permian"),
    ("NM", "New Mexico",    "Southwest",    "Permian"),
    ("LA", "Louisiana",     "Gulf Coast",   "Haynesville"),
    ("OK", "Oklahoma",      "Midcontinent", "Anadarko"),
    ("PA", "Pennsylvania",  "Appalachia",   "Appalachian (Marcellus)"),
    ("WV", "West Virginia", "Appalachia",   "Appalachian (Marcellus/Utica)"),
]

# EIA process code -> our column name
PROCESS_COLUMNS = {
    "FGW": "gross_withdrawals_mmcf",
    "VGM": "marketed_production_mmcf",
}


def read_records(path):
    """Return the list of data rows from a raw file, whatever wrapper it has.

    Handles a bare list of rows, a full API response ({"response": {"data": [...]}}),
    or a list of such pages.
    """
    def unwrap(obj):
        if isinstance(obj, dict):
            if "period" in obj:
                return [obj]
            for key in ("rows", "response", "data"):
                if key in obj:
                    return unwrap(obj[key])
            return []
        if isinstance(obj, list):
            rows = []
            for item in obj:
                rows.extend(unwrap(item))
            return rows
        return []

    with open(path) as f:
        return unwrap(json.load(f))


def to_date(period):
    """'2010-01' -> '2010-01-01' so SQLite date functions and sorting work."""
    return period if len(period) == 10 else f"{period}-01"


def to_number(value):
    """EIA sometimes sends numbers as strings, and missing values as null."""
    if value is None or value == "":
        return None
    return float(value)


def build_production_rows(records):
    """Pivot EIA's long format (one row per measure) into one row per state-month."""
    wide = {}
    skipped = 0
    for r in records:
        column = PROCESS_COLUMNS.get(r.get("process"))
        if column is None:
            skipped += 1
            continue
        if r.get("units") != "MMCF":
            skipped += 1
            continue
        state = r["duoarea"][1:]            # 'STX' -> 'TX'
        key = (state, to_date(r["period"]))
        wide.setdefault(key, {})[column] = to_number(r.get("value"))
    rows = [
        (state, period, m.get("gross_withdrawals_mmcf"), m.get("marketed_production_mmcf"))
        for (state, period), m in sorted(wide.items())
    ]
    return rows, skipped


def main():
    prod_records = read_records(RAW / "production.json")
    price_records = read_records(RAW / "prices.json")

    print("Units in raw files (should be MMCF and $/MMBTU):")
    print("  production:", sorted({str(r.get("units")) for r in prod_records}))
    print("  prices:    ", sorted({str(r.get("units")) for r in price_records}))

    prod_rows, skipped = build_production_rows(prod_records)
    price_rows = sorted(
        (to_date(r["period"]), to_number(r.get("value"))) for r in price_records
    )

    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.executemany("INSERT INTO states VALUES (?, ?, ?, ?)", STATES)
    conn.executemany("INSERT INTO production VALUES (?, ?, ?, ?)", prod_rows)
    conn.executemany("INSERT INTO prices VALUES (?, ?)", price_rows)
    conn.commit()

    print(f"\nLoaded into {DB_PATH.relative_to(ROOT)}")
    print(f"  raw production records: {len(prod_records)} (skipped {skipped} with other process codes)")
    for table in ("states", "production", "prices"):
        (n,) = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
        print(f"  {table:<11}{n:>6} rows")

    print("\nProduction by state:")
    print(f"  {'state':<6}{'months':>7}  {'first':<11}{'last':<11}{'null gross':>11}{'null marketed':>14}")
    query = """
        SELECT state_code, COUNT(*), MIN(period), MAX(period),
               SUM(gross_withdrawals_mmcf IS NULL),
               SUM(marketed_production_mmcf IS NULL)
        FROM production GROUP BY state_code ORDER BY state_code
    """
    for code, n, first, last, null_g, null_m in conn.execute(query):
        print(f"  {code:<6}{n:>7}  {first:<11}{last:<11}{null_g:>11}{null_m:>14}")

    n, first, last, nulls = conn.execute(
        "SELECT COUNT(*), MIN(period), MAX(period), SUM(henry_hub_usd_mmbtu IS NULL) FROM prices"
    ).fetchone()
    print(f"\nPrices: {n} months, {first} to {last}, {nulls} null")
    conn.close()


if __name__ == "__main__":
    main()