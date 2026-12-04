# CareOps Power BI dashboard: build guide

Goal: a 3-page report on why home-care visits get missed and what the coordinator should act on. Time: about 2 to 3 hours the first time.

Power BI Desktop is free but Windows-only. Install it from the Microsoft Store ("Power BI Desktop").

## 0. Get the data
Download these 5 files from https://github.com/Ritikajaiswal2707/careops/tree/main/data into one folder: `appointments.csv`, `operational.csv`, `patients.csv`, `providers.csv`, `communications.csv`. (Open each file on GitHub and use the download icon.)

## 1. Load the data
1. Home → Get data → Text/CSV → pick `appointments.csv` → Transform Data. Repeat for the other four from the same Power Query window (New Source → Text/CSV).
2. In Power Query, select the `providers` query, right-click the column `area` → Rename → `provider_area`. This avoids two columns both called `area`.
3. Check each column's type: `date` = Date, numbers = Whole/Decimal number, `cancelled`, `replacement_required`, `delay_cascade_triggered`, `downstream_notified`, `new_patient` = True/False.
4. Home → Close & Apply.

## 2. Build the model (Model view, the third icon on the left)
Create a date table first: Modeling → New table, paste the `Dim Date` line from `measures.dax`. Then add the `Week Start` and `Month Name` columns.

Drag to create these relationships (one side → many side):
| From (one) | To (many) |
|---|---|
| patients[patient_id] | appointments[patient_id] |
| providers[provider_id] | appointments[provider_id] |
| 'Dim Date'[Date] | appointments[date] |
| appointments[appointment_id] | operational[appointment_id] (one-to-one) |
| appointments[appointment_id] | communications[appointment_id] (one-to-many) |

Keep all filter directions on Single, except the one-to-one, which Power BI sets to Both. Right-click `Dim Date` → Mark as date table → choose `Date`.
Hide the key columns in Report view (right-click → Hide in report view) so you only see fields you'd chart.

## 3. Add measures
Open `measures.dax`. For each line starting with a name and `=`, use Home → New measure and paste it. Put them in a table called `_Measures` if you like. Then check every number against `VALIDATION.md` before drawing anything. If a number is off, fix the model first.

## 4. Page 1: "Are visits getting done?"
- Cards: Total Visits, Completion %, No-Show %, Missed %.
- Line chart: X = 'Dim Date'[Week Start], Y = Completion % and No-Show %.
- Clustered bar: Y = appointments[service_type], X = Missed %.
- Donut: Legend = appointments[status], Values = Total Visits.
- Slicers: 'Dim Date'[Date] (Between), patients[area] (rename the title to "Patient city"), appointments[service_type].

## 5. Page 2: "Who misses visits?"
- Column chart: X = patients[previous_no_shows], Y = Completion %. This is the main chart; the drop from 75.9% to 50.2% is the story.
- Clustered column: X = patients[new_patient], Y = No-Show %.
- Column chart: X = appointments[time_slot], Y = No-Show %.
- Matrix: Rows = patients[area], Columns = patients[new_patient], Values = No-Show %. Add conditional formatting (Cell elements → Background colour) so the worst cell stands out.
- Text box on the page with one sentence of what to do: "Prioritise reminder calls for new patients and patients with 2+ earlier no-shows."

## 6. Page 3: "What does it cost operations?"
- Cards: Replacement Needed %, Delay Cascade %, Avg Delay (min, completed visits).
- Bar: X = providers[provider_id], Y = Completion %, with Tooltips: providers[specialization], providers[employment_type]. Sort ascending so the weakest providers show first.
- Clustered bar: Y = communications[channel], X = Messages, with Legend = communications[extracted_intent].
- Slicers: providers[employment_type], providers[provider_area].

## 7. Polish and publish
- Use one colour for good (completed) and one for bad (no-show, missed) on every page.
- Give each chart a plain title that states the question, e.g. "Completion drops as past no-shows rise".
- View → Page view → Fit to page. Check each page at normal size.
- File → Save as `careops_dashboard.pbix`. File → Export → Export to PDF.
- Take a screenshot of each page. Put the .pbix, the PDF and the screenshots in a `powerbi/` folder in the repo.
- Publishing to the web needs a work or school Power BI account; a free personal account can't make public links. The PDF and screenshots are enough for your portfolio.

## 8. How to talk about it
"I built a Power BI model over 10,000 synthetic home-care visits with five related tables and a date table, wrote DAX measures, and checked every figure against an independent pandas calculation. The dashboard shows that, in this dataset, completion falls from 76% to 50% as a patient's past no-shows rise, and new patients no-show at 24% versus 14% for returning ones, which points to where reminder calls should go first."

Only put it on your resume once the .pbix and screenshots are in the repo.
