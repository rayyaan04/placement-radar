import sqlite3

import pytest

from placement_radar import db
from placement_radar.models import Posting


@pytest.fixture
def connection():
    # fresh empty database with the real schema for every test
    testConnection = db.connect(":memory:")
    db.create_tables(testConnection, db.SCHEMA_PATH)
    yield testConnection
    testConnection.close()


def make_posting(key, company="Monzo", title="SWE Intern", location="London"):
    return Posting(company=company, title=title, location=location, url="https://example.com", source="greenhouse", key=key)


def count_rows(connection, tableName):
    # how many rows a table has
    return connection.execute(f"SELECT COUNT(*) FROM {tableName}").fetchone()[0]


def test_tables_are_created(connection):
    # every table from schema.sql exists in the fresh database
    tableRows = connection.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    tableNames = {row["name"] for row in tableRows}
    assert tableNames >= {"employers", "postings", "posting_locations", "runs", "sightings"}


def test_same_run_twice_adds_no_duplicates(connection):
    # the same two postings in two runs are stored once each, under one employer
    testPostings = [make_posting("monzo_swe_1"), make_posting("monzo_data_2", title="Data Intern")]
    db.record_run(connection, testPostings, "2026-12-25T07:00:00+00:00", "")
    db.record_run(connection, testPostings, "2026-12-26T07:00:00+00:00", "")
    assert count_rows(connection, "postings") == 2
    assert count_rows(connection, "employers") == 1


def test_posting_seen_in_2_runs_has_2_sightings(connection):
    # each run adds its own sighting, so one posting in two runs has two
    testPostings = [make_posting("monzo_swe_1")]
    firstRunId = db.record_run(connection, testPostings, "2026-12-25T07:00:00+00:00", "")
    secondRunId = db.record_run(connection, testPostings, "2026-12-26T07:00:00+00:00", "")
    sightingRows = connection.execute("SELECT run_id FROM sightings ORDER BY run_id").fetchall()
    assert [row["run_id"] for row in sightingRows] == [firstRunId, secondRunId]


def test_failed_run_saves_nothing(connection):
    # the second posting has no title, which breaks NOT NULL halfway through the run
    # the transaction should undo the run row and the first posting too
    testPostings = [make_posting("monzo_swe_1"), make_posting("arm_broken_2", company="Arm", title=None)]
    with pytest.raises(sqlite3.IntegrityError):
        db.record_run(connection, testPostings, "2026-12-25T07:00:00+00:00", "")
    for tableName in ["runs", "employers", "postings", "sightings"]:
        assert count_rows(connection, tableName) == 0


def test_sighting_for_missing_posting_is_refused(connection):
    # foreign keys are on, so a sighting can't point at a posting that doesn't exist
    with connection:
        cursor = connection.execute("INSERT INTO runs (started_at, source) VALUES (?, ?)", ("2026-12-25T07:00:00+00:00", "fetcher"))
    runId = cursor.lastrowid
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute("INSERT INTO sightings (posting_id, run_id) VALUES (?, ?)", (999, runId))