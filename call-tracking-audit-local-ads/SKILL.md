---
name: call-tracking-audit-local-ads
description: Audits whether calls from ads are tracked correctly, from settings screenshots and a call export, covering number swapping, forwarding numbers, minimum call length, counting setting, source fields, and double counting of click-to-call. Use when someone types "audit our call tracking", "is call tracking set up right", "calls are not being tracked", or "call tracking numbers check". Not for call quality by campaign; use call-quality-by-campaign-local-ads.
---

# Call Tracking Audit

## Use this skill when

A business that wins work by phone wants to know if its call tracking can be trusted. This skill reads settings screenshots and a small call export, checks each part of the setup against a list, and returns one verdict per check. It does not rate the quality of calls, and it does not change any setting.

Common requests:

- "Audit our call tracking."
- "Is call tracking set up right?"
- "Calls are not being tracked."
- "Check our call tracking numbers."

Send these jobs to another skill:

- Call quality and answered rate by campaign: `call-quality-by-campaign-local-ads`.
- Ad hours versus answered calls: `ad-schedule-vs-answer-rate-local-ads`.
- Google conversion actions and counting: `google-ads-conversion-audit-local-ads`.
- A mobile call button on the page: `mobile-click-to-call-check-local-ads`.
- Platform calls versus CRM calls: `ad-platform-vs-crm-lead-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- Screenshot or text of the Google Ads call asset settings, and of the call conversion action: category, count setting, minimum call length, and conversion window.
- Screenshot of the call tracking tool settings: number pool, source rules, whether the number swaps on the site, and whether calls are recorded.
- A call export with at least the T21 call count, with campaign or source, duration, and answered status. Delete caller numbers.
- Business phone numbers shown on the ads, on the page, and in the call tracking tool, written in full. These are business numbers, not customer personal data. Masked digits cannot be matched.

### Optional

- Meta call buttons or call ads, if any.
- Change log for the call setup.
- Date the tracking was last changed.

Export route:

1. In Google Ads, open Goals, then Conversions, then Summary, and screenshot each call action.
2. In the call tracking tool, screenshot the pool and source settings.
3. Export 30 days of calls without caller numbers.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range, the call sources, and the tool in use. Name each number that appears on ads and on the page.
2. Check the numbers. For each number on an ad or the page, find its source in the tracking tool's pool settings. A number that is not in the pool or among the tool's numbers for that source is untracked. Compare each number with its own source, not the page number with the ad number.
3. Check number swapping. If the site shows one static number to every visitor, calls cannot be tied to a campaign from the page. Mark the finding `confirmed` only from a screenshot or page text.
4. Check the minimum call length on the call action. Read the value from the screenshot. Do not assume it equals the pack's T22 value. If the setting is not shown, return `needs_data`.
5. Check the counting setting (T27). A lead action counts best as One, because a caller who rings twice should not count twice. Flag Every on a lead action.
6. Check double counting. A click-to-call button, a call from an ad, and a call from the page can each fire a conversion for the same person. List the actions and name which are primary.
7. Check the export. Every row needs a source and a duration, and answered or missed status. Count rows with a blank source and report the count and its share of all rows as plain numbers. T08 sets its share for booked jobs with an unknown source, and this skill borrows it as the yardstick for calls, so say so. A blank source share under T08 is `monitor`: per-source results are provisional, and the count is named. At or above T08, or with the source column missing, per-source results are `needs_data`. A missing duration or answered field is `needs_data` for that check.
8. Check for a tracking drop. If call counts fell by T12 while clicks stayed flat, escalate.
9. Fill the decision table. Route every confirmed gap to an owner, and state which findings only a person with account access can confirm.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Check | Pass condition | If failed | If it cannot be evaluated |
|---|---|---|---|
| Numbers | Every number on ads and page appears in the tool | `confirmed` untracked number | `needs_data` |
| Swap | Page number swaps by source, or only ad calls are in scope | `likely` page calls untracked | `needs_data` |
| Minimum length | Set, and read from a screenshot | `possible` calls too short or too long counted | `needs_data` |
| Counting (T27) | Lead actions count One | `likely` double counting | `needs_data` |
| Double counting | Only one action is primary per call path | `likely` | `needs_data` |
| Export fields | Source, duration, answered are present | `confirmed` missing field | `needs_data` |
| Blank source rows (T08, borrowed for calls) | No call row has a blank source | Blank share under T08: `monitor`, per-source results provisional. At or above T08: `needs_data` for per-source results | `needs_data` |
| Tracking drop (T12) | No drop pattern | `likely` broken tracking | `needs_data` |

| Pattern | Verdict | Next step |
|---|---|---|
| Platform calls far from the call tool's count | `possible` | `ad-platform-vs-crm-lead-check-local-ads` |
| Many unanswered calls | `confirmed` as a handling gap | `call-quality-by-campaign-local-ads` |
| Page shows a static number | `likely` page calls unattributed | `mobile-click-to-call-check-local-ads` |
| Calls and form leads both counted as the same lead | `possible` | `google-ads-conversion-audit-local-ads` |

Cost alone never proves tracking is broken. Use call counts against clicks.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Call tracking audit: [account], [dates], tool [name]
Numbers on ads: [list in full] | Numbers on page: [list in full]

### Checks
| Check | Evidence | Result | Verdict |
|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing screenshots and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up findings for a roofing contractor.

| Check | Evidence | Verdict |
|---|---|---|
| Numbers | Ad call asset shows number A. Page shows number B. Number B is not in the tool | `confirmed` |
| Swap | Page shows one static number in the page text | `likely` page calls are unattributed |
| Minimum length | Screenshot shows 15 seconds on the call action. T22 sets a different working length for this pack | `confirmed` as a mismatch with the pack, `possible` as a problem |
| Counting (T27) | Call action counts Every | `likely` double counting |
| Export fields | 3 of 40 rows (7.5%) have no source. That is under the T08 share the skill borrows for calls, so per-source results are slightly provisional | `monitor` |
| Tracking drop (T12) | Calls down 5% with clicks down 4% | `monitor` |

Recommendation: add number B to the tool, change the call action to count One, and set the minimum call length with the owner. All three are changes to the account, so each is `approval_needed`. Treat T22 as the pack's working rule, not a platform setting, so the owner decides the length.

## Common failure modes

- Assuming the account's minimum call length equals the pack's.
- Calling tracking broken from cost alone.
- Counting a click-to-call tap and the resulting call as two leads.
- Leaving caller numbers in the export.
- Treating a static page number as proof of attribution.

## Route to next

Call quality: `call-quality-by-campaign-local-ads`. Hours: `ad-schedule-vs-answer-rate-local-ads`. Google conversions: `google-ads-conversion-audit-local-ads`. Mobile button: `mobile-click-to-call-check-local-ads`. Platform versus CRM: `ad-platform-vs-crm-lead-check-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never state a call setting you did not read from a screenshot or text.
- Never call tracking broken from cost alone.
- Never request caller numbers.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
