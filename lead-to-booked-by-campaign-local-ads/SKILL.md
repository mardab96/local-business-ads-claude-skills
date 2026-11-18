---
name: lead-to-booked-by-campaign-local-ads
description: Compares which campaigns turn leads into booked jobs, using only leads old enough to have had time to book, with the lead_to_booked.py helper, a campaign comparison floor, and an optional cost per booked job. Use when someone types "which campaign books", "lead to booked rate by campaign", "leads are coming in but nobody books", or "which campaign brings real jobs". Not for cost per job across channels; use cost-per-booked-job-local-ads.
---

# Lead To Booked By Campaign

## Use this skill when

Leads arrive from several campaigns, and the owner wants to know which ones turn into booked jobs. This skill counts only matured leads (T02), so a lead from last week is never counted as lost. It compares campaigns on booked rate under the T03 floor, flags weak ones under T04, and adds cost per booked job when spend is supplied.

Common requests:

- "Which campaign books?"
- "Lead to booked rate by campaign."
- "Leads are coming in but nobody books."
- "Which campaign brings real jobs?"

Send these jobs to another skill:

- Cost per booked job across channels: `cost-per-booked-job-local-ads`.
- Platform leads versus CRM leads: `ad-platform-vs-crm-lead-check-local-ads`.
- Meta instant forms in particular: `meta-lead-form-quality-check-local-ads`.
- Calls that never get answered: `call-quality-by-campaign-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `campaign`, `lead_date`, `booked_date`. One row per lead. Leave `booked_date` blank when the lead has not booked.
- Export date, passed as `--as-of`.
- Booking lag for this business, in days (T02). Default is 14. A roofer or an implant clinic may need 30 or more. A drain clearance may need 3.

### Optional

- A spend file with `campaign,spend` covering only leads on or before the maturity date the helper prints.
- An `existing_patient` column (or `exclude`), yes for an existing-patient or repeat row. Those rows are left out of every figure, and an `excluded:` line counts them. Use it for a call-tracker export, where only new-patient calls are leads. If those rows cannot be separated, the booked rate is a floor: tag it `hypothesis` and do not report `weak_booked_rate` as a finding.
- Your definition of a booked job.

Export route:

1. From the CRM or booking system, export one row per lead with the created date, the source or campaign, and the booked date.
2. Remove names, emails, and phone numbers before pasting.
3. If a campaign is missing on some leads, leave it blank. Blank reads as `unattributed` in the helper.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the export date, the lag you chose, and the booked-job definition. State why the lag fits the service.
2. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/lead_to_booked.py" "<absolute path to your CRM leads CSV>" --as-of 2026-11-16 --spend "<absolute path to your spend CSV>"`
   Drop `--spend` when no spend file exists. Add `--lag-days <n>` for a lag other than 14.
3. Read the `maturity:` line first. Leads after that date are immature and are left out of every rate.
4. Read each campaign's matured leads and booked rate. A campaign under the T03 floor is `insufficient_volume` and returns `needs_data`.
5. Read the `T04_base:` line. Its base rate leaves out the `unattributed` row, which is not a campaign. A campaign whose booked rate is at most half the base rate (T04) is `weak_booked_rate`. That is a review flag, not a stop order. Every lead still counts in the `account` row.
6. When several small campaigns of the same platform and intent each fail T03, pool them with `--pool name=a,b` (T07). Never pool brand with non-brand or Google with Meta.
7. With a spend file, read cost per matured lead and cost per booked job. If the spend covers leads younger than the maturity date, the cost columns are overstated. Say so. When the helper prints a `T01_note:` line, the cost per booked job for those rows rests on fewer booked jobs than the T01 floor. Show it as plain arithmetic and do not rank campaigns on it.
8. Read the `unattributed` row. Leads with no campaign cannot be compared, so route them to `utm-and-click-id-check-local-ads`. That row never gets `weak_booked_rate`, because it is not a campaign to cut. Below the T03 floor it is `insufficient_volume`.
9. Fill the decision table. Keep reasons a weak campaign is weak as `hypothesis`.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: inputs are the CSV path, `--as-of` (required), `--from` and `--to` (first and last lead date of one cohort, both days count, printing a `lead_window:` line), `--lag-days`, `--spend`, `--pool` (repeatable), `--us-dates`, `--decimal-comma`. An optional `existing_patient` or `exclude` column drops rows marked yes and prints an `excluded:` line before the table. A booked date before the lead date, or a lead dated after the export date, exits with code 2. US dates need `--us-dates`. Output columns are `campaign`, `leads`, `matured`, `immature`, `booked`, `booked_rate`, optional `spend`, `cost_per_matured_lead`, `cost_per_booked`, and `label`, with an `account` row and, when an `unattributed` row exists, a `T04_base:` line.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `ok` | Meets T03 and is not weak | `confirmed` as arithmetic | Compare with cost per booked job |
| `weak_booked_rate` | Booked rate at most half the base rate (T04) | `likely` quality problem | Check lead source, form, and follow-up speed |
| `insufficient_volume` | Below the T03 floor | `needs_data` | Pool under T07 or wait |
| `unattributed` | Row for leads with no campaign, at or above the T03 floor | `needs_data`, not a campaign verdict | Never gets a T04 label. Route to `utm-and-click-id-check-local-ads` |
| `pooled` | Campaigns summed under T07 | `confirmed` as arithmetic | Report as one line |

| Pattern | Verdict | Next step |
|---|---|---|
| Lead dates younger than the lag | `needs_data` for those leads | Wait, or exclude them |
| Weak campaign is a Meta instant form | `likely` | `meta-lead-form-quality-check-local-ads` |
| Many leads with no campaign | `needs_data` | `utm-and-click-id-check-local-ads` |
| Booked rate good, cost per booked job high | `possible` cost problem | `cost-per-booked-job-local-ads` |
| Question moves to spending more | `hold` | `scale-or-hold-decision-local-ads` |

Industry notes. A booked rate means little if nobody follows up fast, so ask how quickly leads get a first call. Clinics and home services often book within days. Real estate leads may book a viewing in weeks, so state a longer lag. A law firm should treat a held consultation as the booked event. Intake can take days of back and forth, so state a longer lag and say which date you used.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Lead to booked: [account], [export date], lag [days] (T02)
Booked job means: [definition] | Unattributed leads: [count]
Command run: [exact command]

### Per campaign
| Campaign | Leads | Matured | Immature | Booked | Booked rate | Label |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing exports and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/lead_to_booked.csv`, with made-up spend.

```text
maturity:	leads dated after 2026-11-02 are immature (T02, 14 days) and are left out of every rate
campaign	leads	matured	immature	booked	booked_rate	spend	cost_per_matured_lead	cost_per_booked	label
google_search_nonbrand	70	59	11	24	40.7%	5200.00	88.14	216.67	ok
google_pmax	40	35	5	11	31.4%	1800.00	51.43	163.64	ok
meta_lead_form	70	59	11	6	10.2%	3400.00	57.63	566.67	weak_booked_rate
unattributed	8	8	0	0	0.0%	n/a	n/a	n/a	insufficient_volume
account	188	161	27	41	25.5%	10400.00	64.60	253.66	ok
T04_base:	26.8% booked rate on matured leads (41 booked of 153), leaving out the unattributed row (T04).
spend_note:	spend must cover only leads dated on or before 2026-11-02, or the cost columns overstate cost
T01_note:	cost_per_booked is below the T01 volume floor for google_pmax, meta_lead_form. Arithmetic only: do not rank or move budget on it.
read:	Booked rate counts only matured leads. A weak campaign is a review flag, not a stop order.
```

Meta lead form booked 6 of 59 matured leads, 10.2%. Base rate is 26.8%, which leaves out the eight unattributed leads, so Meta sits at 0.38 of it, under the T04 line of half. That is the finding: the booked rate, which rests on matured leads that meet T03. Its cost per booked job of 566.67 rests on 6 booked jobs, under the T01 floor, so it is arithmetic only and is not compared with the other campaigns. Both Google campaigns are `ok`. Eight leads have no campaign, and 27 leads are too young to judge. Recommendation: review the Meta form and the follow-up speed on those leads before any budget change.

## Common failure modes

- Counting leads younger than the booking lag as lost.
- Comparing campaigns below the T03 matured-lead floor.
- Pairing a spend total that includes immature leads with matured lead counts.
- Treating a weak campaign as proof the platform is bad, before checking follow-up.
- Dropping unattributed leads without saying how many there were.

## Route to next

Cost across channels: `cost-per-booked-job-local-ads`. Platform versus CRM: `ad-platform-vs-crm-lead-check-local-ads`. Meta forms: `meta-lead-form-quality-check-local-ads`. Missing source: `utm-and-click-id-check-local-ads`. Budget decision: `scale-or-hold-decision-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never count an immature lead as a loss.
- Never present a weak campaign as a stop order.
- Never compare campaigns below the T03 floor.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
