---
name: utm-and-click-id-check-local-ads
description: Checks whether paid leads reach the CRM with a usable source, UTM value, and click ID, listing every spelling of the UTM source and the capture share per platform, with the click_id_check.py helper and the T11 threshold. Use when someone types "are we capturing gclid", "UTM and click ID check", "leads have no source in the CRM", or "UTM tags are messy". Not for planning a Google upload; use offline-conversion-import-check-local-ads.
---

# UTM and Click ID Check

## Use this skill when

Leads reach the CRM with a blank source, with inconsistent UTM spellings, or without the click ID the platform uses to match a lead to an ad. Reports then split one source into several names, and booked jobs cannot be traced. This skill reads a lead export and shows the capture share and every spelling of the UTM source.

Common requests:

- "Are we capturing the click ID?"
- "UTM and click ID check."
- "Leads have no source in the CRM."
- "Our UTM tags are messy."

Send these jobs to another skill:

- Planning an upload of booked jobs: `offline-conversion-import-check-local-ads`.
- Form events that do not match the CRM: `form-lead-event-audit-local-ads`.
- Platform and CRM counts: `ad-platform-vs-crm-lead-check-local-ads`.
- Cost by channel once the source is clean: `cost-per-booked-job-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `lead_date`, `source`, `gclid`, `booked_date`, and `fbclid`, `meta_lead_id`, `utm_source`, and `medium` columns if they exist. Meta instant-form leads often carry a lead ID and no `fbclid`, so `meta_lead_id` counts as the Meta ID.
- Export date, passed as `--as-of`.
- Naming rule your team intended, such as lowercase `google`, `meta`, and `bing`.
- What the CRM's Google and Facebook source values mean. Confirm they mean paid ads only. Many CRMs write the same word for organic search, Business Profile, and ads.

### Optional

- Screenshots of the final URL suffix in Google Ads and the URL parameters in Meta.
- CRM field mapping for source and UTM.

Export route:

1. From the CRM, export leads with source, UTM source, click ID fields, and dates.
2. Remove names, emails, and phone numbers.
3. Paste the URL parameter text used in each platform.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the export date, the range, and the naming rule intended.
2. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/click_id_check.py" "<absolute path to your leads CSV>" --as-of 2026-11-16`
3. Read the `utm_source_spellings:` line. Each spelling is a separate group in many reports. Case differences such as Google and google, or facebook and meta for the same platform, split one source in two.
4. Read the capture share per platform. Under T11, a source below the paid-lead floor is `needs_data`, and a share under the T11 line is `capture_gap`.
5. Read `not_paid_rows`, `unclear_source_rows`, and `blank_source_rows`. Those rows are left out of the share. If `unclear_source_rows` is above zero, ask which source values are ads, then rerun with a `medium` column or `--paid-sources`. If `blank_source_rows` is above zero, read it as `needs_data`: a blank source is neither paid nor organic, so ask the owner where those leads came from. Never fold them into `not_paid_rows`.
6. Check the URL parameters you pasted. Google Ads auto-tagging adds the click ID by itself. If it is off, the click ID never appears. A page that redirects without keeping parameters drops it.
7. Check entry paths. Forms on another domain, booking tools, and phone calls often lose the ID or the UTM.
8. Recommend one naming rule, in lowercase, and list the rows that break it. Recommend it for approval, not as an edit.
9. Fill the decision table. A blank source is `needs_data` for any per-channel finding.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: input is the CSV path and `--as-of`, optional `--us-dates` and `--paid-sources`. A row is paid when its source is clearly an ad source: `google ads`, `adwords`, `google cpc`, `google ppc`, `gads`, `meta`, `meta ads`, `facebook ads`, `instagram ads`, `fb ads`, or `paid social`. A bare `google`, `facebook`, `instagram`, `fb`, or `ig` is paid only when a `medium` or `utm_medium` column says cpc, ppc, paid, or paid social. Without one, it is left out and counted only on an `unclear_source_rows:` line, never also in `not_paid_rows`. A blank source is counted on its own `blank_source_rows:` line, not as paid and not in `not_paid_rows`. Add names with `--paid-sources "google=google ppc"`. Organic, Google Business Profile, referral, and direct rows are left out and counted in `not_paid_rows`. A lead after the export date exits with code 2.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Capture at or above the T11 line, paid leads at or above the T11 floor | `confirmed` as arithmetic | Keep the naming rule |
| `capture_gap` | Capture under the T11 line | `confirmed` | Find the entry paths that drop the ID |
| `insufficient_volume` | Paid leads under the T11 floor | `needs_data` | Widen the window |

| Pattern | Verdict | Next step |
|---|---|---|
| Several spellings for one platform | `confirmed` as a naming problem | Propose one lowercase rule for approval |
| Blank UTM source with a click ID present | `possible` UTM stripped, auto-tagging works | Check the final URL suffix |
| Click ID blank on every Google lead | `likely` auto-tagging off or parameters dropped | Check the setting with the account owner |
| Many leads blank in both fields | `needs_data` for per-channel work | `form-lead-event-audit-local-ads` |
| Capture is fine but booked jobs lack IDs | `possible` the booked step lost the link | `offline-conversion-import-check-local-ads` |

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## UTM and click ID check: [account], export [date]
Naming rule intended: [value] | Auto-tagging: [on / off / needs_data]
Command run: [exact command]

### Capture
| Source | Paid leads | With click ID | Capture share | T11 label |
|---|---|---|---|---|

utm_source spellings: [list]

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

UTM source appears as `google` 32 times and `Google` 8 times, and as both `facebook` and `meta` 18 times each. Five rows are blank. A grouped report would show two Meta-like groups and two Google-like groups. Google click ID capture is 64.4%, under the T11 line of 80%, while Meta is 91.7%. Recommendation: propose one lowercase rule with `meta` as the only Meta value, and check the Google final URL suffix and the entry paths that drop the ID. Both are `approval_needed`.

## Common failure modes

- Reporting by UTM source when the spellings differ.
- Treating a blank source as organic.
- Assuming auto-tagging is on without a screenshot.
- Counting non-paid rows in the capture share.
- Renaming sources in the CRM without a mapping.

## Route to next

Upload planning: `offline-conversion-import-check-local-ads`. Form events: `form-lead-event-audit-local-ads`. Platform versus CRM: `ad-platform-vs-crm-lead-check-local-ads`. Cost: `cost-per-booked-job-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never rewrite sources or UTM values in the CRM.
- Never treat a blank source as organic or as paid. Report it on its own line as `needs_data`.
- Never state that auto-tagging is on without a screenshot or text.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
