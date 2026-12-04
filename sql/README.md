# SQL analysis on CareOps data

10 queries on the synthetic CareOps tables (10,000 appointments, 2,000 patients, 20 providers, 4,626 messages; Jun-Aug 2026).
Skills shown: joins (2 and 3 table), conditional aggregation, CASE bucketing, CTEs, window functions (LAG, RANK, running SUM), HAVING.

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

Honest caveat: the data is synthetic, so some relationships are flat by construction (Q2, Q7). The previous-no-show effect (Q3), the delay cascade threshold (Q9) and repeat-no-show concentration (Q10) are the actionable ones, and they match the product logic: flag repeat no-show patients for a confirmation call, and add buffer once a delay passes 10 minutes.
