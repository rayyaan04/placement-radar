WITH posting_first_run AS (
    SELECT MIN(run_id) AS first_run_id, posting_id 
    FROM sightings
    GROUP BY posting_id
)

SELECT runs.run_id, runs.started_at, COUNT(first_run_id) AS new_roles_this_run
FROM runs
LEFT JOIN posting_first_run ON posting_first_run.first_run_id = runs.run_id
GROUP BY runs.run_id
ORDER BY runs.started_at