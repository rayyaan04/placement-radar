CREATE TABLE IF NOT EXISTS "application_events" (
	"event_id" INTEGER NOT NULL,
	"posting_key" TEXT NOT NULL,
	"stage" TEXT NOT NULL CHECK (stage IN ('Applied', 'Assessment', 'Interview', 'Offer', 'Declined')),
	"stage_date" TEXT NOT NULL,
	PRIMARY KEY("event_id"),
	UNIQUE ("posting_key", "stage", "stage_date")
);