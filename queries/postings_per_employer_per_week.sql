SELECT sightings.posting_id, MIN(runs.started_at) AS first_seen_at 
FROM sightings 
INNER JOIN runs ON runs.run_id = sightings.run_id
GROUP BY sightings.posting_id

SELECT employers.name, FORMAT(first_seen_at, '####-##'), SUM(sightings.posting_id) AS new_postings
FROM sightings
INNER JOIN employers on employers.employer_id = sightings.employer_id
GROUP BY employers.name