# SQL analysis on CareOps data

12 queries on the synthetic CareOps tables (10,000 appointments, 2,000 patients, 20 providers, 4,626 messages; Jun-Aug 2026).
Skills shown: joins (2 and 3 table), conditional aggregation, CASE bucketing, CTEs, window functions (LAG, RANK, ROW_NUMBER, running SUM), HAVING, cohort analysis.

Run: `python sql/run.py` (loads the CSVs into in-memory SQLite and prints every result).

| # | Question | What it shows |
|---|----------|---------------|
| 1 | Outcome rates by service type | Nursing Visit has the highest no-show rate (18.2%) |
| 2 | No-show by booking lead time | Flat (16.0 to 16.6%), so lead time is not a driver here |
| 3 | No-show by previous no-shows | Rises steadily: 13.1% (0 prior) to 29.9% (5 prior) |
| 4 | Provider league table | 3-way join with delay on completed visits |
| 5 | Monthly trend + MoM change | LAG window function |
| 6 | Providers ranked within area | RANK over partition, min 100 visits |
| 7 | Message intent vs final outcome | Intent barely predicts outcome (no response: 18.5% no-show vs 16.6% confirm) |
| 8 | Channel quality | Calls get the most confirms (46.7%) vs SMS (42.0%) |
| 9 | Delay cascade by delay size | 0% under 10 min, 23.9% at 10-19, 100% at 20+ |
| 10 | Concentration of no-shows | Patients with 2+ no-shows cause 56.8% of all no-shows |
| 11 | Cohort retention by first-visit month | June cohort: 82% still booking in month 2, 78% in month 3. July cohort starts weaker (20.2% no-show vs 15.5%) and improves to 17.4% in month 2 |
| 12 | No-show by a patient's visit number | Flat (15.7 to 17.7%), so tenure alone does not make patients more reliable here |

Honest caveat: the data is synthetic, so some relationships are flat by construction (Q2, Q7, Q12). The data starts on 1 June, so the June cohort also holds patients who were already active before then, and the August cohort has only one month of history. The previous-no-show effect (Q3), the delay cascade threshold (Q9) and repeat-no-show concentration (Q10) are the actionable ones, and they match the product logic: flag repeat no-show patients for a confirmation call, and add buffer once a delay passes 10 minutes.
