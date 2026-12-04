# Product analytics (Mixpanel)

Off by default. Set `MIXPANEL_TOKEN` (Render → Environment) to turn it on; the dashboard reads it from `GET /api/config`. Visitors with Do Not Track on are never tracked. Events carry no cookies or IP (`ip=0`), and never include note text, messages, names or appointment ids, only flags and counts.

The numbers come from visitors to a synthetic-data portfolio demo, so they show how the demo is used, not how real coordinators behave.

## Events

| Event | Properties | Fired when |
|---|---|---|
| Page Viewed | width_bucket | dashboard loads |
| Tab Viewed | view (risk, cascade, live, vr) | a tab is opened |
| Visit Note Submitted | length_bucket | a visit note is sent for a report |
| Visit Report Result | held_for_review, red_flag_count, source_cited | the report comes back |
| Recovery Requested | endpoint | a recovery or reschedule is requested in the Live tab |
| Next Free Day Requested | trigger (coordinator, family_declined) | the next free day is searched |
| Fix Approved | kind (flagged_visit, late_cascade) | the coordinator approves a suggested fix |
| Cover Requested | none | a nurse is asked to cover |
| Message Copied | none | a drafted message is copied |

## Funnels to build in Mixpanel

1. **Visit-report funnel:** Page Viewed → Tab Viewed (view = vr) → Visit Note Submitted → Visit Report Result. Break down the last step by `held_for_review`.
2. **Coordinator funnel:** Page Viewed → Tab Viewed (view = live) → Recovery Requested → Cover Requested.
3. **Approval funnel:** Tab Viewed (view = risk) → Fix Approved.

## Questions it answers
- Do visitors reach the visit-report tab, and how many submit a note of their own?
- Of submitted notes, what share is held for review, and how often is a source cited?
- Where do visitors stop in the coordinator flow?
