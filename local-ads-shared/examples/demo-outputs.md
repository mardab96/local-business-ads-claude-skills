# Demo outputs

Real output of each helper on the synthetic sample files in `local-ads-shared/examples/data/`. Data is made up. Numbers show how output reads, not what any account should expect. Commands are shown with the sample file names only. Run a helper with the full command form given in each `SKILL.md`.

Skills without a helper (Scale Or Hold Decision, Weekly Local Ads Readout, Call Tracking Audit, Form Lead Event Audit, Google Ads Conversion Audit, Ad to Page Promise Match, Local Landing Page Review, Contact Form Friction Review, Mobile Click to Call Check) carry their worked examples in their own `SKILL.md`.

## Cost Per Booked Job

```text
cost_per_job.py cost_by_channel.csv --extra-cost 1800 --gross-profit-per-job 420

channel	spend	booked_jobs	cost_per_booked_job	share_of_spend	share_of_booked	T01_label	cost_vs_gross_profit	T06_verdict
google_search_nonbrand	9600.00	38	252.63	52.7%	46.3%	ok	60.2%	review
google_search_brand	1400.00	24	58.33	7.7%	29.3%	ok	13.9%	ok
google_pmax	3000.00	9	333.33	16.5%	11.0%	insufficient_volume	n/a	needs_data
meta_lead_form	4200.00	11	381.82	23.1%	13.4%	insufficient_volume	n/a	needs_data
blended_media	18200.00	82	221.95	100.0%	100.0%	ok	52.8%	review
blended_with_extra_cost	20000.00	82	243.90	-	-	ok	58.1%	review
T08_carrier:	carries the blend: google_search_brand (21.6 points). Share of booked jobs beats share of spend by the T08 margin. Report it on its own line.
read:	Cost per booked job uses jobs booked in the CRM or booking system. Platform conversions are not booked jobs.
```

## Cost Per Booked Job, small account mode

```text
cost_per_job.py small_account.csv --window-days 90 --row-days 7 --as-of 2026-11-16 --pool meta_leadform=meta_leadform_a,meta_leadform_b

window:	2026-08-19..2026-11-16 (90 days), rows of 7 days kept when they overlap the window
channel	spend	booked_jobs	cost_per_booked_job	share_of_spend	share_of_booked	T01_label
meta_leadform	6600.00	21	314.29	44.0%	42.9%	pooled
google_search_nonbrand	8400.00	28	300.00	56.0%	57.1%	ok
blended_media	15000.00	49	306.12	100.0%	100.0%	ok
pool:	meta_leadform = meta_leadform_a, meta_leadform_b. A pooled line cannot be split back out (T07).
T08_carrier:	none. No channel's share of booked jobs beats its share of spend by the T08 margin.
read:	Cost per booked job uses jobs booked in the CRM or booking system. Platform conversions are not booked jobs.
```

## Lead To Booked By Campaign

```text
lead_to_booked.py lead_to_booked.csv --as-of 2026-11-16 --spend lead_spend.csv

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

## Lead To Booked By Campaign, one cohort week

```text
lead_to_booked.py lead_to_booked.csv --as-of 2026-11-16 --from 2026-10-26 --to 2026-11-01

maturity:	leads dated after 2026-11-02 are immature (T02, 14 days) and are left out of every rate
lead_window:	only leads dated 2026-10-26 to 2026-11-01 are read
campaign	leads	matured	immature	booked	booked_rate	label
google_search_nonbrand	6	6	0	2	33.3%	insufficient_volume
google_pmax	4	4	0	1	25.0%	insufficient_volume
meta_lead_form	6	6	0	0	0.0%	insufficient_volume
account	16	16	0	3	18.8%	insufficient_volume
read:	Booked rate counts only matured leads. A weak campaign is a review flag, not a stop order.
```

One week holds too few leads to judge a campaign, so every row reads `insufficient_volume`. Use this view to fill the weekly booked column, and use the 90 day pooled line for cost.

## Call Quality By Campaign

```text
call_quality.py call_log.csv

duration_floor_seconds:	60 (T22)
campaign	calls	answered	answered_rate	qualified	qualified_share_of_answered	label
google_search_nonbrand	60	52	86.7%	40	76.9%	ok
google_pmax	40	22	55.0%	20	90.9%	low_answer_rate
google_search_call_assets	35	30	85.7%	9	30.0%	short_calls
google_search_brand	12	11	91.7%	9	81.8%	insufficient_volume
account	147	115	78.2%	78	67.8%	ok
read:	A qualified call is a signal, not a booked job. Check booked jobs by campaign before moving budget.
```

## Ad Platform vs CRM Lead Check

```text
lead_reconcile.py platform_vs_crm.csv

source	platform_reported	crm_leads	ratio	T05_label
google_ads	118	96	1.23	within_band
meta_ads	140	71	1.97	platform_over
google_calls	45	66	0.68	platform_under
read:	Ratio is a triage signal, not truth. Match dates, timezone, conversion definition, and attribution window first (T05).
```

## Service Area Spend Check

```text
service_area.py location_report.csv service_area.csv

class	locations	spend	share_of_spend	clicks	leads	booked_jobs
in_area	5	6900.00	82.1%	2110	112	44
out_of_area	3	1320.00	15.7%	390	12	1
unmapped	1	180.00	2.1%	50	1	0
total	9	8400.00	100.0%
T20_verdict:	area_leak
top_out_of_area:	location	spend	share_of_spend	leads	booked_jobs
	Millbrook	650.00	7.7%	7	1
	Harborview	420.00	5.0%	3	0
	Fairview	250.00	3.0%	2	0
out_of_area_booked_jobs:	1. Check that the in-area list is complete before treating this spend as waste.
read:	A location report shows where clicks came from, not the location setting. Check whether the campaign targets people in the area only (presence) or also people who show interest in it.
```

## Offline Conversion Import Check and UTM and Click ID Check

```text
click_id_check.py click_ids.csv --as-of 2026-11-16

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

## Ad Schedule vs Answer Rate

```text
schedule_answer.py hour_blocks.csv

bucket	spend	share_of_spend	calls	answered	answered_rate	label
06-08	300.00	5.0%	18	6	33.3%	insufficient_volume
08-10	900.00	15.0%	52	44	84.6%	ok
10-12	1000.00	16.7%	55	49	89.1%	ok
12-14	800.00	13.3%	40	33	82.5%	ok
14-16	900.00	15.0%	44	37	84.1%	ok
16-18	850.00	14.2%	41	35	85.4%	ok
18-20	700.00	11.7%	30	14	46.7%	low_answer
20-22	550.00	9.2%	22	6	27.3%	low_answer
spend_in_judged_buckets:	95.0%
low_answer_spend_share:	20.8%
T23_verdict:	schedule_leak
read:	Low answer is a staffing or routing signal. Check call routing and opening hours before cutting ad hours.
```

## Search Term Intent Filter

```text
search_terms.py search_terms.csv --out-of-area springfield --wrong-service commercial --target-cost-per-lead 40 --lag-cleared

search_term	clicks	spend	conversions	class	label
blocked drain	35	300.00	0	none	waste_review
commercial plumbing contractor	18	160.00	0	wrong_service	negative_candidate
plumber springfield	16	130.00	0	out_of_area	negative_candidate
how to fix a leaking tap diy	22	120.00	0	diy	negative_candidate
plumbing jobs near me	14	96.00	0	job_seeker	negative_candidate
free plumber	9	70.00	0	free	negative_candidate
youtube pipe repair	8	50.00	1	diy	review_converting
plumber apprenticeship	7	45.00	0	job_seeker	negative_candidate
plumbing training course	3	20.00	0	job_seeker	monitor
class	terms	spend	share_of_spend
job_seeker	3	161.00	5.7%
diy	2	170.00	6.0%
free	1	70.00	2.5%
wrong_service	1	160.00	5.7%
out_of_area	1	130.00	4.6%
total_spend:	2826.00
negative_candidate_spend:	621.00 (22.0%)
read:	Every negative candidate needs approval. Check the matched keyword and the match type before adding a negative.
```

## Brand vs Non-Brand Split

```text
brand_split.py brand_split.csv

segment	spend	booked_jobs	cost_per_booked_job	share_of_spend	share_of_booked	T01_label
brand	1500.00	31	48.39	10.6%	41.3%	ok
non_brand	12600.00	44	286.36	89.4%	58.7%	ok
blended	14100.00	75	188.00	100.0%	100.0%	ok
T09_verdict:	report_split
T10_verdict:	rests_on_brand
read:	Brand searches come from people who already know the business. Judge new demand on the non_brand line.
```

## Meta Lead Form Quality Check

```text
meta_lead_quality.py meta_forms.csv

maturity:	not checked. Every row must hold only leads at least the booking lag old (T02), or add a lead_date column and --as-of.
form	spend	leads	cost_per_lead	spam_share	reach_rate	booked_jobs	booked_rate	cost_per_booked	label
meta_leadform_more_volume	2400.00	118	20.34	26.3%	47.1%	4	4.6%	600.00	spam_heavy+low_contact+weak_booked_rate
meta_leadform_higher_intent	1900.00	44	43.18	6.8%	80.5%	9	22.0%	211.11	ok
meta_retargeting_form	600.00	20	30.00	0.0%	75.0%	4	20.0%	150.00	insufficient_volume
account	4900.00	182	26.92	18.7%	60.1%	17	11.5%	288.24	ok
T04_base:	10.2% booked rate on valid leads (13 booked of 128), leaving out retargeting and remarketing forms (T04).
T01_note:	cost_per_booked is below the T01 volume floor for meta_leadform_more_volume, meta_leadform_higher_intent, meta_retargeting_form, account. Arithmetic only: do not rank or move budget on it.
read:	Cheap leads that never book are not cheap. Compare forms on cost per booked job once volume allows.
```
