---
name: call-quality-by-campaign-local-ads
description: Rates the calls each campaign produces by answered rate and by how many answered calls last long enough to be real conversations, with the call_quality.py helper and the T21 and T22 thresholds. Use when someone types "are our calls any good", "call quality by campaign", "which campaign gets answered calls", or "calls from ads are too short". Not for ad hours versus answers; use ad-schedule-vs-answer-rate-local-ads.
---

# Call Quality By Campaign

## Use this skill when

A business buys calls through Google Ads call assets or a tracked number on a landing page, and wants to know which campaigns bring calls that are answered and long enough to matter. This skill reads a call tracking export, one row per call. It applies the answered-rate floor (T21) and the duration floor (T22). A qualified call is a signal, not a booked job.

Call-only ads: a Google help snippet says existing call ads may still serve while new ones cannot be created, reported as February 2026. This is unverified, because the help page could not be opened. Check it in the account. New call campaigns use responsive search ads with call assets.

Common requests:

- "Are our calls any good?"
- "Call quality by campaign."
- "Which campaign gets answered calls?"
- "Calls from ads are too short."

Send these jobs to another skill:

- Which hours of the day lose calls: `ad-schedule-vs-answer-rate-local-ads`.
- Whether the call tracking itself is set up right: `call-tracking-audit-local-ads`.
- Booked jobs by campaign: `lead-to-booked-by-campaign-local-ads`.
- Platform call counts versus the CRM: `ad-platform-vs-crm-lead-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `duration_seconds`, `answered`. One row per call. `answered` is yes or no, or a call-tracker status word such as answered, connected, missed, voicemail, abandoned, or busy. Headers "Call status" and "Status" are read as `answered`. Duration is seconds, or a clock value such as 1:15.
- Date range of the export.

### Optional

- A `call_date` column, so `--window-days` and `--as-of` can cut a window. A `lead_date` column is read when `call_date` is missing, so one call export can serve this skill and `lead-to-booked-by-campaign-local-ads`.
- Minimum call length set in the account for a call conversion. Read it from the account; do not assume it.

Export route:

1. From the call tracking tool or Google forwarding numbers, export one row per call with campaign, duration, and answered status.
2. Delete caller numbers and names before pasting. Keep only campaign, duration, and answered.
3. For small accounts, export 90 days (T07).

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range and the call source. Note whether numbers are swapped on the site or only used in ads.
2. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/call_quality.py" "<absolute path to your call log CSV>"`
   Add `--window-days 90 --as-of <export date>` for a window, and `--pool name=a,b` to pool small campaigns of the same platform and intent.
3. Read the `duration_floor_seconds:` line. It is the T22 value the helper used. Say that the pack's number may differ from the account's call-conversion setting.
4. Read answered rate per campaign. Under T21, an answered rate below the T21 line with calls at or above the T21 call minimum is `low_answer_rate`.
5. Read the share of answered calls that reach the floor. Under T22, fewer than half is `short_calls`.
6. A campaign below the T21 call minimum is `insufficient_volume` and returns `needs_data`. Pool it or widen the window under T07.
7. If a campaign has a low answer rate, check call routing and opening hours before blaming the ads. Route to `ad-schedule-vs-answer-rate-local-ads` for hours.
8. If calls are short, ask what callers wanted. Wrong-service callers, price shoppers, and job seekers all produce short calls. Keep the cause as `hypothesis`.
9. Fill the decision table. Never call a campaign good or bad from calls alone. Check booked jobs by campaign.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: inputs are the CSV path, `--pool` (repeatable), `--window-days`, `--as-of`, `--us-dates`. Required columns are `campaign`, `duration_seconds`, `answered`. A negative duration, a blank duration on an answered call, or an answered value that is not a recognised yes or no or status word exits with code 2. A blank duration on an unanswered call is not read. Output columns are `campaign`, `calls`, `answered`, `answered_rate`, `qualified`, `qualified_share_of_answered`, and `label`, with an `account` row.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Meets the floors | `confirmed` as arithmetic | Check booked jobs |
| `low_answer_rate` | Answered rate under the T21 line, calls at or above the T21 minimum | `confirmed` as a handling gap | Check routing and hours |
| `short_calls` | Under half of answered calls reach the duration floor (T22) | `likely` poor call intent | Review keywords and ad text |
| `low_answer_and_short` | Both flags | `likely` | Fix answering first |
| `insufficient_volume` | Under the T21 call floor | `needs_data` | Pool under T07 or widen the window |
| `pooled` | Small campaigns summed under T07 | `confirmed` as arithmetic | Report as one line |

| Pattern | Verdict | Next step |
|---|---|---|
| Low answer rate across all hours | `likely` routing or staffing problem | Fix the phone setup |
| Low answer rate only in some hours | `possible` schedule leak | `ad-schedule-vs-answer-rate-local-ads` |
| Many short calls from one campaign | `possible` wrong-intent traffic | `search-term-intent-filter-local-ads` |
| Platform call count far from the tracking tool | `needs_data` | `ad-platform-vs-crm-lead-check-local-ads` |
| Calls fine, few booked jobs | `possible` sales handling gap | `lead-to-booked-by-campaign-local-ads` |

Industry notes. Emergency trades such as plumbing and HVAC live on answered calls, because a missed call goes to the next advertiser. Clinics often have a front desk that is busy at lunch and at opening. Estate agents get calls in the evening and on weekends. A law firm's intake line is judged the same way, and a call that lasts through the intake questions is a better sign than a short one.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Call quality: [account], [dates], duration floor [seconds] (T22)
Call source: [tool] | Minimum call length set in account: [value or needs_data]
Command run: [exact command]

### Per campaign
| Campaign | Calls | Answered | Answered rate | Qualified | Qualified share of answered | Label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing exports and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/call_log.csv`. Read them as the call tracker of a two-dentist clinic.

```text
duration_floor_seconds:	60 (T22)
campaign	calls	answered	answered_rate	qualified	qualified_share_of_answered	label
google_search_nonbrand	60	52	86.7%	40	76.9%	ok
google_pmax	40	22	55.0%	20	90.9%	low_answer_rate
google_search_call_assets	35	30	85.7%	9	30.0%	short_calls
google_search_brand	12	11	91.7%	9	81.8%	insufficient_volume
account	147	115	78.2%	78	67.8%	ok
read:	A qualified call is a signal, not a booked job. Check booked jobs by campaign before moving budget.
```

Performance Max answered 22 of 40 calls, 55.0%, under the T21 floor. Its answered calls are long, so the problem is picking up, not caller intent. Search with call assets answered 30 of 35, 85.7%, yet only 9 of those calls reached the T22 length, 30.0%, under the T22 share. Callers hang up fast, so check the call asset wording and the keywords. Brand has 12 calls, under the T21 call minimum, so it returns `needs_data`. Recommendation: send the question of who covers the phone for Performance Max to `ad-schedule-vs-answer-rate-local-ads`, and review the call asset and ad wording.

For a dental clinic, an answered call is often an existing patient rebooking, not a new patient. Front desk staff tag those calls in the tracker before export, as the call-tracker bridge in `../local-ads-shared/references/getting-your-data.md` says. Brand campaigns carry the most of them. An answered rate counts them. A new-patient booked rate must not.

## Common failure modes

- Treating a qualified call as a booked job.
- Judging a campaign from fewer calls than the T21 minimum.
- Assuming the account's minimum call length equals the pack's duration floor.
- Blaming the ads for unanswered calls before checking routing and hours.
- Pasting caller phone numbers into the export.

## Route to next

Hours: `ad-schedule-vs-answer-rate-local-ads`. Tracking setup: `call-tracking-audit-local-ads`. Booked jobs: `lead-to-booked-by-campaign-local-ads`. Junk calls from queries: `search-term-intent-filter-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never treat a qualified call as a booked job.
- Never judge a campaign below the volume floor.
- Never state the account's call-length setting without reading it.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
