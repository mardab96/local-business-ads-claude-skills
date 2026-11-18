---
name: offline-conversion-import-check-local-ads
description: Checks whether booked jobs from a CRM can be sent back to Google Ads as offline conversions, counting how many booked leads still carry a click ID inside the import window, with the click_id_check.py helper and the T11 and T14 thresholds. Use when someone types "can we import booked jobs into Google Ads", "offline conversion import check", "upload booked jobs to Google", or "will my gclid upload work". Not for UTM naming problems; use utm-and-click-id-check-local-ads.
---

# Offline Conversion Import Check

## Use this skill when

A local business wants Google Ads to learn from booked jobs, not just from form fills and calls. This is possible only when the CRM stored the Google click ID with each lead and the booked date is recent enough to upload. This skill counts, from a lead export, how many booked Google leads could be imported today, and how many cannot. It does not upload anything.

Common requests:

- "Can we import booked jobs into Google Ads?"
- "Offline conversion import check."
- "Upload booked jobs to Google."
- "Will my gclid upload work?"

Send these jobs to another skill:

- UTM spellings and missing sources: `utm-and-click-id-check-local-ads`.
- Google conversion actions and counting: `google-ads-conversion-audit-local-ads`.
- Form events that never reach the CRM: `form-lead-event-audit-local-ads`.
- Booked rate by campaign: `lead-to-booked-by-campaign-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `lead_date`, `source`, `gclid`, `booked_date`. One row per lead. Optional columns: `gbraid`, `wbraid`, `fbclid`, `meta_lead_id`, `utm_source`, `medium`. Meta instant-form leads often carry a lead ID and no `fbclid`, so `meta_lead_id` counts as the Meta ID.
- Export date, passed as `--as-of`.
- Whether the form passes the click ID into a hidden field in the CRM.
- What the CRM's Google and Facebook source values mean. Confirm they mean paid ads only, because many CRMs use the same word for organic search and Business Profile leads.

### Optional

- A screenshot of the existing offline conversion action in Google Ads: source, counting, and window.
- Whether enhanced conversions for leads are set up.
- Date the click ID field was added.

Export route:

1. From the CRM, export leads with the click ID fields, the source, and the booked date.
2. Remove names, emails, and phone numbers.
3. If the CRM has no click ID field, return `needs_data` for the import and route to `utm-and-click-id-check-local-ads`.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the export date and the date range of leads. Say whether the click ID field existed for the whole range.
2. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/click_id_check.py" "<absolute path to your leads CSV>" --as-of 2026-11-16`
3. Read the capture share for Google. Under T11, a source below the paid-lead floor is `needs_data`, and a share under the T11 line is `capture_gap`. Read `unclear_source_rows` too: bare `google` or `facebook` rows without a paid medium are not counted as paid.
4. Read the `google_booked` line: booked leads, then importable, too old, and without an ID. Importable means the lead has a click ID and its date sits within the T14 window. Lead date stands in for click date, so the count is an estimate near the edge.
5. Read the `meta_booked` line. It gives counts only, and it counts a lead as having an ID when `fbclid` or `meta_lead_id` is filled. This pack does not state a day limit for Meta, so route any Meta upload question to the platform's own help pages.
6. If leads without an ID are many, check which entry paths drop the ID: a form on another domain, a booking tool, a phone call, or a page that strips the URL.
7. Check the offline action in Google Ads. An imported action should be a secondary action until it has data, and a primary action only when you want bidding to use it. Never advise the switch yourself, since it changes bidding.
8. Mention enhanced conversions for leads as another route: it sends hashed customer data with the form. Keep that as a possibility for the owner, as the settings and consent rules vary.
9. Fill the decision table. A weak capture share blocks the import plan until it is fixed.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: input is the CSV path and `--as-of` (required), with optional `--us-dates` and `--paid-sources`. A row is paid when its source is clearly an ad source: `google ads`, `adwords`, `google cpc`, `google ppc`, `gads`, `meta`, `meta ads`, `facebook ads`, `instagram ads`, `fb ads`, or `paid social`. A bare `google`, `facebook`, `instagram`, `fb`, or `ig` is paid only when a `medium` or `utm_medium` column says cpc, ppc, paid, or paid social. Without one, it is left out and counted only on an `unclear_source_rows:` line, never also in `not_paid_rows`. Add names with `--paid-sources "google=google ppc"`. Organic, Google Business Profile, referral, and direct rows are left out and counted as `not_paid_rows`. A lead dated after the export date, or booked before the lead, exits with code 2.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Capture share at or above the T11 line, paid leads at or above the T11 floor | `confirmed` as arithmetic | Plan the import |
| `capture_gap` | Capture share under the T11 line | `confirmed` as a capture gap | Fix capture before importing |
| `insufficient_volume` | Paid leads under the T11 floor (T11) | `needs_data` | Widen the window |

| Pattern | Verdict | Next step |
|---|---|---|
| Importable jobs are few against all booked jobs | `likely` the import will teach bidding little | Fix capture first, then recheck |
| Many booked leads are too old (T14) | `confirmed` as lost for upload | Upload sooner after each booking |
| No ID at all in the CRM | `needs_data` | Add a hidden click ID field; `utm-and-click-id-check-local-ads` |
| Offline action is already primary | `possible` bidding risk | Ask the account owner before any change |
| Meta upload question | `needs_data` | Use Meta's help pages, since the pack states no limit |

Do not promise that an import improves results. State only how many jobs can be uploaded and how soon the capture gap can be closed.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Offline conversion import check: [account], export [date]
Click ID field present for: [dates] | Enhanced conversions for leads: [yes / no / needs_data]
Command run: [exact command]

### Capture
| Source | Paid leads | With click ID | Capture share | T11 label |
|---|---|---|---|---|

Google booked: [count] | importable (T14): [count] | too old: [count] | no ID: [count]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing exports or settings and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/click_ids.csv`.

```text
as_of:	2026-11-16
source	paid_leads	with_click_id	capture_share	T11_label
google	45	29	64.4%	capture_gap
meta	36	33	91.7%	ok
google_booked:	15; importable (ID, lead within 90 days, T14) 7; too_old 3; no_id 5
meta_booked:	9; with fbclid or meta_lead_id 9; no_id 0
utm_source_spellings:	google x32, facebook x18, meta x18, Google x8, (direct) x6, (blank) x5
not_paid_rows:	6
read:	Capture share is judged on paid leads only. Lead date stands in for click date in the 90 day count.
```

Google has 45 paid leads and 29 carry a click ID, 64.4%, under the T11 line of 80%, so capture is a gap. Of 15 booked Google leads, 7 could be imported today. Three are too old under T14, and 5 have no ID. Meta captures 91.7%. Recommendation: before planning an import, find out why 16 Google leads lack a click ID, and agree a weekly upload after each booking so jobs do not age out. Both are `approval_needed` changes.

## Common failure modes

- Planning an import with a weak capture share.
- Letting booked jobs age past the upload window.
- Promising better bidding from an import.
- Making an imported action primary without asking.
- Counting the lead date as the exact click date without saying so.

## Route to next

UTM and sources: `utm-and-click-id-check-local-ads`. Google conversions: `google-ads-conversion-audit-local-ads`. Form events: `form-lead-event-audit-local-ads`. Booked rate: `lead-to-booked-by-campaign-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never upload conversions or change a conversion action.
- Never promise that an import improves results.
- Never state a Meta upload limit the pack does not hold.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
