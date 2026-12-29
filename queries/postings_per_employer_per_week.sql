WITH first_seen AS (
    SELECT sightings.posting_id, MIN(runs.started_at) AS first_seen_at 
    FROM sightings 
    INNER JOIN runs ON runs.run_id = sightings.run_id
    GROUP BY sightings.posting_id
)


SELECT employers.name, strftime('%Y-%W', first_seen_at) AS week, COUNT(postings.posting_id) AS new_postings
FROM first_seen
INNER JOIN postings ON postings.posting_id = first_seen.posting_id
INNER JOIN employers ON employers.employer_id = postings.employer_id
GROUP BY employers.name, week
ORDER BY week ASC, new_postings DESC