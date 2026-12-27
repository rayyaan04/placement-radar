import sqlite3
import re 
from pathlib import Path

# repo folder, worked out from where this file lives
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATABASE_PATH = REPO_ROOT / "data" / "radar.db"
SCHEMA_PATH = REPO_ROOT / "schema.sql"


def connect(databasePath):
    conn = sqlite3.connect(databasePath)
    conn.execute("PRAGMA foreign_keys = on")
    conn.row_factory = sqlite3.Row
    return conn


def create_tables(conn, schemaPath):
    schemaText = Path(schemaPath).read_text()
    conn.executescript(schemaText)

def split_locations(locationText):
    # splits "london; manchester" into ["london", "manchester"]
    pieces = re.split(r"[;|]", locationText or "")
    # strip spaces off each piece and drop empty ones
    return [piece.strip() for piece in pieces if piece.strip()]


def record_run(conn, postings, startedAt, errors, source="fetcher"):
    # saves one whole run: the run row, every posting, its cities and one sighting each
    with conn:
        cursor = conn.cursor()

        # the run row, then keep its new id
        cursor.execute(
            "INSERT INTO runs (started_at, source, errors) VALUES (?, ?, ?)",
            (startedAt, source, errors),
        )
        runId = cursor.lastrowid

        for posting in postings:
            # add the employer/update its platform if the name already exists
            cursor.execute(
                "INSERT INTO employers (name, platform) VALUES (?, ?) "
                "ON CONFLICT(name) DO UPDATE SET platform = excluded.platform",
                (posting.company, posting.source),
            )
            # look up the employers id
            employerId = cursor.execute(
                "SELECT employer_id FROM employers WHERE name = ?",
                (posting.company,),
            ).fetchone()["employer_id"]

            # add the posting/update its title and link if the key already exists
            cursor.execute(
                "INSERT INTO postings (posting_key, employer_id, title, posting_url) VALUES (?, ?, ?, ?) "
                "ON CONFLICT(posting_key) DO UPDATE SET title = excluded.title, posting_url = excluded.posting_url",
                (posting.key, employerId, posting.title, posting.url),
            )
            # look up the postingid
            postingId = cursor.execute(
                "SELECT posting_id FROM postings WHERE posting_key = ?",
                (posting.key,),
            ).fetchone()["posting_id"]

            # one row per city skipped if that city is already stored
            for city in split_locations(posting.location):
                cursor.execute(
                    "INSERT OR IGNORE INTO posting_locations (posting_id, city) VALUES (?, ?)",
                    (postingId, city),
                )

            # this posting was seen in this run
            cursor.execute(
                "INSERT OR IGNORE INTO sightings (posting_id, run_id) VALUES (?, ?)",
                (postingId, runId),
            )
    return runId