-- The same numbers that the report should show, calculated in SQL. See README, "Check the report".
SELECT l.line,
       d.month,
       SUM(f.tested) AS tested,
       SUM(f.failed) AS failed,
       ROUND(100.0 * (SUM(f.tested) - SUM(f.failed)) / SUM(f.tested), 2) AS pass_rate_percent
FROM fact_batches f
JOIN dim_line l USING (line_id)
JOIN dim_date d USING (date)
GROUP BY l.line, d.month
ORDER BY l.line, d.month;
