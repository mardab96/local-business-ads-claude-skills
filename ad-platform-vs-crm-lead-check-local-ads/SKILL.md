---
name: ad-platform-vs-crm-lead-check-local-ads
description: Compares the leads Google Ads and Meta Ads report with the leads the CRM actually holds, source by source, with the lead_reconcile.py helper and the T05 ratio band, and lists what to match before trusting any gap. Use when someone types "Google says more leads than my CRM", "platform leads do not match CRM", "reconcile ads with CRM leads", or "Meta leads versus CRM count". Not for fixing the form tag; use form-lead-event-audit-local-ads.
---

# Ad Platform vs CRM Lead Check

## Use this skill when

Google Ads or Meta Ads reports one number of leads, and the CRM or booking system holds another. This skill compares the two counts per source and applies the T05 band. Treat the ratio as a triage signal, not a measure of truth. A gap means "look closer", and the skill lists what to match first.

Common requests:

- "Google says more leads than my CRM."
- "Platform leads do not match CRM."
- "Reconcile ads with CRM leads."
- "Meta leads versus CRM count."

Send these jobs to another skill:

- A form tag that fires wrongly: `form-lead-event-audit-local-ads`.
- A call tracking count that looks wrong: `call-tracking-audit-local-ads`.
- Google conversion actions and counting: `google-ads-conversion-audit-local-ads`.
- Cost per booked job: `cost-per-booked-job-local-ads`.
- Leads have no source in the CRM: `utm-and-click-id-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `source`, `platform_reported`, `crm_leads`. One row per source, such as `google_ads`, `meta_ads`, `google_calls`.
- Same date range and time zone for both counts.
- Conversion definition on each side: which actions the platform counts as a lead, and which CRM records count.
- With no lead CRM, `crm_leads` is the calls the call tracker logged per source, or the rows in the Meta lead download minus spam. Say which one you used, since neither is a CRM record.

### Optional

- Attribution window on each platform.
- Whether the CRM de-duplicates repeat enquirers.
- Whether spam and test leads are removed from the CRM count.

Export route:

1. In Google Ads, export conversions by action for the dates, noting the conversion count setting (T27).
2. In Meta Ads Manager, export leads for the dates, noting the attribution setting.
3. From the CRM, count leads by source for the same dates and time zone.
4. Build the CSV with one row per source.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range, time zone, and conversion definition on each side. If they differ, stop with `needs_data`.
2. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/lead_reconcile.py" "<absolute path to your CSV>"`
3. Read each row's ratio, platform count divided by CRM count. Under T05, above 1.25 is `platform_over`, and below 0.75 is `platform_under`. A source with fewer CRM leads than the T03 floor is labelled `insufficient_volume`. Its ratio is printed as arithmetic only, so do not escalate it.
4. For `platform_over`, check the usual causes in order: the platform counts calls and forms together, a lead action is set to Every instead of One (T27), duplicates are not removed in the CRM, spam is removed in the CRM, view-through or a long attribution window is on, and the form tag fires twice.
5. For `platform_under`, check: the CRM counts leads from other sources under this one, calls are tracked in a tool the platform does not see, the minimum call length hides short calls, and consent settings drop events. For a clinic, Meta restricts some health-related custom events and conversions, so check Events Manager for restrictions before you trust the ratio.
6. A row with zero CRM leads prints `needs_data`. Check that the source join exists before reading anything into it. For `insufficient_volume`, widen the date range and run again before reading anything into the ratio.
7. Do not average the sources together. Report each source on its own line.
8. Route the likely cause to the skill that can confirm it. Keep every cause as `hypothesis` until a screenshot or export confirms it.
9. Fill the decision table.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: input is one CSV path with columns `source`, `platform_reported`, `crm_leads`, and optional `--decimal-comma`. Counts may be fractional, as Google Ads conversions often are under data-driven attribution; a file that writes them with a comma needs the flag. Several rows per source are summed. Output columns are `source`, `platform_reported`, `crm_leads`, `ratio`, and `T05_label`. A zero CRM count prints `n/a`. A CRM count under the T03 floor prints the ratio with the label `insufficient_volume`.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `within_band` | Ratio inside the T05 band | `monitor` | Recheck monthly |
| `platform_over` | Platform reports more than the CRM holds | `likely` double counting or missing CRM leads | Check counting setting, duplicates, tag |
| `platform_under` | Platform reports fewer than the CRM holds | `possible` missing events or source mix-up | Check call tracking and consent |
| `needs_data` | CRM count is zero or missing | `needs_data` | Fix the source join first |
| `insufficient_volume` | CRM count is under the T03 floor | `needs_data`, arithmetic only | Widen the window, then rerun |

| Pattern | Verdict | Next step |
|---|---|---|
| Google over by a wide margin on a lead action | `likely` the action counts Every (T27) | `google-ads-conversion-audit-local-ads` |
| Form events and CRM leads differ the same way | `possible` | `form-lead-event-audit-local-ads` |
| Calls differ and a tracking tool exists | `possible` | `call-tracking-audit-local-ads` |
| CRM sources are blank | `needs_data` | `utm-and-click-id-check-local-ads` |
| Gap closes after matching dates and definitions | `monitor` | Record the settings used |

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Platform vs CRM leads: [account], [dates], [time zone]
Definitions: platform [actions counted] | CRM [records counted]
Command run: [exact command]

### Per source
| Source | Platform | CRM | Ratio | T05 label |
|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing settings and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/platform_vs_crm.csv`.

```text
source	platform_reported	crm_leads	ratio	T05_label
google_ads	118	96	1.23	within_band
meta_ads	140	71	1.97	platform_over
google_calls	45	66	0.68	platform_under
read:	Ratio is a triage signal, not truth. Match dates, timezone, conversion definition, and attribution window first (T05).
```

Google Ads reports 118 leads against 96 in the CRM, a ratio of 1.23, inside the T05 band, so it is `within_band`, close to the edge. Meta reports 140 against 71, a ratio of 1.97, so it is `platform_over`. Meta instant forms often include spam and duplicates that the CRM removes, so check those first. Google calls report 45 against 66, a ratio of 0.68, so it is `platform_under`. Check whether a call tracking tool records calls that Google does not count. Recommendation: do not trust Meta's cost per lead until the 1.97 gap is explained.

## Common failure modes

- Comparing counts from different date ranges or time zones.
- Treating the ratio as truth rather than a trigger.
- Blaming the platform before checking duplicates and spam removal.
- Averaging sources together.
- Skipping the conversion count setting.

## Route to next

Form tag: `form-lead-event-audit-local-ads`. Call tracking: `call-tracking-audit-local-ads`. Google conversion setup: `google-ads-conversion-audit-local-ads`. Missing source: `utm-and-click-id-check-local-ads`. Cost: `cost-per-booked-job-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never treat the ratio as proof of fraud or of a broken tag.
- Never compare counts with different dates or definitions.
- Never average sources together.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
