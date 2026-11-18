---
name: brand-vs-non-brand-split-local-ads
description: Splits a local business's Google Ads results into brand searches and non-brand searches, showing cost per booked job for each and flagging when brand searches carry the blended result, with the brand_split.py helper and the T09 and T10 thresholds. Use when someone types "brand versus non-brand results", "is brand carrying my results", "split brand and non-brand", or "brand search inflating my numbers". Not for search term cleanup; use search-term-intent-filter-local-ads.
---

# Brand vs Non-Brand Split

## Use this skill when

A local business has brand campaigns, where people search its name, and non-brand campaigns, where people search for a service. Brand is cheap and books well, because those people already know the business. A blended cost per booked job hides what the non-brand campaigns cost. This skill splits the two and says when the blend rests on brand.

Common requests:

- "Brand versus non-brand results."
- "Is brand carrying my results?"
- "Split brand and non-brand."
- "Brand search is inflating my numbers."

Send these jobs to another skill:

- Search term cleanup: `search-term-intent-filter-local-ads`.
- Cost across all channels: `cost-per-booked-job-local-ads`.
- A budget decision: `scale-or-hold-decision-local-ads`.
- Campaign booked rates: `lead-to-booked-by-campaign-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- CSV with columns `segment`, `spend`, `booked_jobs`. Segment is `brand` or `non_brand`. Booked jobs come from the CRM.
- Date range and the rule used to tell brand from non-brand, such as campaign names or a search term match on the business name.
- Your definition of a booked job.

### Optional

- Brand impression share, if you can screenshot it.
- Whether a competitor bids on the brand name.
- Whether brand campaigns also run on Meta, such as retargeting.

Export route:

1. In Google Ads, export spend by campaign for the date range. Mark each campaign as brand or non-brand.
2. From the CRM, count booked jobs by campaign source for the same dates.
3. Sum into two rows. If brand and non-brand share a campaign, use the search terms report to split spend first.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range, the booked-job definition, and the rule that sorts brand from non-brand.
2. Check that the CRM source and the campaign mapping agree. If many booked jobs have no source, route to `utm-and-click-id-check-local-ads`.
3. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/brand_split.py" "<absolute path to your brand split CSV>"`
4. Read the cost per booked job for each segment and the blend, with each volume label under T01. A segment under T01 returns `needs_data` for any ranking, and you can use T07 to widen the window.
5. Read the brand share of booked jobs. At or above the T09 share, report the split every time.
6. Read T10. When the blend rests on brand, say so in one sentence. Brand holding half the booked jobs is one test. A non-brand cost far above the blend is the other.
7. Check demand. Brand searches count people already looking for you. A low cost per booked job on brand does not mean extra spend adds jobs.
8. Check brand protection separately. If a competitor bids on your name, a brand campaign may be defensive, and that is a business choice.
9. Fill the decision table. Judge new demand on the non-brand line.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: one input, the CSV path, with the optional flag `--decimal-comma`. This helper has no date or window flags, so give it a file that already covers the window you want. Segment names `brand`, `non-brand`, and `nonbrand` parse. Output is a segment table, `T09_verdict:`, `T10_verdict:`, and `read:`.

| Verdict line | Meaning | Verdict | Next step |
|---|---|---|---|
| `T09_verdict: report_split` | Brand holds at least the T09 share of booked jobs | `confirmed` | Report both lines every time |
| `T09_verdict: blended_ok` | Brand share is under the T09 share | `monitor` | Blend is usable with a note |
| `T10_verdict: rests_on_brand` | Blend leans on brand under T10 | `likely` blend hides non-brand cost | Judge non-brand on its own |
| `T10_verdict: not_resting_on_brand` | No T10 sign | `monitor` | None |
| `needs_data` on either verdict | Blended jobs, or the non-brand line for the cost test, sit below T01 | `needs_data` | Use T07 or wait |

| Pattern | Verdict | Next step |
|---|---|---|
| Brand cost per booked job far below non-brand | `confirmed` as arithmetic | Do not scale on the blend |
| Blend good, non-brand weak | `likely` | `scale-or-hold-decision-local-ads` |
| Brand share rising while spend is flat | `possible` brand demand growth | Check other channels' effect |
| Brand and non-brand in one campaign | `needs_data` | Split spend from the search terms report |

Brand results are not proof of added demand. Never recommend more brand spend on cost alone.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Brand vs non-brand: [account], [dates]
Brand rule: [campaign names or term match] | Booked job means: [definition]
Command run: [exact command]

### Segments
| Segment | Spend | Booked jobs | Cost per booked job | Share of spend | Share of booked | T01 label |
|---|---|---|---|---|---|---|

T09 verdict: [value] | T10 verdict: [value]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/brand_split.csv`.

```text
segment	spend	booked_jobs	cost_per_booked_job	share_of_spend	share_of_booked	T01_label
brand	1500.00	31	48.39	10.6%	41.3%	ok
non_brand	12600.00	44	286.36	89.4%	58.7%	ok
blended	14100.00	75	188.00	100.0%	100.0%	ok
T09_verdict:	report_split
T10_verdict:	rests_on_brand
read:	Brand searches come from people who already know the business. Judge new demand on the non_brand line.
```

Brand spent 1500.00 for 31 booked jobs, 48.39 each, and holds 41.3% of booked jobs, over the T09 line of 40%, so the split is reported. Non-brand costs 286.36, which is 1.52 times the blended 188.00, over the T10 line of 1.5 times, so the blend rests on brand. Both segments clear T01. Recommendation: report non-brand on its own line in every readout, and send the budget question to `scale-or-hold-decision-local-ads` with the non-brand number, not the blend.

## Common failure modes

- Quoting the blended cost while brand carries the result.
- Reading a cheap brand line as proof that more brand spend adds jobs.
- Sorting campaigns into brand or non-brand by gut feel.
- Ranking a segment below the volume floor.
- Mixing brand and non-brand inside one campaign without splitting spend.

## Route to next

Search terms: `search-term-intent-filter-local-ads`. Cost: `cost-per-booked-job-local-ads`. Budget: `scale-or-hold-decision-local-ads`. Booked rate: `lead-to-booked-by-campaign-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never recommend more brand spend because its cost is low.
- Never judge new demand from the brand line.
- Never rank a segment below the volume floor.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
