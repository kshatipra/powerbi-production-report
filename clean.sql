-- Turns the raw tables into a star schema: one table with the numbers (fact) in the middle,
-- and small tables that describe them (dimensions) around it. Power BI works best with this shape.

-- Rows that cannot be right are not deleted silently. They go into their own table.
CREATE TABLE rejected AS
SELECT DISTINCT *, 'more failed than tested' AS reason
FROM raw_batches
WHERE CAST(failed AS INTEGER) > CAST(tested AS INTEGER);

CREATE TABLE dim_line AS
SELECT ROW_NUMBER() OVER (ORDER BY line) AS line_id, line
FROM (SELECT DISTINCT 'Line ' || UPPER(SUBSTR(TRIM(line), -1)) AS line FROM raw_batches);

CREATE TABLE dim_product AS
SELECT product AS product_id, name AS product
FROM raw_products;

CREATE TABLE dim_defect AS
SELECT ROW_NUMBER() OVER (ORDER BY defect) AS defect_id, defect
FROM (SELECT DISTINCT defect FROM raw_defects);

-- DISTINCT removes the batches that were exported twice. It runs after the line names are
-- repaired, because the two copies of a batch could be spelled differently.
CREATE TABLE fact_batches AS
SELECT DISTINCT
    b.batch                    AS batch_id,
    b.day                      AS date,
    l.line_id,
    b.product                  AS product_id,
    b.shift,
    CAST(b.tested AS INTEGER)  AS tested,
    CAST(b.failed AS INTEGER)  AS failed
FROM raw_batches b
JOIN dim_line l ON l.line = 'Line ' || UPPER(SUBSTR(TRIM(b.line), -1))
WHERE b.batch NOT IN (SELECT batch FROM rejected);

-- Date, line and product are repeated here, so that every filter in the report
-- works on both fact tables without connecting them to each other.
CREATE TABLE fact_defects AS
SELECT f.batch_id, f.date, f.line_id, f.product_id, d.defect_id, CAST(r.units AS INTEGER) AS units
FROM raw_defects r
JOIN fact_batches f ON f.batch_id = r.batch
JOIN dim_defect d ON d.defect = r.defect;

-- Every day of the period, also weekends. The time functions in Power BI need a full calendar.
CREATE TABLE dim_date AS
WITH RECURSIVE days(date) AS (
    SELECT DATE(MIN(date), 'start of year') FROM fact_batches
    UNION ALL
    SELECT DATE(date, '+1 day') FROM days
    WHERE date < (SELECT DATE(MAX(date), 'start of year', '+1 year', '-1 day') FROM fact_batches)
)
SELECT date,
       CAST(STRFTIME('%Y', date) AS INTEGER) AS year,
       CAST(STRFTIME('%m', date) AS INTEGER) AS month_number,
       STRFTIME('%Y-%m', date)               AS month
FROM days;
