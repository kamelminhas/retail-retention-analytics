# CDNOW · Who gets the next offer?

**I’d test a $3 coupon with buyers of three or more CDs first.** One-CD buyers are the biggest audience, but they spent less when they came back. Under the assumptions below, the smaller group needs a 2.64 percentage point lift to break even, compared with 3.95 points for the larger group.

[Download the dashboard](https://github.com/kamelminhas/retail-retention-analytics/raw/refs/heads/main/index.html) and open it in a browser. It runs offline. Try a different discount or margin, then change the acquisition month to check how sensitive the recommendation is.

[SQL](cohorts.sql) · [Validated cohort data](cohorts.csv) · [Power BI project](PowerBI) · [Tests](test_retention.py)

## Why wait until day 31?

Of 23,570 customers who first bought music in Q1 1997, 4,115 returned within 30 days. Sending a reminder then would miss the point for those buyers. Among the remaining **19,455**, another 2,772 returned by day 90. Discounting their purchases could cost money even if the campaign generated no extra visits.

| First basket | Eligible on day 31 | Returned on days 31–90 | Spend per late buyer | Break-even lift | Net per 1,000 offers |
|---|---:|---:|---:|---:|---:|
| 1 CD | 10,229 | 1,170 (11.4%) | $35.52 | 3.95 pp | −$106.94 |
| 2 CDs | 4,436 | 714 (16.1%) | $44.64 | 3.92 pp | −$137.20 |
| 3+ CDs | 4,790 | 888 (18.5%) | $69.61 | 2.64 pp | +$89.13 |

The last two columns are **hypothetical**. The starting scenario assumes a 40% gross margin, $0.10 per contact, a $3 discount used once by every returning recipient and a 3 percentage point absolute increase in return rate. If 3+ CD buyers respond by only 2 points, the projected gain turns into a loss. The historical data cannot tell us how much any group would respond.

![Interactive dashboard showing the historical comparison and the adjustable offer model](preview.png)

## How I would test the decision

1. At the end of day 30, identify customers in a new cohort who have made no purchase since their first day. Lock the list before seeing later outcomes.
2. Within acquisition month and first basket, split customers randomly between one offer and a no-offer holdout. Prioritize the 3+ group. An audience of 4,790 would give 2,395 per arm. Plan sample size from the minimum worthwhile profit difference and customer-level variance before launching.
3. Compare gross profit after discounts, contact and variable fulfilment costs **per assigned customer** through day 90. Include non-buyers. Report uncertainty around the difference and check whether the campaign merely pulled sales forward before expanding it.

The scenario uses historical late-buyer spend as a proxy for an incremental buyer. With baseline return probability p, absolute lift d, late spend S, margin m, coupon c and contact cost k, expected net per offer is `d × S × m − (p + d) × c − k`. Break-even lift is `(p × c + k) / (S × m − c)` when the denominator is positive and the implied return probability is feasible.

## What I checked

- The [CDNOW master file](https://brucehardie.com/notes/026/notes_on_CDNOW_master.pdf) bundled with Lifetimes contains 69,659 records from January 1997 through June 1998. SQLite sums all first-day purchases into one basket. Each buyer counts once per horizon. A day-30 return disqualifies a buyer, day 90 counts, day 91 does not.
- Across all customers, 6,887 returned by day 90, generating $480,689.14 in repeat sales. Eligible late buyers accounted for $135,237.83. Spend per late buyer excludes customers who never returned.
- The source contains 255 repeated rows beyond the first copy. With no transaction ID I kept them. Same-day duplication can affect spend and basket assignment. Results are descriptive and specific to this dataset.
- The Python build independently computes all nine cohort rows in pandas. Automated tests verify boundary cases and consistency between the CSV, browser and Power BI model.

## Power BI

Open [Retention.pbip](PowerBI/Retention.pbip) in Power BI Desktop on Windows and refresh the embedded import. Page 1 compares overall retention. Page 2 narrows the population to the day-31 audience. DAX divides summed counts across selections. With filters cleared, check for 29.2% overall repeat and 14.2% late repeat among eligible customers. The browser contains the coupon simulator.

The report metadata passed Microsoft JSON schema validation. The model bindings have automated checks. Native Power BI Desktop rendering remains unverified.

## Reproduce with Python 3.12

The build regenerates the CSV, the Power BI source and the embedded dataset in the existing HTML. Save manual Power BI edits separately before rebuilding.

```sh
python -m pip install pandas
python -m pip install --no-deps lifetimes==0.11.3
python build.py
python report.py
python -m unittest -v
```

Optional browser and online schema checks

```sh
python -m pip install playwright jsonschema
python -m playwright install chromium
python check_dashboard.py
python validate_schemas.py
```

Set SAVE_PREVIEW=1 for the browser check to refresh the screenshot. CHROMIUM_PATH can select an existing Chromium executable.
