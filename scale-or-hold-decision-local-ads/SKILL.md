---
name: scale-or-hold-decision-local-ads
description: Decides whether a local business Google Ads or Meta Ads budget increase is supported by evidence, checking volume, lead quality, reconciliation, job economics, phone and area capacity, tracking health, learning state and step size in order, then returns hold, needs_data or approval_needed. Use when someone types "can we afford to scale", "can I raise the budget", "should we scale this campaign", or "is it safe to scale". Not for working out cost per job; use cost-per-booked-job-local-ads.
---

# Scale Or Hold Decision

## Use this skill when

An owner or agency wants more budget on a Google Ads or Meta Ads campaign or channel and needs a gated answer. This skill reads the outputs of the other skills in this pack plus tracking and learning evidence, then runs eight gates in order. A hold is a normal outcome. When several channels compete for the same budget, it also labels each one scale, hold, or cut.

Common requests:

- "Can I raise the budget on this campaign?"
- "Should we scale this campaign next week?"
- "Can we afford to scale?"
- "Is it safe to scale Google non-brand search?"
- "Where should the next budget go?"

Send these jobs to another skill:

- Computing cost per booked job: `cost-per-booked-job-local-ads`.
- Comparing campaigns on booked rate: `lead-to-booked-by-campaign-local-ads`.
- Reconciling platform leads with the CRM: `ad-platform-vs-crm-lead-check-local-ads`.
- Phone answering and ad hours: `ad-schedule-vs-answer-rate-local-ads`.
- Spend outside the service area: `service-area-spend-check-local-ads`.

## Required input

Work from pasted exports and screenshots. No live account access is needed. If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01).

### Required

- Output of `cost-per-booked-job-local-ads` for the campaign or channel and window, with gross profit per job.
- Output of `lead-to-booked-by-campaign-local-ads`, with campaign and account booked rates.
- Output of `ad-platform-vs-crm-lead-check-local-ads` with the ratio for the source.
- Answered rate (T21) from `call-quality-by-campaign-local-ads`, the hour-block result (T23) from `ad-schedule-vs-answer-rate-local-ads`, and the area result (T20) from `service-area-spend-check-local-ads`. For a Meta instant-form campaign, which takes no calls, the reach result (T25) from `meta-lead-form-quality-check-local-ads` replaces the answered rate, and the hour-block result does not apply.
- Tracking health note: primary event and click counts for the comparable windows T12 describes.
- Learning state: a Meta ad set delivery screenshot, or a Google bid strategy status screenshot.
- Last budget change date and proposed budget step as a percentage.

### Optional

- Brand and non-brand split of booked jobs for the channel.
- Change log since the last budget change.
- Staffing capacity: how many more jobs the business can take.

Export route:

1. In Google Ads, screenshot the campaign row with bid strategy status visible.
2. In Meta Ads Manager, screenshot the ad set row with the Delivery column visible.
3. Open each platform's change history and note the date of the last budget edit.
4. Paste the upstream skill outputs as text.

See `../local-ads-shared/references/getting-your-data.md`.

## Analysis workflow

Read `../local-ads-shared/references/thresholds.md` before step 1.

1. Name the campaign or channel, platform, window dates, currency, time zone, and proposed step. A missing step or last change date is `needs_data`.
2. Confirm all upstream outputs cover the same campaign and dates. Mismatched windows are `needs_data`. A source-level or account-level result stands in for one campaign only when that campaign is the whole source. Otherwise label it account-level evidence. It can fail a campaign gate, since the phone, the area and the budget are shared. It cannot pass gate 3 alone: that gate cannot be evaluated until a figure for this campaign is supplied. Gate 5 has its own rule in the gate table. When the campaign shares the business phone line, the account-level answered-rate (T21) and hour-block (T23) results can pass it. A Meta instant-form campaign uses the T25 reach rate instead, and T23 does not apply.
3. Ask about capacity. More leads are no use if the team cannot take more jobs. Record the answer as an input to gate 5.
4. Run gates 1 to 7 in order and record each result with its evidence tag. A gate that cannot be evaluated is not a pass. Its verdict is in the "cannot evaluate" column of the gate table. A failed gate outranks a gate that cannot be evaluated: if any gate failed, the verdict is `hold` and the first failed gate names the prerequisite. If no gate failed but one cannot be evaluated, the verdict is `needs_data`. Gate 1 is the one exception: volume below the floor is a missing number, not a bad result, so it counts as "cannot evaluate" and never as failed. List every gate that cannot be evaluated under data gaps.
5. Run the brand and retargeting check for any channel that carries brand or retargeting campaigns. Results rest on brand demand under T10, and T09 decides whether the brand split is reported. Such a line can show a low cost per booked job without adding any job, because it reaches people who were already looking for you. Never rank or scale it on its own cost.
6. If gates 1 to 7 and the brand check pass, apply gate 8: cap the step at T16 and confirm spacing since the last budget change.
7. When several channels compete for budget, fill the "Where the next budget goes" table from the gate results. Never use blended numbers.
8. Set a check date after the booking lag (T02) has cleared from the step date. Never phrase it as an expected result. On the check date, run `lead_to_booked.py --from <step date>` on matured leads, and run it again on a window of the same length before the step date. Show both booked-job counts side by side. If either count is below T01, it is arithmetic only: report both counts and draw no conclusion.
9. Fill the decision table and write either a hold with its prerequisite or an approval-ready step for a named approver.

## Decision rules

Thresholds live in `../local-ads-shared/references/thresholds.md`. No single threshold approves a budget change.

| Gate | Pass condition | If failed | If it cannot be evaluated | Next step |
|---|---|---|---|---|
| 1 Volume | Booked jobs meet T01, or the pooled line meets it under T07 | `needs_data` (counts as "cannot evaluate" in step 4) | `needs_data` (no cost output) | Pool under T07 or collect more booked jobs; `cost-per-booked-job-local-ads` |
| 2 Lead quality | Campaign meets the T03 floor and is not weak under T04 | `hold` (weak under T04) | `needs_data` (below the T03 floor, or no booked-rate output) | Pool under T07, or fix lead quality; `lead-to-booked-by-campaign-local-ads` |
| 3 Reconciliation | Platform to CRM ratio inside the T05 band | `hold` | `needs_data` (a count or definition is missing) | Resolve the T05 gap; `ad-platform-vs-crm-lead-check-local-ads` |
| 4 Job economics | Cost per booked job is under the T06 hold level. A cost in the T06 review band passes, with the caveat recorded beside the approval | `hold` (at or above the hold level) | `needs_data` (no gross profit, or no value for this channel) | Improve cost or margin; `cost-per-booked-job-local-ads` |
| 5 Capacity | Phone-led campaign: answered rate meets T21, no T23 schedule leak, no T20 area leak, and the team can take more jobs. When the campaign shares the business phone line, the account-level T21 and T23 results can pass this gate. Meta instant-form campaign: the T25 reach rate passes (no `low_contact` label on its forms, with the T03 floor met on valid leads) in place of T21, T23 does not apply, and the T20 area result and the capacity answer still do | `hold` | `needs_data` (a call, hour, or area result for a phone-led campaign, or the reach or area result for a form-led campaign, is missing) | Fix the phone, hours, or area first. For a form-led campaign, fix follow-up speed first; `meta-lead-form-quality-check-local-ads` |
| 6 Tracking | No T12 drop pattern | `hold` | `needs_data` (primary event or click counts missing) | Clear tracking; `google-ads-conversion-audit-local-ads` |
| 7 Learning | Out of learning under T17 (T15 volume for Meta; T31 volume only for a Google campaign on target CPA or target ROAS) | `hold` | `needs_data` (screenshot or edit date missing) | Do not edit during learning. On Meta, a significant edit restarts it. On Google Ads, budget and target changes do not trigger the Learning status, but wait so the results stay readable. If the T15 volume cannot be reached at this budget, consolidate ad sets or switch the campaign to a higher-volume event first, proposed for approval. A budget increase is a platform-listed remedy only after gates 1 to 6 pass. Waiting alone will not fix it |
| 8 Step | Step within T16 size and spacing | `hold` | `needs_data` (step or last change date missing) | Resize the step or wait for spacing |

Where the next budget goes. Label each channel from the same gate results:

| Channel evidence | Label | Action for a named human |
|---|---|---|
| Verdict is `approval_needed`: gates 1 to 8 and the brand check pass | `scale` | Rank scale channels by lowest cost per booked job, then step by T16 |
| Gate 4 is `hold` | `cut` | Review a smaller budget for that channel; the cut is a recommendation, not an action |
| Any other result: a gate `needs_data` or `hold`, or a brand or retargeting line with no proof it adds jobs | `hold` | Keep the budget; fetch the named missing input |

| Pattern | Verdict | Next step |
|---|---|---|
| Upstream output or screenshot missing | `needs_data` | Request it; that gate counts as unpassed |
| Cost in the T06 review band | `approval_needed` if every other gate passes | Gate 4 passes; record the caveat beside the approval |
| Results rest on brand demand under T10 | `hold` | `brand-vs-non-brand-split-local-ads` |
| Phone calls go unanswered at the hours ads run | `hold` | `ad-schedule-vs-answer-rate-local-ads` |
| All gates and brand check pass | `approval_needed` | Step within T16, check date after the lag, named approver |

Small accounts rarely pass gate 1 in a normal window. Use the T07 pooled line, and read a `needs_data` as a normal answer rather than a failure. That same account often cannot reach the T15 event volume on one ad set. Name that plainly: the budget is too thin for the current structure, so propose fewer ad sets or a higher-volume event first. A budget increase is a platform-listed remedy only after gates 1 to 6 pass.

With no lead CRM, as at many clinics, gates 2 and 3 can still be evaluated from tagged files, but only for a source that has them.

- Gate 2: the call-tracker bridge in `../local-ads-shared/references/getting-your-data.md` gives a phone-lead booked rate for a phone-led campaign. Meta lead download from `meta-lead-form-quality-check-local-ads` gives a form booked rate for a Meta campaign. Each must meet T03, counted on valid leads for the Meta form.
- A call-tracker rate counts only if existing-patient and repeat calls were removed or marked, as the bridge says. If they were not, the rate is a floor, tagged `hypothesis`, so gate 2 cannot be evaluated from it.
- Gate 3: call-tracker counts per source set against the platform's reported calls, or the rows in the Meta lead download minus spam set against Meta's reported leads, each read under T05. That Meta comparison measures the spam share, not whether a CRM agrees, so a pass from it is tagged `possible`. Record that these counts come from front-desk tags and not from a CRM.
- When a file is missing, that gate cannot be evaluated, and the verdict is `needs_data`, or `hold` if another gate failed.
- When both gates pass from tagged files and every other gate passes, `approval_needed` is reachable. For a Meta form campaign, gate 5 rests on the T25 reach rate from the same Meta lead download, so gate 5 is open to it. Gate 7 is the usual blocker, because a small form campaign rarely reaches the T15 volume, as the form-led example below shows.
- Name the prerequisite when a file is missing: start lead-level source capture, so the next run can pass gates 2 and 3.

## Output format

Labels follow `../local-ads-shared/references/output-standard.md`.

```markdown
## Scale or hold: [campaign or channel], [platform], [currency], [time zone]
Window: [dates] | Last budget change: [date] | Proposed step: [%] | Booking lag: [days]

### Gate table
| Gate | Threshold | Evidence | Tag | Result (pass / failed / cannot evaluate) |
|---|---|---|---|---|

Brand check (T09, T10): [pass, fail, or no brand or retargeting line, with reason]
Verdict: [hold / approval_needed / needs_data]
Prerequisite or approved step: [text] | Check date: [date] | Approver: [name]

### Where the next budget goes
| Channel | Cost per booked job | Gate 4 result | Label (scale / hold / cut) |
|---|---|---|---|

### Decision table
| Finding | Evidence | Verdict | Severity | Confidence | Business impact | Next step |
|---|---|---|---|---|---|---|

### Data gaps
[missing inputs and the gate each would settle]
```

## Practical example

Illustrative numbers drawn from the synthetic samples in `../local-ads-shared/examples/data/`, with made-up tracking and learning facts. Google non-brand search, proposed step 15%, last budget change 12 days ago, gross profit per job 420. Cost and lead samples are two separate synthetic files, so their dates and booked counts do not match (38 booked jobs in the cost file, 24 in the matured-lead file). Real exports differ the same way: the cost file counts jobs booked in its 90 days, and the lead file counts only leads old enough to have matured, so it covers fewer jobs. A real run must read gates 1 and 2 from one window under step 2, or return `needs_data` for the gate that does not match. Read this table as arithmetic for each gate.

| Gate | Evidence | Result |
|---|---|---|
| 1 Volume (T01) | 38 booked jobs in the window, floor 20 | pass |
| 2 Lead quality (T03, T04) | 59 matured leads, floor 30, from the separate lead sample, so not the window of gate 1. Booked rate 40.7%, T04 base 26.8%, ratio 1.52 against the 0.50 weak line | pass |
| 3 Reconciliation (T05) | Sample ratio of 118 platform leads to 96 CRM leads (1.23) covers the whole Google Ads source, not this campaign, so it is account-level evidence and cannot pass this gate. No campaign-level ratio was supplied | cannot evaluate |
| 4 Job economics (T06) | 252.63 per booked job is 60.2% of gross profit, review at 50%, hold at 100% | pass, review-band caveat recorded |
| 5 Capacity (T21, T23, T20) | Account-level figures, which can fail this gate. Answered rate 78.2% (account, 147 calls). Hour blocks: 20.8% of spend sits in low-answer buckets against 15%. Area leak 15.7% against 10% | failed |
| 6 Tracking (T12) | Primary event down 4%, clicks down 2% | pass |
| 7 Learning (T17, T31) | No learning label, last edit 12 days ago, target CPA bidding, 52 platform conversions on the bid action in the last 30 days (made up), against the T31 line. Platform conversions, not booked jobs | pass |
| 8 Step (T16) | Evaluated only after gates 1 to 7 pass | not reached |

Brand check: pass. This is a non-brand campaign with no brand or retargeting line.

Verdict: `hold`. Gate 5 failed, and a failed gate outranks gate 3, which cannot be evaluated. Prerequisite: cover the phone in the evening blocks, and review the location setting. Route to `ad-schedule-vs-answer-rate-local-ads` and `service-area-spend-check-local-ads`. Data gap: a campaign-level platform to CRM ratio from `ad-platform-vs-crm-lead-check-local-ads`. Re-run this skill once these are resolved.

Where the next budget goes, from the same samples:

| Channel | Cost per booked job | Gate 4 result | Label |
|---|---|---|---|
| google_search_nonbrand | 252.63 | pass with caveat | `hold` (gate 5 failed) |
| google_search_brand | 58.33 | pass (13.9% of gross profit) | `hold` (the T10 brand check: brand reaches people who already know the business) |
| google_pmax | needs_data (9 booked jobs, under T01) | needs_data | `hold` |
| meta_lead_form | needs_data (11 booked jobs, under T01) | needs_data | `hold` |

Google brand costs 58.33 per booked job, the lowest line, yet that proves nothing about added jobs. Ask for evidence before it gets any extra budget.

### Form-led example (Meta instant form)

Illustrative only: made-up numbers, not drawn from the samples. A Meta instant-form campaign for a med spa, prospecting only, proposed step 15%, last budget change 16 days ago, gross profit per job 420. Counts come from the 90-day pooled line and the Meta lead download the front desk marked, not from a CRM. Arithmetic done by hand. Gate 5 passes by the form route. Gate 7 causes the hold.

| Gate | Evidence | Result |
|---|---|---|
| 1 Volume (T01) | 26 booked jobs in the window, floor 20 | pass |
| 2 Lead quality (T03, T04) | 130 valid leads matured, floor 30. Booked rate 20.0% (26 of 130), T04 base 16.0%, ratio 1.25 against the 0.50 weak line | pass |
| 3 Reconciliation (T05) | Meta reports 168 leads. After spam is removed the download has 140 rows, so the ratio is 1.20, inside the band. With no CRM this measures the spam share, not CRM agreement | pass, tagged `possible` |
| 4 Job economics (T06) | 190.00 per booked job is 45.2% of gross profit, under the 50% review line | pass |
| 5 Capacity (T25, T20) | No calls on this campaign, so T21 and T23 do not apply. Reach: 32 of 130 valid leads never reached, 24.6%, against the 40% line, so no `low_contact` label. Area leak from the region breakdown: 6.0% of spend, against 10%. Owner says the team can take 6 more jobs a week | pass |
| 6 Tracking (T12) | Lead event down 3%, link clicks down 2% | pass |
| 7 Learning (T15, T17) | No learning label, last edit 16 days ago. 168 leads in 90 days is about 13 lead events in the last 7 days, against about 50 | failed |
| 8 Step (T16) | Evaluated only after gates 1 to 7 pass | not reached |

Brand check: pass. This is a prospecting form campaign with no brand or retargeting line.

Verdict: `hold`. Gate 7 failed, so the step waits. Prerequisite: the campaign cannot reach the T15 volume at this budget, and a 15% step would not close that gap, so consolidate ad sets or switch to a higher-volume lead event first, proposed for the owner to approve. Do not edit during learning, since an edit resets it. Re-run this skill once the structure changes. Reach and booked rates rest on front-desk tags, so record that beside any later approval.

## Common failure modes

- Treating five passed gates as approval while one gate fails.
- Counting a missing upstream output as a pass.
- Using platform conversions as booked jobs in gate 1.
- Using revenue where gross profit belongs.
- Editing a Meta ad set still in learning, which resets learning.
- Approving a step larger than T16 because results look strong.
- Scaling a channel whose booked jobs come from brand demand.
- Adding budget while the phone goes unanswered.
- Writing a check date as a forecast.
- Calling a campaign out of learning because the label is missing, without the edit date and event volume.

## Route to next

Volume: `cost-per-booked-job-local-ads`. Lead quality: `lead-to-booked-by-campaign-local-ads`. Reconciliation: `ad-platform-vs-crm-lead-check-local-ads`. Capacity: `ad-schedule-vs-answer-rate-local-ads` and `service-area-spend-check-local-ads`. Tracking: `google-ads-conversion-audit-local-ads`. Brand dependence: `brand-vs-non-brand-split-local-ads`.

## Guardrails

- Never change a live account, budget, bid, tag, page, price, or form.
- Never invent numbers. Missing data becomes `needs_data`.
- End in an approval-ready recommendation for a named human decision.
- Never skip a gate or reorder gates to reach approval.
- Never approve a step beyond T16 size or spacing.
- Never promise a result from a budget increase; state only a check date.
- Treat a hold as a normal, complete answer.
- Never request or echo customer names, emails, or phone numbers. Ask for them removed before per-customer rows are pasted.
- If the account is ecommerce or SaaS rather than local lead generation, say so and stop.
