import argparse
import json
import time
from pathlib import Path

import duckdb
import pandas as pd

DATE_FORMATS = [
    "%d-%m-%Y %H:%M",
    "%d/%m/%y %I:%M %p",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
]

REASON_CODES = {
    "CREATED_MISSING": "CREATED is empty.",
    "CREATED_INVALID": "CREATED has an unsupported date format.",
    "CLOSED_INVALID": "CLOSED has an unsupported date format.",
    "CLOSED_BEFORE_CREATED": "CLOSED is earlier than CREATED.",
    "TEST_ROW": "ISSUE is TEST.",
    "STRUCTURE_INVALID": "The file does not contain all required columns.",
}

REQUIRED_COLUMNS = {
    "TICKET_ID", "CREATED", "CLOSED", "ISSUE", "AREA",
    "STATE", "VIA", "CUST_NAME", "PHONE", "CUST_ID", "PLAN",
}

PII_COLUMNS = {"CUST_NAME", "PHONE"}


def parse_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return None

    for fmt in DATE_FORMATS:
        try:
            return pd.to_datetime(str(value).strip(), format=fmt)
        except (ValueError, TypeError):
            continue

    return None


def validate(row):
    created_text = row.get("CREATED", "")
    closed_text = row.get("CLOSED", "")

    created = parse_date(created_text)
    closed_present = str(closed_text).strip() != ""
    closed = parse_date(closed_text) if closed_present else None

    if str(created_text).strip() == "":
        code = "CREATED_MISSING"
    elif created is None:
        code = "CREATED_INVALID"
    elif closed_present and closed is None:
        code = "CLOSED_INVALID"
    elif closed is not None and closed < created:
        code = "CLOSED_BEFORE_CREATED"
    elif str(row.get("ISSUE", "")).strip().upper() == "TEST":
        code = "TEST_ROW"
    else:
        return None, None, created, closed

    return code, REASON_CODES[code], created, closed


def safe_row_json(row):
    safe_row = {
        key: (None if str(value).strip() == "" else str(value))
        for key, value in row.items()
        if key not in PII_COLUMNS
    }
    return json.dumps(safe_row, ensure_ascii=False)


def create_tables(con):
    con.execute("""
        CREATE TABLE IF NOT EXISTS loaded_tickets (
            source_file VARCHAR,
            source_row_number BIGINT,
            ticket_id VARCHAR,
            created TIMESTAMP,
            closed TIMESTAMP,
            issue VARCHAR,
            area VARCHAR,
            state VARCHAR,
            via VARCHAR,
            cust_id VARCHAR,
            plan VARCHAR
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS rejects (
            source_file VARCHAR NOT NULL,
            source_row_number BIGINT NOT NULL,
            ticket_id VARCHAR,
            reason_code VARCHAR NOT NULL,
            reason_detail VARCHAR NOT NULL,
            raw_row_json VARCHAR NOT NULL
        )
    """)

    con.execute("""
        CREATE TABLE IF NOT EXISTS run_log (
            source_file VARCHAR,
            rows_read BIGINT,
            rows_loaded BIGINT,
            rows_rejected BIGINT,
            elapsed_seconds DOUBLE,
            run_timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)


def process_file(con, path):
    start_time = time.perf_counter()

    print(f"\nProcessing: {path.name}")

    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    rows_read = len(df)

    missing_columns = REQUIRED_COLUMNS - set(df.columns)

    loaded_rows = []
    rejected_rows = []

    for row_number, (_, row) in enumerate(df.iterrows(), start=2):
        row_dict = row.to_dict()

        if missing_columns:
            code = "STRUCTURE_INVALID"
            detail = (
                "Missing required columns: "
                + ", ".join(sorted(missing_columns))
            )
            created = None
            closed = None
        else:
            code, detail, created, closed = validate(row)

        if code:
            rejected_rows.append((
                path.name,
                row_number,
                row_dict.get("TICKET_ID"),
                code,
                detail,
                safe_row_json(row_dict),
            ))
        else:
            loaded_rows.append((
                path.name,
                row_number,
                row_dict.get("TICKET_ID"),
                created,
                closed,
                row_dict.get("ISSUE"),
                row_dict.get("AREA"),
                row_dict.get("STATE"),
                row_dict.get("VIA"),
                row_dict.get("CUST_ID"),
                row_dict.get("PLAN"),
            ))

    rows_loaded = len(loaded_rows)
    rows_rejected = len(rejected_rows)

    if rows_read != rows_loaded + rows_rejected:
        raise RuntimeError(f"Row reconciliation failed for {path.name}")

    elapsed = time.perf_counter() - start_time

    # Replace only this source file's previous results.
    # Other monthly files remain untouched.
    con.execute("BEGIN TRANSACTION")

    try:
        con.execute(
            "DELETE FROM loaded_tickets WHERE source_file = ?",
            [path.name],
        )
        con.execute(
            "DELETE FROM rejects WHERE source_file = ?",
            [path.name],
        )

        if loaded_rows:
            con.executemany(
                "INSERT INTO loaded_tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                loaded_rows,
            )

        if rejected_rows:
            con.executemany(
                "INSERT INTO rejects VALUES (?, ?, ?, ?, ?, ?)",
                rejected_rows,
            )

        con.execute(
            """
            INSERT INTO run_log
            (source_file, rows_read, rows_loaded, rows_rejected,
             elapsed_seconds)
            VALUES (?, ?, ?, ?, ?)
            """,
            [path.name, rows_read, rows_loaded, rows_rejected, elapsed],
        )

        con.execute("COMMIT")

    except Exception:
        con.execute("ROLLBACK")
        raise

    print(f"Rows read:     {rows_read}")
    print(f"Rows loaded:   {rows_loaded}")
    print(f"Rows rejected: {rows_rejected}")
    print(f"Time taken:    {elapsed:.2f} seconds")
    print("Reconciliation: PASSED")


def main():
    parser = argparse.ArgumentParser(
        description="Tarang Broadband monthly ticket validation pipeline"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="One monthly CSV file or a folder containing monthly CSV files",
    )
    parser.add_argument(
        "--db",
        default="tarang.duckdb",
        help="DuckDB database filename",
    )

    args = parser.parse_args()
    input_path = Path(args.input)

    if input_path.is_file():
        files = [input_path]
    elif input_path.is_dir():
        files = sorted(
            path for path in input_path.glob("TB_tickets_*.csv")
            if path.name != "TB_tickets_targets.csv"
        )
    else:
        raise SystemExit(f"Input path does not exist: {input_path}")

    if not files:
        raise SystemExit("No monthly ticket CSV files found.")

    con = duckdb.connect(args.db)

    try:
        create_tables(con)

        for path in files:
            process_file(con, path)

        print("\nRun log summary:")
        print(con.execute("""
            SELECT source_file, rows_read, rows_loaded,
                   rows_rejected, round(elapsed_seconds, 2) AS seconds
            FROM run_log
            ORDER BY run_timestamp
        """).df().to_string(index=False))

    finally:
        con.close()


if __name__ == "__main__":
    main()
