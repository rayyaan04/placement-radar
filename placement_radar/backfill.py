# loads every archived posting into the database
import json
from collections import defaultdict

from placement_radar import db
from placement_radar.models import Posting


def main():
    archiveFolder = db.REPO_ROOT / "data" / "archive"
    # date -> list of postings first seen that day, a missing date starts as an empty list
    postingsByDate = defaultdict(list)
    undatedCount = 0

    for archivePath in archiveFolder.glob("*.json"):
        # read the file, turn the json into a dict, then the dict into a posting
        postingData = json.loads(archivePath.read_text(encoding="utf-8"))
        posting = Posting(**postingData)
        if not posting.first_seen:
            undatedCount += 1
            continue
        postingsByDate[posting.first_seen].append(posting)

    connection = db.connect(db.DEFAULT_DATABASE_PATH)
    db.create_tables(connection, db.SCHEMA_PATH)

    # oldest day first
    for seenDate in sorted(postingsByDate):
        datePostings = postingsByDate[seenDate]
        db.record_run(connection, datePostings, f"{seenDate}T00:00:00Z", "")

    connection.close()

    postingCount = sum(len(datePostings) for datePostings in postingsByDate.values())
    print(f"loaded {postingCount} postings into {len(postingsByDate)} runs, skipped {undatedCount} with no first_seen")


if __name__ == "__main__":
    main()