---
name: ad-to-page-promise-match-local-ads
description: Compares what a Google or Meta ad promises with what the landing page says, line by line, covering service, area, price, offer, availability, credentials and the next step, and marks each promise as matched, partial, missing or contradicted. Use when someone types "does the page match the ad", "ad to page promise match", "ad says one thing page says another", or "landing page does not match my offer". Not for a full page review; use local-landing-page-review-local-ads.
---

# Ad to Page Promise Match

## Use this skill when

A local business runs ads that promise something, such as same-day service, a free estimate, or a price, and the landing page may not say it. A visitor who cannot find the promise leaves. This skill lists every promise in the ad text and checks the page for the same promise. It works from pasted ad text and page text.

Common requests:

- "Does the page match the ad?"
- "Ad to page promise match."
- "The ad says one thing, the page says another."
- "My landing page does not match my offer."

Send these jobs to another skill:

- A whole page review: `local-landing-page-review-local-ads`.
- A form that is too long: `contact-form-friction-review-local-ads`.
- A phone button problem: `mobile-click-to-call-check-local-ads`.
- Poor search queries behind the ad: `search-term-intent-filter-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- Ad text: headlines, descriptions, and any extensions for Google, or primary text, headline, and description for Meta. State the keyword or audience the ad targets.
- Landing page text from the first screen down to the footer, pasted as plain text, or a screenshot of the page on a phone.
- Final URL the ad opens.

### Optional

- Offer terms and the real price list.
- Service area as the business defines it.
- Opening hours and emergency availability.

Export route:

1. In Google Ads, copy the ad headlines and descriptions. In Meta Ads Manager, copy the ad text and headline.
2. Open the final URL on a phone. Screenshot the first screen, then paste the rest of the text.
3. Paste the offer terms.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the ad, the keyword or audience, and the final URL. If the final URL differs from the page text pasted, stop with `needs_data`.
2. List every promise in the ad as one line: service, area, price, offer, speed, availability, credential, and call to action.
3. Find each promise on the page. Record where: first screen, lower on the page, or absent.
4. Mark each promise `matched` when the page says it in the same words on the first screen, `partial` when it is lower on the page or phrased differently, `missing` when absent, and `contradicted` when the page says something different.
5. Check the service and the area first. A visitor who searched for one service and lands on a general page, or who sees no sign of the area, will leave. Keep the area served visible on the first mobile screen (T30).
6. Check price and offer. If the ad says free estimate or a starting price, the page must show the same offer with the same terms.
7. Check availability. An ad promising 24/7 or same-day service needs the same words and a phone number near them. A contradiction here is a high-risk finding, because it creates unhappy callers.
8. Check the next step. Any call to action in the ad, such as call or book, must appear on the page in the same form.
9. List fixes as proposals for the person who owns the page or the ad. Propose changing either the ad or the page, and say which is cheaper.
10. Fill the decision table. Everything stated is `confirmed` from the text or `needs_data`.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Promise result | Meaning | Verdict | Next step |
|---|---|---|---|
| `matched` | Same promise, first screen | `confirmed` | None |
| `partial` | Promise lower on the page or reworded | `likely` visitor misses it | Move it up, or reword the ad |
| `missing` | Promise absent from the page | `confirmed` | Add it to the page, or remove it from the ad |
| `contradicted` | Page says something different | `confirmed` | Fix before more spend |
| Page text not seen | `needs_data` | `needs_data` | Paste the page |

| Pattern | Verdict | Next step |
|---|---|---|
| Ad names a service, page is a general home page | `likely` weak intent match | Propose a service-specific page |
| Area absent from the first screen (T30) | `likely` out-of-area visitors waste clicks | `local-landing-page-review-local-ads` |
| Ad offers free estimate, page asks for payment | `confirmed` contradiction | Fix the page or the ad |
| 24/7 claimed, phone shown only in the footer | `likely` | `mobile-click-to-call-check-local-ads` |
| Many promises, few matched | `likely` | Cut the ad to what the page can back |

A promise match is a content finding. It does not prove a page converts.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Ad to page match: [account], [ad], [final URL]
Keyword or audience: [text]

### Promises
| Promise | In the ad | On the page | Where | Result |
|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing text or screenshots and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up ad and page for an emergency plumber.

| Promise | In the ad | On the page | Where | Result |
|---|---|---|---|---|
| Service | Burst pipe repair | Plumbing services, general | First screen | `partial` |
| Area | Serving Riverside | No area named | Absent | `missing` |
| Availability | 24/7 emergency | 8 to 5 on weekdays in the footer | Lower | `contradicted` |
| Offer | Free estimate | Free estimate | First screen | `matched` |
| Next step | Call now | Phone number in the footer only | Lower | `partial` |

Here the page contradicts the 24/7 claim, a high-risk finding. Recommendation: fix the claim in the ad or add the real hours to the page, and move the phone number and the area to the first mobile screen (T30). Each is `approval_needed` for the owner of the ad or the page.

## Common failure modes

- Judging the page without reading the ad text.
- Reading a promise lower on the page as a match.
- Ignoring the area and the hours.
- Letting a contradiction run while the fix waits.
- Calling a match proof of conversion.

## Route to next

Whole page: `local-landing-page-review-local-ads`. Form: `contact-form-friction-review-local-ads`. Phone button: `mobile-click-to-call-check-local-ads`. Queries: `search-term-intent-filter-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never change an ad or a page.
- Never claim a promise is on the page without the page text.
- Never advise making a claim the business cannot keep.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
