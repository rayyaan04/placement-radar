from placement_radar import db
from placement_radar.models import Posting

connection = db.connect(":memory:")
db.create_tables(connection, db.SCHEMA_PATH)

testPostings = [
    Posting(company="Monzo", title="SWE Intern", location="London; Cardiff", url="https://a", source="greenhouse", key="monzo_swe-intern_london_abc123"),
    Posting(company="Monzo", title="Data Intern", location="London", url="https://b", source="greenhouse", key="monzo_data-intern_london_def456"),
]
db.record_run(connection, testPostings, "2026-12-25T07:00:00Z", "")
db.record_run(connection, testPostings, "2026-12-26T07:00:00Z", "")

for tableName in ["employers", "postings", "posting_locations", "runs", "sightings"]:
    rowCount = connection.execute(f"SELECT COUNT(*) FROM {tableName}").fetchone()[0]
    print(tableName, rowCount)