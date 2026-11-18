---
name: weekly-local-ads-readout-local-ads
description: Builds a short weekly readout for a local business ads account, or for each client of an agency, with spend, leads, booked jobs on matured leads, tracking health, what changed, and at most three owner-assigned actions, defaulting to the T07 pooled line for thin sources. Use when someone types "weekly ads readout", "Monday ads report", "weekly report for my clients' ads", or "what happened in ads this week". Not for a one-metric deep dive; use cost-per-booked-job-local-ads.
---

# Weekly Local Ads Readout

## Use this skill when

An owner, an in-house marketer, or an agency running several local clients wants one short weekly readout from the exports already on hand. This skill invents no numbers. It runs two pack helpers, `cost_per_job.py` and `lead_to_booked.py`, on the exports, and arranges their output with the outputs of other skills into a scorecard, a tracking check, a change list, a decision table, and a short action list. Thin sources use the pooled T07 line by default. For an agency, it builds one readout per client plus a roll-up table, and never mixes clients' numbers.

Common requests:

- "Weekly ads readout."
- "Monday ads report."
- "Weekly report for my clients' ads."
- "What happened in ads this week?"

Send these jobs to another skill:

- A deep dive into cost: `cost-per-booked-job-local-ads`.
- A budget decision: `scale-or-hold-decision-local-ads`.
- A tracking problem: `google-ads-conversion-audit-local-ads`.
- Which campaigns book: `lead-to-booked-by-campaign-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01), and a junk term below its click floor stays `monitor` (T19).

### Required

- Spend and leads per channel for the last full week and the week before.
- Spend and booked jobs by channel for the last 90 days, with a date column, for the pooled line (T07). One row per channel per week, dated by the first day of the week. Count booked jobs by booked date, the day the job was booked, and use that rule for every row. Run the helper with `--row-days 7`, so a week that straddles the window start is kept.
- Leads for the last 90 days from the CRM, with lead date, booked date, and source or campaign, so a matured cohort can be counted under T02. With no lead CRM, as at many clinics and practices, build the paid rows from tagged booked calls and the Meta lead download, as the paid-rows recipe in `getting-your-data.md` describes, plus spend. Then the matured-cohort line is `needs_data`, and the pooled line carries the readout. If the front desk tags booked calls in the call tracker, send the 90-day call export with `campaign`, the call date as `lead_date`, and `booked_date` for booked calls only. Existing-patient and repeat calls must be removed or marked in an `existing_patient` column first. That gives a phone-lead cohort line (see the call-tracker bridge in `getting-your-data.md`).
- A change log for the week: budgets, bids, ads, targeting, negatives, tags.
- Call answer rate for the week, if calls matter to the account.
- Definition of a booked job, the currency, and the time zone.

### Optional

- Outputs of other skills in this pack for the same window.
- `client_profile.md` filled in from `../local-ads-shared/templates/client_profile.md`: booking lag, booked-job definition, gross profit per job, brand terms, staffed hours, service area, time zone, and currency.
- Staffing or holiday notes that explain a swing.
- For an agency: the same exports per client, in separate files.

Export route:

1. From Google Ads and Meta Ads Manager, export spend and leads by campaign for two full weeks.
2. From the CRM, export the last 90 days of leads with lead date, booked date, and source or campaign, and the weeks before the readout week. With no lead CRM, follow the paid-rows recipe in `getting-your-data.md`: the call export with front-desk booked tags, with existing-patient and repeat calls removed or marked (see the call-tracker bridge there), the Meta lead download with the booked column filled in, and new patients by referral source per week from the practice or booking software for the mixed rows.
3. From call tracking, export calls with answered status for the week.
4. Paste the change history from each platform.

Build each helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the week, the previous week, currency, time zone, and the booked-job definition. For an agency, start one readout per client.
2. Build the 90-day file. From the CRM or booking system, count booked jobs per channel per week by booked date. Put each count in `booked_jobs` on that channel's row, beside the spend for the same channel and week, with the week's first day in `date`. This is the file `templates/small_account.csv` describes. Never use the lead date for these rows, so one rule holds across channels and weeks.
3. Fill the scorecard. Spend and leads are for the readout week. Booked jobs come from the latest matured cohort: the leads of the week that ended at least the T02 lag before the export date. Run the lead helper with `--from` and `--to` set to that cohort week, so only its leads are counted, and name those dates in the output. A `lead_window:` line confirms the range:
   `python3 "<skill-dir>/../local-ads-shared/scripts/lead_to_booked.py" "<absolute path to your CRM leads CSV>" --as-of 2026-11-16 --from 2026-10-26 --to 2026-11-01`
   A readout week younger than the lag shows its booked jobs as `immature`, not as a drop. Cost per booked job in the scorecard comes only from the cost helper on matching dates, or from the 90-day pooled line. Never divide one week's spend by a different week's jobs. For the pooled line run:
   `python3 "<skill-dir>/../local-ads-shared/scripts/cost_per_job.py" "<absolute path to your spend and jobs CSV>" --window-days 90 --row-days 7 --as-of 2026-11-16 --pool name=a,b`
   With no lead CRM there is no lead-level booked date for form leads. Build the paid rows with the paid-rows recipe in `getting-your-data.md`: booked calls tagged on the Google Ads tracking numbers plus booked website forms that carry a `gclid` or paid UTM for `google_ads`, and the rows marked booked in the Meta lead download for `meta_leadform`. Practice-software Google and Facebook counts, and patients with no source, go on `google_mixed`, `facebook_mixed`, and `nosource_mixed` rows, and the helper's `mixed_bound:` line then gives a best case. Read it as a best case, not as true bounds: the paid per-channel costs are the ceiling. If the front desk also tags booked calls in the call tracker, run `lead_to_booked.py` on the call export for a phone-lead cohort line, and label it "phone leads, front-desk tags". First remove existing-patient and repeat calls, or mark them in an `existing_patient` column. If they cannot be separated, report the rate as a floor, tag it `hypothesis`, and do not report a weak label from it. Otherwise skip the lead helper. Report the form-lead cohort line as `needs_data`, with the reason "no lead-level booked date", and do not present it as a failure of the account. Cost per booked job then comes from the pooled line alone, with `--row-days 7`.
4. For a source under T01 in the week, switch to the T07 pooled 90-day line. Label it `pooled` and keep the weekly number as arithmetic only. A source with enough booked jobs in 90 days, such as one main campaign, needs no pool: use its own 90-day line. A single campaign with no pool partner that is still under T01 in the T07 window stays `needs_data` for its cost. Say what the owner can do: keep it running until it reaches the floor, or read it by its booked rate from the Meta lead download with `meta_lead_quality.py`.
5. Run the tracking check. Compare primary conversion counts with clicks over the two weeks. If the T12 pattern holds, escalate to `google-ads-conversion-audit-local-ads`. If it does not, write "no T12 pattern" and move on.
6. List what changed. For every change, name the date, the owner, and whether it could explain the movement. Keep causes as `hypothesis`.
7. Check the phone. Give the answered rate with the number of calls behind it. Under T21 the rate is judged only with at least the call minimum in T21, and otherwise it is `needs_data`. If it is judged and sits under the T21 floor, say so in one line and route to `call-quality-by-campaign-local-ads`.
8. Write the decision table with verdict labels. A movement inside a week is `monitor`, not a finding, unless a threshold is crossed. Print "Change vs last week" only beside the counts it rests on, this week's and last week's booked jobs. Take last week's cohort figure from last week's readout, not from today's export, because today's export gives last week's leads more days to book and so overstates the improvement or hides a drop. If last week's readout is missing, count bookings within the same number of days after the lead in both weeks and say so, or leave the change out and write `needs_data`. Mark that change `monitor` whenever either week's booked jobs are below T01. If both weeks meet T01, say which counts were compared.
9. Write at most three actions. Each has an owner, a due date, and an approval flag. An action that changes the account is `approval_needed`.
10. List data gaps in one block, with the verdict each would firm up.
11. For an agency, add the roll-up table last: one row per client, with the status, the first action, and the owner. Never add spend or jobs across clients in one cell.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`. Cite a threshold instead of restating it.

| Pattern | Verdict | Next step |
|---|---|---|
| Source under T01 for the week | `needs_data` | Use the T07 pooled line |
| Booked jobs for a week younger than the lag | `needs_data` | Show as immature |
| No lead CRM, so no lead-level booked date | `needs_data` for the cohort line only | Use the pooled line from weekly counts |
| Conversions fall with clicks flat (T12) | `confirmed` as a pattern, `possible` as a cause | `google-ads-conversion-audit-local-ads` |
| Answered rate under T21 | `confirmed` as a handling gap | `call-quality-by-campaign-local-ads` |
| Platform leads far from CRM leads (T05) | `possible` | `ad-platform-vs-crm-lead-check-local-ads` |
| A budget increase is proposed | `hold` | `scale-or-hold-decision-local-ads` |
| Movement inside one week, no threshold crossed | `monitor` | Recheck next week |

Keep the readout to one page per client. A client reads the scorecard and the actions. Decision table is for the person doing the work.

## Monthly client version

Agencies often send a monthly note instead of a weekly one. Use the same scorecard and tracking check over 30 days, or over 90 days for thin sources (T07). Ask for the last 120 days of spend and booked jobs, so that the 90-day line this month and the 90-day line a month earlier both have full data. Add two lines of trend:

- Pooled cost: cost per booked job from the 90-day pooled line this month against the pooled line a month earlier, each with its booked-job count. Both windows share most of their days, so this trend moves slowly. Say so beside the line.
- Booked jobs: the last 30 days against the 30 days before them, summed by hand from the weekly rows by booked date. These windows do not overlap. If either count is under T01, report both as arithmetic only.
- If the helper prints a `coverage_note:` line, the earlier window is partial: show the trend as `needs_data`. If either 90-day count is under T01, show the trend as arithmetic only and say the volume is too thin to compare.

Booked jobs still come from matured leads (T02). Keep the same three-action limit and the same approval rules.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Weekly readout: [account or client], [week dates], [currency], [time zone]
Booked job means: [definition] | Booking lag: [days] (T02)

### Scorecard
| Channel | Spend | Leads | Booked jobs, latest matured cohort | Cost per booked job | Change vs last week |
|---|---|---|---|---|---|

### Tracking health
[conversion counts against clicks, T12 result]

### What changed
| Date | Change | Owner | Could explain a movement |
|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Actions (at most three)
| Action | Owner | Due | Approval needed |
|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

For an agency, add:

```markdown
### Roll-up (one row per client, no summed numbers)
| Client | Status | First action | Owner |
|---|---|---|---|
```

## Practical example

Illustrative only: made-up numbers for one clinic client. Week of 2026-11-09, booking lag 14 days (T02).

| Channel | Spend | Leads | Booked jobs, latest matured cohort (leads of 2026-10-26 to 2026-11-01) | Cost per booked job | Change vs last week |
|---|---|---|---|---|---|
| Google non-brand | 1,150 | 22 | 5 of 17 matured leads | needs_data (T01) | spend +4%, `monitor` (booked jobs under T01 in both weeks) |
| Meta lead form | 640 | 31 | 3 of 20 matured leads | needs_data (T01) | leads +18%, `monitor` (booked jobs under T01 in both weeks) |
| Two Meta lead forms (90-day pooled) | 6,600 | 118 | 21 | 314.29, `pooled` | not compared |
| Google non-brand (90-day) | 8,400 | n/a | 28 | 300.00, `ok` | not compared |

Tracking health: calls and form events fell 3% with clicks down 2%. No T12 pattern. What changed: one new Meta form on 2026-11-10, owner the marketer. Answered rate for the week was 64% on 47 calls, so it is judged under T21 and sits under the floor, and the readout names it. Verdict: `monitor` for the spend and lead movement, `confirmed` for the answering gap. Weekly cohort rows are too thin for a cost, so they stay `needs_data`. Google non-brand, the main channel, has 28 booked jobs in 90 days and meets T01, so its own 90-day line of 300.00 is usable without a pool. Its leads were not pulled for that window, so the leads cell reads n/a. Pooled Meta sums two cold lead forms, has 21 booked jobs, and meets T01, so its 314.29 is usable arithmetic. Actions: 1) run `ad-schedule-vs-answer-rate-local-ads` on the call log by hour to see when calls go unanswered, owner the practice manager, due 2026-11-20, no approval; 2) before any Meta budget change, run `scale-or-hold-decision-local-ads` on the pooled line, since T01 is met but tracking and learning are not yet checked, owner the marketer, due 2026-12-01, approval needed; 3) check the new Meta form against booked jobs after the lag, owner the marketer, due 2026-11-30, no approval.

### Example without a lead CRM

Illustrative only: made-up numbers for a two-dentist clinic with a call tracker and practice software, and no lead CRM. Same 90-day window, gross profit per job 300.00. Arithmetic done by hand from the figures shown.

| Line | Spend | Booked jobs | Cost per booked job | Verdict |
|---|---|---|---|---|
| Google Ads: booked calls tagged on the tracking numbers, plus booked website forms with a `gclid` | 6,000 | 24 | 250.00, `ok` at T01, T06 `review` | `confirmed` as arithmetic, `likely` margin pressure |
| Meta lead form: rows marked booked in the lead download | 3,000 | 12 | 250.00 | `needs_data`, under T01 |
| Mixed rows: Google 10, Facebook 4, no source 20 | none | 34 | not a paid cost | `mixed_bound:` best case 128.57 |
| Form-lead cohort | n/a | n/a | n/a | `needs_data`, no lead-level booked date |

Google's 250.00 is a ceiling, since a patient who saw an ad and booked another way is missed. Best case is 128.57, which is 9,000 over 70 jobs, and it holds only if every mixed job came from ads. No-source patients sit on a mixed row, so `unattributed` stays empty and `blended_media` reads 250.00. Meta is one campaign under T01 with no pool partner, so its cost stays `needs_data`. Its owner can keep it running until it reaches the floor, or read it by its booked rate from the lead download once it has T03 valid leads. Action: ask the front desk to tag every booked call this week, owner the practice manager, due 2026-11-20, no approval.

## Common failure modes

- Reporting a week younger than the booking lag as a drop in booked jobs.
- Reading a weekly movement as a finding.
- Writing more than three actions.
- Adding numbers across clients in an agency roll-up.
- Restating a threshold number instead of citing the T-ID.
- Writing a change as if it caused a movement.

## Route to next

Cost: `cost-per-booked-job-local-ads`. Budget: `scale-or-hold-decision-local-ads`. Tracking: `google-ads-conversion-audit-local-ads`. Phone: `call-quality-by-campaign-local-ads`. Platform gap: `ad-platform-vs-crm-lead-check-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never mix one client's numbers into another client's readout.
- Never present an immature week as a result.
- Never write more than three actions.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
