---
name: search-term-intent-filter-local-ads
description: Sorts Google Ads search terms for a local business into job seekers, do-it-yourself, free, wrong-service and out-of-area searches, and flags wasteful or converting terms, with the search_terms.py helper and the T18 and T19 thresholds. Use when someone types "clean up my search terms", "which search terms to negative", "search term intent filter", or "job seekers in my search terms". Not for brand reporting; use brand-vs-non-brand-split-local-ads.
---

# Search Term Intent Filter

## Use this skill when

A local business runs Google Search ads and the search terms report shows queries that will never become customers: people looking for a job, a how-to video, a free service, a service the business does not sell, or a town it does not serve. This skill tags those terms, finds waste, and lists negative keyword candidates for approval. A term that converted is never recommended for a negative without a human look.

Common requests:

- "Clean up my search terms."
- "Which search terms should be negatives?"
- "Search term intent filter."
- "Job seekers in my search terms."

Send these jobs to another skill:

- Brand versus non-brand reporting: `brand-vs-non-brand-split-local-ads`.
- Spend by place: `service-area-spend-check-local-ads`.
- A page that does not match intent: `ad-to-page-promise-match-local-ads`.
- Calls from junk intent: `call-quality-by-campaign-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01), except a junk term under its click floor, which stays `monitor` (T19).

### Required

- CSV with columns `search_term`, `clicks`, `spend`, `conversions`, from the Google Ads search terms report.
- Date range, and whether the conversion lag has passed. It has passed when the range ended at least the T18 lag ago.
- Services the business sells and the places it serves.

### Optional

- Words for services you do not sell, passed as `--wrong-service`.
- Places you do not serve, passed as `--out-of-area`.
- A target cost per lead, passed as `--target-cost-per-lead`, to switch on the waste check.
- Match type and keyword for each term.

Export route:

1. In Google Ads, open Insights and reports, then Search terms, and export the date range with clicks, cost, and conversions.
2. Write the list of services you do not sell and places you do not serve.
3. Decide a target cost per lead with the owner.

Build the helper CSV from the raw exports you were given. Show the CSV to the owner and ask for a yes before you run the helper, unless `client_profile.md` has a dated column mapping and the export headers match it. Then say which mapping you used and run the helper.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range and the campaign. Check that the range ended long enough ago for conversions to show (T18). For a Performance Max campaign, check in the current Google Ads screens whether a search terms or search categories report exists for it. If one exists and you exported it, use it. If none is available, return `needs_data` for that campaign and do not infer terms.
2. Write the wrong-service words and the out-of-area places in advance. A free estimate, quote, inspection, consultation, exam, checkup, x-ray, or second opinion is an offer a local business makes, so those terms, and phrases like "free in home estimate" or "free new patient checkup", are not tagged as free searches. "Free standing" is a product word, not a free search. Job-seeker tags need a job phrase such as "now hiring", "jobs near me", "careers at" or "training course", or a term that ends in "jobs" or "careers". Bare words like "salary", "school", "training" and "career" are not tagged, so "employment lawyer", "pain free dentist", "botox training" and "school bus accident lawyer" are left alone. A search for how to choose or hire a provider, such as "how to choose a dentist" or "best plumber near me", is buyer research, so it is not tagged as do-it-yourself. A bare "reddit" is not tagged either, since people read it before they buy. A coupon or promo code term is tagged `deal_seeker`: it is a price signal, never a negative candidate.
3. Run the helper:
   `python3 "<skill-dir>/../local-ads-shared/scripts/search_terms.py" "<absolute path to your search terms CSV>" --out-of-area springfield --wrong-service commercial --target-cost-per-lead 40 --lag-cleared`
   Drop `--lag-cleared` if the lag has not passed. Waste check is then `needs_data`.
4. Read each tagged term. A tagged term with zero conversions and at least the T19 click count is `negative_candidate`. With fewer clicks it is `monitor`. A tagged term that converted is `review_converting`.
5. Read untagged terms. An untagged term with enough clicks, no conversions, and spend of at least twice the target cost per lead is `waste_review` under T18. It may be a good term that needs time or a better page.
6. Read the class table and `negative_candidate_spend`. That share of spend is the upper bound of what negatives could save, not a forecast.
7. Check the matched keyword and match type for each candidate. A broad match keyword may be the root cause. A negative added at the wrong level can block good traffic.
8. For `review_converting`, ask what the conversion was. A converting job seeker or DIY query may be a mislabelled phone call. Do not exclude it blindly. A "how to" term can also come from someone who reads the answer and then calls a professional, so check its conversions before you approve a negative for it.
9. List negatives as a proposal: the term, the match type, and the level. Every addition is `approval_needed`.
10. Fill the decision table.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

Script contract: input is the CSV path, with optional `--wrong-service`, `--out-of-area`, `--target-cost-per-lead`, `--lag-cleared`. Built-in lists tag job seekers, do-it-yourself searches, free searches, and deal seekers. A `deal_seeker` term always gets `monitor`. Output has a term table, a class table, `total_spend:`, `negative_candidate_spend:`, and `read:`.

| Label | Meaning | Verdict | Next step |
|---|---|---|---|
| `negative_candidate` | Tagged term, no conversions, at least the T19 click count | `likely` junk intent | Propose a negative for approval |
| `monitor` | Tagged term with too few clicks | `monitor` | Recheck next period |
| `review_converting` | Tagged term that converted | `possible` mislabelled conversion | Check what converted |
| `waste_review` | Untagged term meeting T18, lag cleared | `possible` waste | Check the match type, the page, and the offer |
| `needs_data` | Waste check without a cleared lag or a target | `needs_data` | Supply the missing input |
| `none` class, no waste | Normal term | no finding | None |

| Pattern | Verdict | Next step |
|---|---|---|
| Many job-seeker terms | `likely` broad match or no negatives | Propose negatives for approval |
| Wrong-service terms | `likely` | Propose negatives and a tighter match type |
| Out-of-area terms | `likely` | `service-area-spend-check-local-ads` |
| Converting term tagged junk | `possible` | Look at the call or form before any negative |
| Terms with brand words | `possible` | `brand-vs-non-brand-split-local-ads` |

Industry notes. A plumber should keep emergency and repair terms but cut training course, apprenticeship, and diy terms. A clinic should check terms that name an insurer it does not accept, and should keep free exam, checkup, and second opinion terms when it offers them. Real estate teams should separate renters from buyers. A law firm should list the practice areas it does not take as wrong-service words, and keep "free consultation" terms, since that is the firm's own offer. A coupon search from a price shopper can still call, so read it with the price page before acting.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Search term intent: [account], [campaign], [dates]
Wrong-service words: [list] | Out-of-area places: [list] | Target cost per lead: [value] | Lag cleared: [yes / no]
Command run: [exact command]

### Terms
| Term | Clicks | Spend | Conversions | Class | Label |
|---|---|---|---|---|---|

Negative candidate spend: [value and share of spend]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Proposed negatives (approval needed)
| Term | Match type | Level | Reason |
|---|---|---|---|

### Data gaps
[missing inputs and the verdict each would firm up]
```

## Practical example

Illustrative only: numbers come from the synthetic sample `../local-ads-shared/examples/data/search_terms.csv`, with a made-up target cost per lead of 40.

```text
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

Of 2826.00 spent, 621.00, 22.0%, sits on negative candidates. That is an upper bound, not a saving. `blocked drain` has 35 clicks, 300.00 spend, and no conversions, over the T18 test, so it is `waste_review`. It looks like a real service term, so check the page and the match type before adding a negative. `youtube pipe repair` converted once, so it is `review_converting`: look at that conversion first. `plumbing training course` has 3 clicks and stays on `monitor`. Recommendation: propose the six `negative_candidate` terms for approval, and review `blocked drain` with the account owner.

## Common failure modes

- Adding a negative for a term that converted.
- Tagging free estimate searches as free-seekers.
- Applying the waste check before the lag has cleared.
- Adding a broad negative that blocks good terms.
- Treating the candidate spend as a saving.

## Route to next

Brand split: `brand-vs-non-brand-split-local-ads`. Area spend: `service-area-spend-check-local-ads`. Page match: `ad-to-page-promise-match-local-ads`. Calls: `call-quality-by-campaign-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never add a negative keyword; propose it for approval.
- Never recommend a negative for a term that converted without a human look.
- Never state the candidate spend as a forecast saving.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
