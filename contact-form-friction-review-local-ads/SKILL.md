---
name: contact-form-friction-review-local-ads
description: Reviews a lead or booking form on a local business website for friction, counting required fields, checking the phone field, step count, captcha, error messages and the confirmation screen, with the T26 limit and a note on the spam trade-off. Use when someone types "too many fields in my form", "contact form friction review", "people abandon my booking form", or "form is too long". Not for the phone button; use mobile-click-to-call-check-local-ads.
---

# Contact Form Friction Review

## Use this skill when

A local business has a contact, quote, or booking form, and visitors start it but do not finish, or complete it with poor details. This skill lists each field, counts the required ones against T26, and checks the parts of a form that cost completions: a phone field with the wrong keyboard, a date picker, a captcha, vague errors, and a confirmation that says nothing. It also weighs the spam trade-off, because a shorter form can bring more spam.

Common requests:

- "Too many fields in my form."
- "Contact form friction review."
- "People abandon my booking form."
- "My form is too long."

Send these jobs to another skill:

- Phone button and number: `mobile-click-to-call-check-local-ads`.
- Page around the form: `local-landing-page-review-local-ads`.
- Event tracking of the form: `form-lead-event-audit-local-ads`.
- Meta instant forms: `meta-lead-form-quality-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate.

### Required

- A list of every form field with its type, label, and whether it is required.
- A phone screenshot of the form and of the confirmation message.
- What the business needs from a first enquiry, in plain words.

### Optional

- Form view and submission counts for the same dates.
- Spam share in the CRM.
- Booking tool or form plug-in name.

Export route:

1. Open the form on a phone. Screenshot each step.
2. Write the field list in a table. Note the required marks.
3. Ask the owner to submit one test enquiry, marked TEST, or use a staging form. Never submit it yourself to a live CRM. Ask for a screenshot of the confirmation.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. State the page, the form tool, and the action the form serves, such as a quote request or a booking.
2. Count the required fields. More than the T26 limit is `friction`. Count optional fields separately.
3. Mark each required field as needed now, or can wait until the first call or visit. Date of birth, full address, and long descriptions often can wait.
4. Check the phone field. It should use a phone keyboard on mobile and accept common formats. A rejected number is a lost lead.
5. Check steps and extras: a multi-step form with a progress bar, a captcha, a forced account, a date picker that blocks input, and a consent box that is unclear.
6. Check error messages. A message that names the field and says what to fix beats one that clears the form.
7. Check the confirmation. It should say what happens next and when, and it should be reachable by the tracking event (`form-lead-event-audit-local-ads`).
8. Weigh the spam trade-off. If the CRM shows a lot of spam, advise a hidden trap field or a light check rather than a long form. Never trade lead quality for a shorter form without data.
9. Propose a shorter form as a test for approval. Judge it only after volume (T01) and the booking lag (T02).
10. Fill the decision table. Everything read from the screenshot is `confirmed`. Whether a shorter form raises bookings stays `hypothesis`.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`.

| Check | Pass condition | If failed | If it cannot be evaluated |
|---|---|---|---|
| Required fields (T26) | At or under the T26 limit | `confirmed` friction | `needs_data` |
| Phone field | Phone keyboard, flexible formats | `confirmed` | `needs_data` |
| Steps and extras | No captcha wall, no forced account | `likely` drop-off | `needs_data` |
| Errors | Names the field and keeps the entries | `likely` lost leads | `needs_data` |
| Confirmation | States the next step and timing | `likely` weak follow-up | `needs_data` |

| Pattern | Verdict | Next step |
|---|---|---|
| Required fields over T26 | `confirmed` friction | Propose a shorter form as a test |
| Many spam leads already | `possible` risk of a shorter form | Add a trap field, check `meta-lead-form-quality-check-local-ads` for Meta |
| Phone field rejects spaces | `confirmed` | Fix the format rule |
| Form is fine, leads weak | `possible` traffic problem | `search-term-intent-filter-local-ads` |
| Form events missing | `needs_data` | `form-lead-event-audit-local-ads` |

Industry notes. A clinic may need a date of birth only at booking, not at the first enquiry. A trade business may want the job address, but a postcode is enough to check the area. Real estate teams may need a budget range, but it can be optional.

## Output format

Use labels and tags from `../local-ads-shared/references/output-standard.md`.

```markdown
## Contact form friction: [account], [page]
Form serves: [action] | Required fields: [count] (T26)

### Fields
| Field | Type | Required | Needed now | Note |
|---|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Proposed test
[the shorter form, owner, and the check date after volume and lag]

### Data gaps
[missing screenshots or counts and the verdict each would firm up]
```

## Practical example

Illustrative only: made-up new-patient form for a dental clinic.

| Field | Required | Needed now |
|---|---|---|
| Full name | yes | yes |
| Phone | yes | yes |
| Email | yes | no |
| Date of birth | yes | no |
| Home address | yes | no |
| Insurance member ID | yes | no |
| Reason for the visit | yes | no |
| Preferred day | yes | yes |

Eight required fields is over the T26 limit, so it is `confirmed` friction. Five of them can wait for the first call. Date of birth can wait until booking, and so can the insurance ID. Reason for the visit is health detail, which the booking call can ask for. Its phone field uses a text keyboard. Its confirmation says only "Thanks". Recommendation: propose a three-field test of name, phone, and preferred day, with a confirmation that states a call-back time. This test is `approval_needed`. Judge it after volume and the booking lag.

## Common failure modes

- Cutting fields without checking spam first.
- Asking for data the first call can collect.
- Using a text keyboard for the phone field.
- Clearing the form on an error.
- Calling a shorter form a win before volume and the lag.

## Route to next

Phone button: `mobile-click-to-call-check-local-ads`. Page: `local-landing-page-review-local-ads`. Form event: `form-lead-event-audit-local-ads`. Meta forms: `meta-lead-form-quality-check-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never change a form or submit live enquiries to a client's CRM. A test enquiry is made by the owner, marked TEST, or on a staging form.
- Never promise a completion lift from a shorter form.
- Never ask for sensitive health or financial data in a test.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
