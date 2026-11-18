---
name: google-ads-conversion-audit-local-ads
description: Audits the conversion actions in a Google Ads account for a local lead-generation business, covering which actions are primary, the counting setting, duplicates between call, form and click-to-call, page-view actions that inflate leads, and whether bidding learns from real leads. Use when someone types "audit our Google Ads conversions", "which conversion actions are primary", "conversion settings check", or "Google Ads is counting the wrong things". Not for form tag firing; use form-lead-event-audit-local-ads.
---

# Google Ads Conversion Audit

## Use this skill when

A local business runs Google Ads for calls and enquiries, and the conversion list may include too many actions, the wrong ones as primary, or a counting setting that inflates leads. Bidding learns from primary actions, so a poor list teaches it the wrong thing. This skill reads a screenshot or export of the conversion summary and rates each action.

Common requests:

- "Audit our Google Ads conversions."
- "Which conversion actions are primary?"
- "Conversion settings check."
- "Google Ads is counting the wrong things."

Send these jobs to another skill:

- Form event itself: `form-lead-event-audit-local-ads`.
- Call tracking setup: `call-tracking-audit-local-ads`.
- Click IDs and import: `offline-conversion-import-check-local-ads`.
- Platform and CRM counts: `ad-platform-vs-crm-lead-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- Screenshot or export of Goals, then Conversions, then Summary, with action name, category, source, status, primary or secondary, count, and conversion window.
- Business goal for each action in plain words, such as a booked call or a form lead.
- Conversion counts for the last 30 days per action, and total clicks.

### Optional

- Whether the account uses a target cost per action or Maximize conversions bidding.
- Whether enhanced conversions for leads are on.
- Bid strategy settings per campaign.

Export route:

1. In Google Ads, open Goals, then Conversions, then Summary. Screenshot every row, including the count and the primary setting.
2. Open each action once and screenshot the settings page.
3. Note which campaigns use which goals.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the account type, the date range, and the business goal. If the account is not lead generation, stop under the scope rule.
2. List every action with category, source, count setting, window, and primary or secondary status.
3. Check the counting setting (T27). A lead action should count One, since one enquirer is one lead. An action that counts Every belongs only to sales that repeat, which is rare for local services.
4. Check primary actions. A page view, a button click on a page that does not complete a booking, or a scroll event should not be primary. Name each and mark it `likely` noise.
5. Check duplicates. A call from an ad, a call from the page, and a click-to-call tap can describe the same person. Only one action per path should be primary.
6. Check the volume against the bidding strategy. A strategy that learns from a primary action needs enough events, with T31 as the working guide. A thin primary action returns `needs_data` or `possible`, and the owner decides whether to change it.
7. Check imported or offline actions. An offline booked-job action should exist only if the click ID capture is healthy (T11). Route to `offline-conversion-import-check-local-ads` otherwise.
8. Compare each primary action's count with the CRM (T05) and look for a drop pattern (T12).
9. Propose edits as `approval_needed` and rank them by how much they change what bidding learns. Never change an action while a bid strategy is learning without saying so.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Check | Pass condition | If failed | If it cannot be evaluated |
|---|---|---|---|
| Counting (T27) | Lead actions count One | `likely` inflated leads | `needs_data` |
| Primary list | Each primary is a real lead step | `likely` bidding learns noise | `needs_data` |
| Duplicates | One primary action per call and form path | `likely` double counting | `needs_data` |
| Volume (T31) | Primary actions have enough events for the strategy | `possible` thin signal | `needs_data` |
| CRM match (T05) | Count and CRM agree within the band | `possible` | `needs_data` |
| Tracking drop (T12) | No drop pattern | `likely` broken tag | `needs_data` |

| Pattern | Verdict | Next step |
|---|---|---|
| Page view is primary | `likely` noise | Propose moving it to secondary for approval |
| Call and form both primary for the same enquiry path | `possible` double counting | Review which one marks the lead |
| Lead action counts Every | `likely` inflated | Propose One for approval |
| Primary action with few events | `possible` | Route to `scale-or-hold-decision-local-ads` before any budget move |
| Offline action with weak click ID capture | `needs_data` | `utm-and-click-id-check-local-ads` |

Any change to primary status or counting changes what bidding learns. Every such edit is `approval_needed`.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Google Ads conversion audit: [account], [dates]
Business goal: [text] | Bidding: [strategy or needs_data]

### Actions
| Action | Category | Source | Count (T27) | Primary | Events 30 days | Verdict |
|---|---|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing screenshots or counts and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up actions for a plumber.

| Action | Count | Primary | Finding | Verdict |
|---|---|---|---|---|
| Calls from ads | One | yes | Counting is right | `confirmed` |
| Website form submit | Every | yes | Inflated by Every (T27) | `likely` |
| Click-to-call button tap | Every | yes | Double counts the call | `possible` |
| Service page view | Every | yes | Noise as a primary action | `likely` |

Recommendation: propose One counting on the form action, secondary status for the page view and the tap, and a check that the call action still marks the lead. All are `approval_needed`. Do not edit during a learning period without telling the owner.

## Common failure modes

- Leaving a page view as primary.
- Counting every call and every tap for the same person.
- Changing actions during learning without a note.
- Applying the sales counting rule to lead actions.
- Trusting a count without a CRM match.

## Route to next

Form event: `form-lead-event-audit-local-ads`. Calls: `call-tracking-audit-local-ads`. Offline import: `offline-conversion-import-check-local-ads`. Platform versus CRM: `ad-platform-vs-crm-lead-check-local-ads`. Budget: `scale-or-hold-decision-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never change a conversion action or its primary status.
- Never present a platform count as a booked job.
- Never claim a setting without a screenshot.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
