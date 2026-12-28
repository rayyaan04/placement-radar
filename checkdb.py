from placement_radar import db

connection = db.connect(db.DEFAULT_DATABASE_PATH)

db.create_tables(connection, db.SCHEMA_PATH)
for tableName in ["employers", "postings", "posting_locations", "runs", "sightings"]:
    print(tableName, connection.execute(f"SELECT COUNT(*) FROM {tableName}").fetchone()[0])