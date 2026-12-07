-- CareOps SQL analysis (SQLite syntax; works on Postgres with minor changes)
-- Tables: appointments, communications, operational, patients, providers, availability
-- Data is synthetic. Load with sql/run.py

-- Q1. Outcome mix and rates by service type (conditional aggregation)
SELECT service_type,
       COUNT(*) AS visits,
       ROUND(100.0*SUM(status='Completed')/COUNT(*),1) AS completion_pct,
       ROUND(100.0*SUM(status='No-Show')/COUNT(*),1)   AS no_show_pct,
       ROUND(100.0*SUM(status='Cancelled')/COUNT(*),1) AS cancel_pct
FROM appointments
GROUP BY service_type
ORDER BY no_show_pct DESC;

-- Q2. No-show rate by booking lead time bucket (does booking far ahead hurt?)
SELECT CASE WHEN booking_lead_time_days <= 2  THEN '0-2 days'
            WHEN booking_lead_time_days <= 7  THEN '3-7 days'
            WHEN booking_lead_time_days <= 14 THEN '8-14 days'
            ELSE '15+ days' END AS lead_bucket,
       COUNT(*) AS visits,
       ROUND(100.0*SUM(status='No-Show')/COUNT(*),1) AS no_show_pct
FROM appointments
GROUP BY lead_bucket
ORDER BY MIN(booking_lead_time_days);

-- Q3. Do patients with past no-shows no-show again? (join patients)
SELECT p.previous_no_shows,
       COUNT(*) AS visits,
       ROUND(100.0*SUM(a.status='No-Show')/COUNT(*),1) AS no_show_pct
FROM appointments a
JOIN patients p USING (patient_id)
GROUP BY p.previous_no_shows
ORDER BY p.previous_no_shows;

-- Q4. Provider league table: top 5 by volume with delay and no-show (3-way join)
SELECT pr.provider_id, pr.area, pr.employment_type,
       COUNT(*) AS visits,
       ROUND(100.0*SUM(a.status='No-Show')/COUNT(*),1) AS no_show_pct,
       ROUND(AVG(CASE WHEN a.status='Completed' THEN o.delay_minutes END),1) AS avg_delay_min
FROM appointments a
JOIN providers pr  USING (provider_id)
JOIN operational o USING (appointment_id)
GROUP BY pr.provider_id, pr.area, pr.employment_type
ORDER BY visits DESC
LIMIT 5;

-- Q5. Monthly trend with month-over-month change in no-show rate (CTE + LAG)
WITH monthly AS (
  SELECT SUBSTR(date,1,7) AS month,
         COUNT(*) AS visits,
         100.0*SUM(status='No-Show')/COUNT(*) AS no_show_pct
  FROM appointments
  GROUP BY month
)
SELECT month, visits, ROUND(no_show_pct,1) AS no_show_pct,
       ROUND(no_show_pct - LAG(no_show_pct) OVER (ORDER BY month),1) AS mom_change_pts
FROM monthly
ORDER BY month;

-- Q6. Rank providers by no-show rate within each area (window RANK, min 100 visits)
WITH s AS (
  SELECT pr.area, a.provider_id, COUNT(*) AS visits,
         100.0*SUM(a.status='No-Show')/COUNT(*) AS no_show_pct
  FROM appointments a JOIN providers pr USING (provider_id)
  GROUP BY pr.area, a.provider_id
  HAVING COUNT(*) >= 100
)
SELECT area, provider_id, visits, ROUND(no_show_pct,1) AS no_show_pct,
       RANK() OVER (PARTITION BY area ORDER BY no_show_pct DESC) AS rank_in_area
FROM s
ORDER BY area, rank_in_area;

-- Q7. Funnel: message intent -> final visit outcome (join communications)
SELECT c.extracted_intent,
       COUNT(*) AS messages,
       ROUND(100.0*SUM(a.status='Completed')/COUNT(*),1) AS completed_pct,
       ROUND(100.0*SUM(a.status='No-Show')/COUNT(*),1)   AS no_show_pct
FROM communications c
JOIN appointments a USING (appointment_id)
GROUP BY c.extracted_intent
ORDER BY completed_pct DESC;

-- Q8. Which channel gets the most useful replies? (confirm share vs no response)
SELECT channel,
       COUNT(*) AS messages,
       ROUND(100.0*SUM(extracted_intent='Confirm')/COUNT(*),1)     AS confirm_pct,
       ROUND(100.0*SUM(extracted_intent='No Response')/COUNT(*),1) AS no_response_pct
FROM communications
GROUP BY channel
ORDER BY confirm_pct DESC;

-- Q9. Delay cascade: how often does a late visit delay the next ones, by delay bucket
SELECT CASE WHEN delay_minutes < 10 THEN '<10 min'
            WHEN delay_minutes < 20 THEN '10-19 min'
            WHEN delay_minutes < 30 THEN '20-29 min'
            ELSE '30+ min' END AS delay_bucket,
       COUNT(*) AS visits,
       ROUND(100.0*AVG(delay_cascade_triggered),1) AS cascade_pct
FROM operational
GROUP BY delay_bucket
ORDER BY MIN(delay_minutes);

-- Q10. How concentrated are no-shows? Cumulative share by repeat no-show count (CTE + running total)
WITH n AS (
  SELECT patient_id, COUNT(*) AS no_shows
  FROM appointments WHERE status='No-Show'
  GROUP BY patient_id
),
r AS (
  SELECT no_shows, COUNT(*) AS patients, no_shows*COUNT(*) AS total_no_shows
  FROM n GROUP BY no_shows
)
SELECT no_shows, patients,
       ROUND(100.0*SUM(total_no_shows) OVER (ORDER BY no_shows DESC)
             / (SELECT SUM(total_no_shows) FROM r),1) AS cum_share_of_no_shows_pct
FROM r
ORDER BY no_shows DESC;

-- Q11. Cohort analysis: patients grouped by first-visit month, share still booking and completing in later months
WITH firsts AS (
  SELECT patient_id, MIN(substr(date,1,7)) AS cohort_month
  FROM appointments GROUP BY patient_id
),
activity AS (
  SELECT a.patient_id, f.cohort_month,
         (CAST(substr(a.date,6,2) AS INT) - CAST(substr(f.cohort_month,6,2) AS INT)) AS month_offset,
         a.status
  FROM appointments a JOIN firsts f ON a.patient_id = f.patient_id
),
sizes AS (SELECT cohort_month, COUNT(*) AS cohort_size FROM firsts GROUP BY cohort_month)
SELECT ac.cohort_month, s.cohort_size, ac.month_offset,
       COUNT(DISTINCT ac.patient_id) AS active_patients,
       ROUND(100.0*COUNT(DISTINCT ac.patient_id)/s.cohort_size,1) AS retained_pct,
       ROUND(100.0*AVG(ac.status='Completed'),1) AS completion_pct,
       ROUND(100.0*AVG(ac.status='No-Show'),1) AS no_show_pct
FROM activity ac JOIN sizes s ON ac.cohort_month = s.cohort_month
GROUP BY ac.cohort_month, ac.month_offset
ORDER BY ac.cohort_month, ac.month_offset;

-- Q12. Does reliability change with tenure? No-show rate by a patient's visit number (ROW_NUMBER)
WITH seq AS (
  SELECT patient_id, status,
         ROW_NUMBER() OVER (PARTITION BY patient_id ORDER BY date, appointment_id) AS visit_no
  FROM appointments
)
SELECT CASE WHEN visit_no >= 6 THEN '6+' ELSE CAST(visit_no AS TEXT) END AS visit_number,
       COUNT(*) AS visits,
       ROUND(100.0*AVG(status='Completed'),1) AS completion_pct,
       ROUND(100.0*AVG(status='No-Show'),1) AS no_show_pct
FROM seq
GROUP BY visit_number
ORDER BY MIN(visit_no);
