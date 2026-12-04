# Numbers to check your Power BI report against

Computed independently in pandas from `data/*.csv` (10,000 visits, 1 June to 29 August 2026, 90 days). If your cards match these, your model and measures are right.

| Check | Expected |
|---|---|
| Total Visits | 10,000 |
| Completion % | 69.61% |
| No-Show % | 16.42% |
| Cancelled % | 9.19% |
| Rescheduled % | 4.78% |
| Missed % (no-show + cancelled) | 25.61% |
| Replacement Needed % | 30.39% |
| Delay Cascade % | 5.83% |
| Avg Delay (min, completed visits) | 5.88 |
| Cancel Intent % (of 4,626 messages) | 10.6% |

Completion % by previous no-shows (patients table): 0 → 75.9%, 1 → 68.3%, 2 → 62.0%, 3 → 57.5%, 4 → 52.1%, 5 → 50.2%.
No-Show % by patient type: returning 13.8%, new 24.0%.
No-Show % by time slot: Morning 15.6%, Afternoon 15.6%, Evening 18.0%.
No-Show % by patient city: Bengaluru 17.6%, Mumbai 16.9%, Delhi NCR 16.2%, Pune 16.1%, Hyderabad 15.3%.

## Caveat when presenting
All data is synthetic, so these patterns come from how the data was generated. Say "in this synthetic dataset" when you present them. What the project shows is the modelling, measures and design, not real-world findings. Booking lead time and employment type show almost no effect on completion in this data (about 69 to 70% for every group), so don't claim they matter.
