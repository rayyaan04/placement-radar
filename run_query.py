# runs one .sql file against radar.db and prints every row
# usage: python run_query.py queries/postings_per_employer_per_week.sql
import sys
from pathlib import Path

from placement_radar import db

queryPath = Path(sys.argv[1])
connection = db.connect(db.DEFAULT_DATABASE_PATH)
rows = connection.execute(queryPath.read_text(encoding="utf-8")).fetchall()
for row in rows:
    print(dict(row))
print(f"{len(rows)} rows")