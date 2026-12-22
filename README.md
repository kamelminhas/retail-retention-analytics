# CDNOW | Do larger first baskets predict repeat purchases?

The [CDNOW master file](https://brucehardie.com/notes/026/notes_on_CDNOW_master.pdf) distributed with Lifetimes contains 69,659 rows from January 1997 through June 1998. All 23,570 customers first bought in Q1 1997. Of these, 4,115 returned within 30 days and 6,887 within 90 days. Return visits generated $480,689.14 through day 90, or $20.39 per acquired customer.

The 3+ CD segment returned at 37.2% versus 24.0% for one-CD buyers. The gap persisted in every month. Repeat spend per acquired customer was $39.62 versus $11.25. The one-CD group still supplied the most repeat customers (2,861). A randomized follow-up offer within that segment could measure incremental gross profit after discounts against a holdout group.

SQL sums all purchases on day zero to define the basket and counts each returning customer once per horizon. Day 90 is included. Cents90 includes day zero. RepeatCents90 excludes it. There are 255 repeated rows beyond the first occurrence of each unique tuple. No transaction ID distinguishes identical valid purchases from duplicates, so all rows are retained. Counts of returning customers are insensitive to same-day duplication overall, while spend and segment assignments can change. SQLite output is independently checked against pandas for every cohort and basket.

### Power BI

Extract the whole folder. Open PowerBI/Retention.pbip in Power BI Desktop on Windows with project and enhanced report format support. Refresh the import model to load the nine embedded rows. Select a basket to explore other visuals. Confirm a total of 23,570 acquired customers and 29.2% repeat at 90 days with filters cleared. Ratio measures divide summed counts. The report and project metadata passed Microsoft JSON schema validation. The model and visuals still need a native Desktop run. The offline HTML works on Mac. To refresh the embedded data after SQL changes, run build.py then report.py. This regenerates the Power BI source, so save manual changes separately.

## Run locally

Download and extract the repository, then open index.html in a browser for the interactive snapshot. To rebuild analysis outputs with Python 3.12, run the following from this directory.

```sh
python -m pip install pandas
python -m pip install --no-deps lifetimes==0.11.3
python build.py
python report.py
```

The dashboard embeds the published results. Rerunning the scripts regenerates the analysis files separately.
