# Changelog

## [1.0.3] - 2026-12-26

### Changed

- The README now shows the current Lumy offer: a 7-day free trial. The skills did not change.

## [1.0.2] - 2026-12-24

### Fixed

- Scripts now stop instead of guessing when a count has a dot between thousands, such as `1.234` leads, and ask you to remove the dot. Before, they read 1.234 leads instead of 1234.

## [1.0.1] - 2026-12-23

### Fixed

- T17 and gate 7 of Scale Or Hold Decision treated Google Ads and Meta the same on learning. On Google Ads, budget, target and creative changes do not trigger the Learning status, and it never lasts more than 7 days ([Google](https://support.google.com/google-ads/answer/13020501)). On Meta, a significant edit restarts the learning phase ([Meta](https://www.facebook.com/business/help/316478108955072)). The 7-day wait after an edit stays, now named as this pack's own rule.

## [1.0.0] - 2026-11-17

Initial release.

### Added

- Twenty data-first skills for the person who runs Google Ads and Meta Ads for a local business: clinics, home and trade services, real estate, and law firms.
- Shared evidence standard, data-export guide, and single-home threshold register (T01 to T31) with `[heuristic]` and `[platform guidance]` tags, source URLs, and check dates.
- Ten Python standard-library helpers: cost per booked job, lead-to-booked cohorts, call quality, platform versus CRM leads, service area spend, ad schedule versus answer rate, brand versus non-brand, search term intent, Meta lead form quality, and click ID capture.
- Small account mode (T07) with `--pool` and `--window-days`, used by default in Weekly Local Ads Readout.
- Copy-paste prompts with a Monday routine, header-only CSV templates, synthetic sample data, real helper output demos, a validator, self-tests, and an install verification script.
- A `client_profile.md` template for the facts no export carries, and a no-lead-CRM path for clinics and practices in the weekly readout.
- A call-tracker bridge for businesses with no lead CRM, and an export recipe table for common practice and job systems, tagged `[heuristic]` because the menu names were not checked against vendor help pages.

### Documented

- Supported surface is Claude Code on macOS and Linux, with a Windows note. A single skill folder uploaded to claude.ai breaks the shared helpers.
- Out of scope, listed in the README FAQ as not covered: Google Business Profile, Local Services Ads, SEO, Apple Search Ads, TikTok, LinkedIn Ads, and Amazon.

### Correctness checks

- Pack-specific shared paths prevent collisions with other installed skill packs.
- Zero booked jobs produce an undefined cost, never an apparent improvement.
- Lead cohorts count only leads older than the booking lag (T02).
- Reported platform conversions, calls, and form fills stay separate from CRM booked jobs and from profit.
- Pools refuse retargeting or remarketing mixed with prospecting. A window prints a `coverage_note:` line when the file starts after the window start. A blank source is counted on its own line, not as organic.
- Rows ending in `mixed` (ads and non-paid leads together) stay out of every paid line, out of `blended_media`, and out of the T08 share, and print on a `mixed:` line.
- `--row-days 7` keeps a weekly row that straddles the window start. `lead_reconcile.py` reads a decimal comma with `--decimal-comma`.
- With no lead CRM, paid rows come from booked calls tagged on the Google Ads tracking numbers, booked website forms with a click ID or paid UTM, and a Meta lead download the front desk marks. Practice-software Google and Facebook counts, and patients with no source, stay on mixed rows such as `nosource_mixed`. A `mixed_bound:` line gives the best case, and says `blended_media` is the other end only if every unattributed job came from a paid click. Blended cost and its T06 verdict use paid-attributed and unattributed jobs, without mixed rows.
- Booked jobs per week are counted by booked date on every row, and the weekly readout has an explicit step that builds the 90-day file. Its example shows the Google non-brand 90-day line.
- `meta_lead_quality.py` tests the T03 floor on valid leads. Reached means the business spoke to the lead, and a note says when more leads booked than were reached.
- `lead_to_booked.py` never gives the `unattributed` row a weak-rate label. `click_id_check.py` counts UTM spellings on every row. `cost_per_job.py` lists a blank `job_value` on a booked row on a `blank_job_value:` line.
- Call Tracking Audit judges a blank source share with T08 as a borrowed yardstick. T01 names T19 and T18 as the two floors that do not return `needs_data`.
- Export recipes for JobNimbus, AccuLynx, Boulevard, Zenoti, Vagaro, and Mindbody, tagged `[heuristic]`. README's agency section lists the minimum weekly files per client.
- Without a CRM, the scale gates can be settled from tagged files: the call-tracker bridge for gate 2 on a phone-led campaign, and the Meta lead download for a Meta campaign. `approval_needed` is reachable when those meet T03 and T05. A minimum-set Scale Or Hold prompt names the gates a short file list can settle.
- `search_terms.py` treats "how to choose" and "best ... near me" searches as buyer research, not do-it-yourself, no longer tags a bare "reddit", and tags any term ending in "jobs" or "careers" as a job seeker.
- `local_ads_common.py` reads dashed headers such as `Booked-Jobs`. A confirmed column mapping in `client_profile.md`, with a date and matching headers, lets a skill skip the confirmation question. Unused `frac()` is removed.
- `meta_lead_quality.py` takes an optional `lead_date` column with `--as-of` and `--lag-days`, drops rows younger than the booking lag, and always prints a `maturity:` line.
- `click_id_check.py` counts an unclear source row once, on `unclear_source_rows`, and not also on `not_paid_rows`.
- Weekly readout marks "Change vs last week" as `monitor` when either week is under T01, labels its 90-day rows, and adds a no-CRM clinic example. Cost and weekly skills say what a single thin campaign can do next.
- Call-tracker bridge text no longer says existing patients are left blank, which would count them as unbooked leads. Front desk staff tag them, and they are removed before export or marked in an `existing_patient` column that `lead_to_booked.py` drops and counts on an `excluded:` line. Without that separation the rate is a floor, tagged `hypothesis`. Weekly, scale, lead-to-booked, and prompt text point to this rule.
- `call_quality.py` reads `lead_date` for its window when `call_date` is missing, so one call export serves both helpers.
- README quick start says what a no-CRM account can expect while tagging builds up. Monday routine prompt is split into a one-time first week setup and a numbered weekly export list.
- Scale Or Hold gate 5 can now pass for two cases it blocked before. A campaign on the shared business phone line can pass on the account-level answered rate and hour-block results. A Meta instant-form campaign passes on the T25 reach rate, with T23 not applicable. Worked form-led example passes gate 5 by that route and returns `hold` on gate 7, because about 13 lead events a week is far under the T15 volume. Scale list in the threshold register now includes T25.
- Weekly readout takes last week's cohort figure from last week's readout, or counts bookings within the same number of days after the lead in both weeks, so the change is not biased by extra booking days.
- `selftest.py` also runs every block in `examples/demo-outputs.md` against the helper and fails on a stale line. Small-account demo now shows the `--row-days 7` command and the `T08_carrier:` line.
- Weekly prompt has Claude build the 90-day file from the leads and spend exports and wait for a yes, and asks for the same end date, not the same dates, across files.
- `lead_to_booked.py` counts only excluded rows inside `--from` and `--to` on its `excluded:` line.
- `meta_lead_quality.py` judges `spam_heavy` (T24) on raw leads once a form has the T03 count, so heavy spam under the valid-lead floor shows as `spam_heavy+insufficient_volume`. Its `account` row now gets the T24 and T25 checks.
- Scale Or Hold step 8 says what to compare on the check date: booked jobs on matured leads from the step date against a window of the same length before it, arithmetic only under T01. Form-lead gate 3 without a CRM is tagged `possible`, since it measures the spam share.
- Monthly trend adds a last-30 against prior-30 booked-jobs line and states that the two 90-day windows overlap. README says the monthly note needs 120 days. Few-booked-jobs FAQ says `lead_to_booked.py` and `meta_lead_quality.py` take `--pool` but not `--window-days`.
- Long script-contract and no-CRM lines in the cost skill, the Meta skill, and the data guide are split into bullets.
- Monday prompt asks Claude for a short check (spend per channel against platform totals, booked jobs against tagged counts, guessed rows) before it shows the file.

### Guardrails

- No live platform access is required.
- No skill changes ads, budgets, bids, tracking, pages, or forms. Every output stops at a recommendation a human approves.
