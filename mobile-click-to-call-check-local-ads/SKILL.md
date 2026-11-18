---
name: mobile-click-to-call-check-local-ads
description: Checks that a phone visitor can call a local business in one tap, from phone screenshots and page text, covering a tappable number on the first screen, a sticky call button, target size, number match with the tracking number, hours, and load speed. Use when someone types "is my phone number easy to tap", "mobile click to call check", "call button on mobile", or "phone number on the first screen". Not for the form; use contact-form-friction-review-local-ads.
---

# Mobile Click to Call Check

## Use this skill when

Most local visitors from ads are on a phone, and many want to call. A number that is plain text, an image, a tiny link, or hidden in the footer costs calls. This skill reads a phone screenshot and the page text and checks whether a visitor can call in one tap, and whether the call can be tracked.

Common requests:

- "Is my phone number easy to tap?"
- "Mobile click to call check."
- "Call button on mobile."
- "Phone number on the first screen."

Send these jobs to another skill:

- Contact form: `contact-form-friction-review-local-ads`.
- Tracking setup behind the number: `call-tracking-audit-local-ads`.
- A broader page review: `local-landing-page-review-local-ads`.
- Ad promise versus page: `ad-to-page-promise-match-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- A phone screenshot of the first screen without scrolling, and one after scrolling past the first screen.
- Page text near the number, and the link target of the number if you can see it, such as a tel link.
- Business phone number as shown on the ad and on the page, and the number the call tracking tool assigns to this traffic source, all written in full. These are business numbers, not customer personal data. Masked digits cannot be matched.

### Optional

- A PageSpeed result with the Largest Contentful Paint (T28), either field data or a lab run.
- Opening hours on the page.
- Call tracking tool's pool settings for this page.

Export route:

1. Open the page on a phone. Screenshot the first screen and a scrolled screen.
2. Press and hold the number to see the link target, or note that nothing happens.
3. Copy the text near the number and the opening hours.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the page, the device, and the main action. If the page is desktop-only evidence, stop with `needs_data`.
2. Check the first screen (T30). A tappable number must be visible without scrolling. An image of a number, or plain text that does not open the phone app, fails.
3. Check the link. A tel link opens the dialler on tap. If the link target cannot be seen, mark it `needs_data`, not `confirmed`.
4. Check the sticky button. A call button that stays on screen while scrolling gives a second chance to call. Note the label, such as Call now.
5. Check the size. A tap target should be at least the T29 size, with space around it. A row of small links beside the number causes wrong taps.
6. Check the numbers. Compare the number the page shows with the number the tracking pool assigns to that visitor's source, and the ad's number with its own source. Do not compare the page with the ad. Route a mismatch to `call-tracking-audit-local-ads`.
7. Check hours near the button. A visitor who calls outside hours should see when to expect an answer.
8. Check speed. A slow first screen delays the button. Compare Largest Contentful Paint with T28. Field data gives a `likely` verdict. A PageSpeed lab run gives a `possible` verdict with the evidence tag `hypothesis (lab data)`. With no figure at all, return `needs_data`.
9. Fill the decision table. List fixes ranked by effort. Never edit the page.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Check | Pass condition | If failed | If it cannot be evaluated |
|---|---|---|---|
| First screen (T30) | Tappable number visible | `confirmed` | `needs_data` |
| Link | A tel link opens the dialler | `likely` not tappable | `needs_data` |
| Sticky button | Stays visible while scrolling | `possible` lost calls | `needs_data` |
| Target size (T29) | Meets the platform guide | `possible` wrong taps | `needs_data` |
| Number match | Same number as the tracking tool | `confirmed` mismatch | `needs_data` |
| Speed (T28) | Largest Contentful Paint at or under the threshold | `likely` slow from field data, `possible` (`hypothesis (lab data)`) from a lab run | `needs_data` when no figure is given |

| Pattern | Verdict | Next step |
|---|---|---|
| Number is an image | `confirmed` not tappable | Propose a text link for approval |
| Number only in the footer | `confirmed` | Move it to the first screen (T30) |
| Number differs from the tracking tool | `confirmed` | `call-tracking-audit-local-ads` |
| Calls arrive outside hours with no answer | `possible` | `ad-schedule-vs-answer-rate-local-ads` |
| Number fine, calls weak | `possible` traffic problem | `search-term-intent-filter-local-ads` |

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Mobile click to call: [account], [page]
Number on ad: [full] | Number on page: [full] | Tracking number: [full or needs_data]

### Checks
| Check | Evidence | Result |
|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing screenshots and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up page for a cleaning company.

| Check | Evidence | Finding | Verdict |
|---|---|---|---|
| First screen (T30) | Header shows the number as an image | Not tappable | `confirmed` |
| Link | No link target visible | Link cannot be judged | `needs_data` |
| Sticky button | None after scrolling | Possible lost calls | `possible` |
| Number match | Page shows a number that is not in the tracking pool for the ad's source | Number mismatch | `confirmed` |
| Speed (T28) | PageSpeed lab run shows Largest Contentful Paint over the threshold, no field data | Slow in a lab run | `possible`, evidence tag `hypothesis (lab data)` |

Recommendation: replace the image with a text link that opens the dialler, add a sticky Call now button, and use the pool number for that source on the page. All are `approval_needed` for the page owner. Ask for PageSpeed field data to firm the speed finding from `possible` to `likely`.

## Common failure modes

- Treating an image of a number as tappable.
- Assuming a link works without seeing its target.
- Testing only on a desktop.
- Showing a number that the tracking tool does not know.
- Hiding hours that tell a caller when to expect an answer.

## Route to next

Form: `contact-form-friction-review-local-ads`. Call tracking: `call-tracking-audit-local-ads`. Page: `local-landing-page-review-local-ads`. Ad match: `ad-to-page-promise-match-local-ads`. Hours: `ad-schedule-vs-answer-rate-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never claim a link works without seeing its target or testing it.
- Never place real calls to a client's tracking numbers without approval.
- Never evaluate from desktop evidence alone.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
