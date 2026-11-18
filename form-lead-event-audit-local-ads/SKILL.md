---
name: form-lead-event-audit-local-ads
description: Audits whether the website form conversion event fires once per real enquiry, checking where it fires, double fires, failed submissions, spam, and the gap between form events and CRM leads, from tag screenshots and two counts. Use when someone types "form submissions not tracked", "form lead event audit", "form event fires twice", or "is the form conversion counting right". Not for Google conversion action settings; use google-ads-conversion-audit-local-ads.
---

# Form Lead Event Audit

## Use this skill when

A local business takes enquiries through a website form, and the ad platforms report a form lead count that may not match real enquiries. This skill checks the event itself: where it fires, whether it fires more than once, whether it fires on a failed submission, and how its count compares with the CRM (T13). It works from screenshots and two counts.

Common requests:

- "Form submissions are not tracked."
- "Form lead event audit."
- "The form event fires twice."
- "Is the form conversion counting right?"

Send these jobs to another skill:

- Conversion action settings in Google Ads: `google-ads-conversion-audit-local-ads`.
- Platform leads versus CRM leads by source: `ad-platform-vs-crm-lead-check-local-ads`.
- A form that is too long or confusing: `contact-form-friction-review-local-ads`.
- Click IDs and UTM tags on form leads: `utm-and-click-id-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- Screenshot or text of the form conversion event in the tag manager or the platform: trigger, where it fires, and the counting setting (T27).
- Form page URL and thank-you page URL, or a note that the form shows a message without a page change.
- Two counts for the same dates and time zone: form events recorded by the platform, and form leads in the CRM.

### Optional

- Tag manager preview or debug screenshot of one test submission.
- Spam share in the CRM.
- Whether the form allows a second submission by pressing the back button.

Export route:

1. In Google Ads, open Goals, then Conversions, then Summary. Note the form action count for the date range.
2. In the tag manager, screenshot the trigger for the form event.
3. From the CRM, count form leads for the same dates, spam included and excluded.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the date range, time zone, and counts on each side. If the ranges differ, stop with `needs_data`.
2. Read the trigger. A trigger on a button click fires before the form validates, so failed and empty submissions count. A trigger on a thank-you page view fires only after success, but fires again on every reload of that page.
3. Check the counting setting (T27). A lead action should count One. Every counts a second tap or reload as a second lead.
4. Compute the ratio of form events to CRM form leads. Under T13, above 1.20 is `events_over`, and below 0.80 is `events_under`.
5. For `events_over`, check double fires, failed submissions counted, reloads of the thank-you page, and spam kept in the platform count but removed from the CRM.
6. For `events_under`, check consent banners that block the tag, a form on a second domain or in an embedded frame, submissions that stay on the page without a trigger, and leads entered in the CRM by hand.
7. Compare the spam share in the CRM. A form with a lot of spam inflates events. Route Meta forms to `meta-lead-form-quality-check-local-ads` and website forms to `contact-form-friction-review-local-ads`, which covers trap fields and light checks.
8. Check for a tracking drop (T12) in the form event while clicks stay flat.
9. Keep each cause as `hypothesis` until a test submission or a screenshot confirms it. Fill the decision table.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Ratio result (T13) | Meaning | Verdict | Next step |
|---|---|---|---|
| Inside the band | Event count and CRM agree | `monitor` | Recheck monthly |
| `events_over` | Events exceed CRM leads | `likely` double fires or failed submissions counted | Test a submission, check trigger and counting |
| `events_under` | CRM holds more leads than events | `possible` blocked tag or untracked path | Check consent, frames, and second domains |
| Counts missing or dates differ | `needs_data` | `needs_data` | Re-export for the same range |

| Pattern | Verdict | Next step |
|---|---|---|
| Trigger is a button click | `likely` events over-count | Propose a thank-you page or success-message trigger for approval |
| Lead action counts Every (T27) | `likely` double counting | `google-ads-conversion-audit-local-ads` |
| Events fall while clicks stay flat (T12) | `likely` broken tag | Test a submission, then check consent |
| High spam in the CRM | `possible` | Meta forms: `meta-lead-form-quality-check-local-ads`. Website forms: `contact-form-friction-review-local-ads` |
| Source blank on form leads | `needs_data` | `utm-and-click-id-check-local-ads` |

Industry notes. Booking forms for a clinic often sit in a third-party booking tool, so the thank-you page may be on a different domain, and the tag may not see it. Home services forms often carry a "request a quote" and a "call me" variant that fire the same event.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Form lead event audit: [account], [dates], [time zone]
Form page: [URL] | Thank-you page: [URL or none] | Counting: [One or Every]

### Checks
| Check | Evidence | Result | Verdict |
|---|---|---|---|

Ratio of events to CRM leads: [value] | T13 result: [value]

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing screenshots or counts and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up counts for a dental clinic.

| Check | Evidence | Verdict |
|---|---|---|
| Trigger | Fires on a click of the Send button, with no success check | `likely` events over-count |
| Counting (T27) | Lead action counts Every | `likely` double counting |
| Ratio (T13) | 142 form events against 96 CRM form leads, ratio 1.48, over the T13 line, same dates and time zone | `events_over`, `confirmed` as a gap |
| Spam | CRM shows 11 spam leads removed | `possible` partial cause |
| Tracking drop (T12) | Form events down 2% with clicks down 1% | `monitor` |

Recommendation: change the trigger to the thank-you page view and the counting to One, then run one test submission and one failed submission. Both are changes to the account, so `approval_needed`. Recheck the ratio over a new window with the same dates and time zone on both counts (T13).

## Common failure modes

- Triggering on the button click instead of the confirmed submission.
- Counting a reloaded thank-you page as a new lead.
- Comparing form events with all CRM leads, including calls.
- Calling a gap a bug before running a test submission.
- Ignoring spam removed from the CRM.

## Route to next

Google conversion actions: `google-ads-conversion-audit-local-ads`. Platform versus CRM: `ad-platform-vs-crm-lead-check-local-ads`. Form length: `contact-form-friction-review-local-ads`. Source fields: `utm-and-click-id-check-local-ads`. Meta forms: `meta-lead-form-quality-check-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never run a live test submission in a client's account without approval.
- Never claim a tag fires or fails without a screenshot or a test.
- Never treat the ratio as proof of a bug.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
