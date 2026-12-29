WITH first_seen AS (
    SELECT sightings.posting_id, MIN(runs.started_at) AS first_seen_at, MAX(runs.started_at) AS last_seen_at
    FROM sightings 
    INNER JOIN runs ON runs.run_id = sightings.run_id
    GROUP BY sightings.posting_id
)


SELECT employers.name, postings.title, first_seen_at, last_seen_at, ROUND((strftime('%J', last_seen_at) - strftime('%J', first_seen_at)), 1) AS days_open, (last_seen_at = (SELECT MAX(runs.started_at) FROM runs)) AS still_open
FROM first_seen
INNER JOIN postings ON postings.posting_id = first_seen.posting_id
INNER JOIN employers ON employers.employer_id = postings.employer_id
ORDER BY days_open DESC