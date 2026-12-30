SELECT employers.name, COUNT(postings.posting_id) AS postings,
RANK() OVER (ORDER BY COUNT(postings.posting_id) DESC) AS employer_rank
FROM employers
INNER JOIN postings ON postings.employer_id=employers.employer_id
GROUP BY employers.name
ORDER BY employer_rank 

-- 