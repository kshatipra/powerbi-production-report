"""Loads raw/ into a database, runs clean.sql and writes the tables for Power BI to model/."""

import csv
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
TABLES = ["dim_date", "dim_line", "dim_product", "dim_defect", "fact_batches", "fact_defects", "rejected"]


def load_raw(connection: sqlite3.Connection, folder: Path) -> None:
    for path in sorted(folder.glob("*.csv")):
        with open(path, newline="", encoding="utf-8") as file:
            header, *rows = csv.reader(file)
        connection.execute(f"CREATE TABLE raw_{path.stem} ({', '.join(header)})")
        connection.executemany(
            f"INSERT INTO raw_{path.stem} VALUES ({', '.join('?' * len(header))})", rows)


def build(raw_folder: Path = HERE / "raw") -> sqlite3.Connection:
    connection = sqlite3.connect(":memory:")
    load_raw(connection, raw_folder)
    connection.executescript((HERE / "clean.sql").read_text(encoding="utf-8"))
    return connection


def save(cursor: sqlite3.Cursor, path: Path) -> int:
    rows = cursor.fetchall()
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow([column[0] for column in cursor.description])
        writer.writerows(rows)
    return len(rows)


def main() -> None:
    connection = build()
    (HERE / "model").mkdir(exist_ok=True)
    for table in TABLES:
        count = save(connection.execute(f"SELECT * FROM {table}"), HERE / "model" / f"{table}.csv")
        print(f"{table:13} {count:5} rows")
    expected = (HERE / "expected.sql").read_text(encoding="utf-8")
    save(connection.execute(expected), HERE / "expected_results.csv")


if __name__ == "__main__":
    main()
