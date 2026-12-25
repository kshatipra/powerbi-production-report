# Production quality report for Power BI

The data and the calculations for a Power BI report on three production lines: how many units pass the final test, on which line, and what is wrong with the rest.

**There is no finished report file (.pbix) here yet.** Power BI Desktop only runs on Windows. This repository has everything up to that point: cleaned tables, the formulas (measures) and the correct results to compare with. The formulas have not been run in Power BI so far.

## From raw data to the report

1. `raw/` has the data as the lines might export it, with mistakes: batches exported twice, "Line A" also written as "LINE-A", and a batch with more failed units than tested ones.
2. `clean.sql` repairs this and sorts the data into a star schema. Impossible rows go into a separate table, so nothing disappears without a trace.
3. `build_model.py` runs the SQL (with SQLite, which comes with Python) and writes the result to `model/`.
4. `measures.dax` has the formulas for Power BI.

```
          dim_date   dim_line   dim_product   dim_defect
              |          |           |            |
              +----------+-----------+            |
              |  used by both facts  |            |
        fact_batches            fact_defects -----+
   (tested, failed units)   (units per defect type)
```

All data is invented, see `generate_raw.py`.

## Build the report (on Windows)

1. Get data > Text/CSV, and load every file in `model/` except `rejected.csv`.
2. In the model view, connect each `dim_` table to the fact tables through the column they share (one to many). The two fact tables are not connected to each other.
3. Right click on `dim_date` > Mark as date table.
4. Add the measures from `measures.dax`. Format the rates as percent.
5. Suggested visuals: a line chart with Pass Rate by month and line, a bar chart with Defects by defect type, a card with Pass Rate, and filters for line and product.

## Check the report

Put line, month, Tested, Failed and Pass Rate into a table visual and compare it with `expected_results.csv`. Those numbers come from SQL (`expected.sql`), so a mistake in a DAX formula or a wrong connection shows up.

What the report should make obvious: Line B dropped to a pass rate of 86.8 % in April, from 95.2 % in March.

## Run the data part

```
python generate_raw.py     # makes raw/ again
python build_model.py      # makes model/ and expected_results.csv again
pip install -r requirements.txt
pytest
```

The tests check, for example, that no batch is counted twice and none got lost.
