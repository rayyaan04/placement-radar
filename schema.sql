CREATE TABLE IF NOT EXISTS "employers" (
	"employer_id" INTEGER NOT NULL,
	"name" TEXT NOT NULL UNIQUE,
	"tier" TEXT,
	"tier_provisional" INTEGER NOT NULL DEFAULT 0 CHECK (tier_provisional IN (0, 1)),
	"platform" TEXT,
	PRIMARY KEY("employer_id")
);

CREATE TABLE IF NOT EXISTS "postings" (
	"posting_id" INTEGER NOT NULL,
	"posting_key" TEXT NOT NULL UNIQUE,
	"employer_id" INTEGER NOT NULL,
	"title" TEXT NOT NULL,
	"length_months" INTEGER,
	"band" TEXT CHECK (band IN ('Placement', 'Compatible internship', 'Whitelisted internship', 'Early access')),
	"deadline" TEXT,
	"posting_url" TEXT NOT NULL,
	PRIMARY KEY("posting_id"),
	FOREIGN KEY ("employer_id") REFERENCES "employers"("employer_id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "posting_locations" (
	"posting_id" INTEGER NOT NULL,
	"city" TEXT NOT NULL,
	PRIMARY KEY("posting_id", "city"),
	FOREIGN KEY ("posting_id") REFERENCES "postings"("posting_id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "runs" (
	"run_id" INTEGER NOT NULL,
	"started_at" TEXT NOT NULL,
	"source" TEXT NOT NULL CHECK (source IN ('fetcher', 'tracker_import')),
	"errors" TEXT,
	PRIMARY KEY("run_id")
);

CREATE TABLE IF NOT EXISTS "sightings" (
	"posting_id" INTEGER NOT NULL,
	"run_id" INTEGER NOT NULL,
	PRIMARY KEY("posting_id", "run_id"),
	FOREIGN KEY ("posting_id") REFERENCES "postings"("posting_id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	FOREIGN KEY ("run_id") REFERENCES "runs"("run_id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);