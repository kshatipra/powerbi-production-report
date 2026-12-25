import csv

import pytest

from build_model import HERE, build


@pytest.fixture(scope="module")
def db():
    return build()


def one(db, query):
    return db.execute(query).fetchone()[0]


def test_line_names_are_repaired(db):
    assert [row[0] for row in db.execute("SELECT line FROM dim_line")] == ["Line A", "Line B", "Line C"]


def test_each_batch_is_counted_once(db):
    assert one(db, "SELECT COUNT(*) - COUNT(DISTINCT batch_id) FROM fact_batches") == 0
    # Nothing got lost either: all raw batches are in the model or in the rejected table.
    assert (one(db, "SELECT COUNT(*) FROM fact_batches") + one(db, "SELECT COUNT(*) FROM rejected")
            == one(db, "SELECT COUNT(DISTINCT batch) FROM raw_batches"))


def test_impossible_batch_is_rejected(db):
    assert db.execute("SELECT batch FROM rejected").fetchall() == [("B99999",)]


def test_defects_add_up_to_the_failed_units(db):
    assert one(db, "SELECT SUM(units) FROM fact_defects") == one(db, "SELECT SUM(failed) FROM fact_batches")


@pytest.mark.parametrize("fact, column, dimension", [
    ("fact_batches", "date", "dim_date"),
    ("fact_batches", "line_id", "dim_line"),
    ("fact_batches", "product_id", "dim_product"),
    ("fact_defects", "date", "dim_date"),
    ("fact_defects", "line_id", "dim_line"),
    ("fact_defects", "product_id", "dim_product"),
    ("fact_defects", "defect_id", "dim_defect"),
])
def test_every_key_exists_exactly_once_in_its_dimension(db, fact, column, dimension):
    assert one(db, f"SELECT COUNT(*) - COUNT(DISTINCT {column}) FROM {dimension}") == 0
    assert one(db, f"SELECT COUNT(*) FROM {fact} WHERE {column} NOT IN (SELECT {column} FROM {dimension})") == 0


def test_calendar_has_no_gaps(db):
    assert db.execute("SELECT COUNT(*), MIN(date), MAX(date) FROM dim_date").fetchone() == (
        365, "2026-01-01", "2026-12-31")


def test_saved_files_are_up_to_date(db):
    with open(HERE / "expected_results.csv", newline="") as file:
        saved = [tuple(row) for row in csv.reader(file)][1:]
    fresh = db.execute((HERE / "expected.sql").read_text()).fetchall()
    assert saved == [tuple(str(value) for value in row) for row in fresh]
