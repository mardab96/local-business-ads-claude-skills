# Notes for agents

This pack holds 20 skills for the most common problems of a local business that buys leads with Google Ads and Meta Ads: platforms that count calls and forms that never become booked jobs, junk leads, unanswered calls, spend outside the service area, and pages that hide the phone number. Read this file before you pick a skill.

Who this is for: owners of clinics, home and trade services, real estate teams, and law firms, plus the in-house marketers, agencies, and freelancers who run their ads. Use the same skills and the same thresholds for all of them.

## Composition

- Skill folders end in `-local-ads`. Each holds one `SKILL.md`.
- `local-ads-shared/` holds the helpers (`scripts/`), blank CSV headers (`templates/`), the threshold register and the evidence standard (`references/`), and the sample data and prompts (`examples/`).
- Skills resolve shared files as `../local-ads-shared/...`. Install the shared folder next to the skills or the paths break.
- Every number that decides an action lives in `references/thresholds.md`. Cite the T-ID. Do not copy the number into an answer without the T-ID.
- Supported surface is Claude Code. A single skill folder uploaded alone to claude.ai loses the shared helpers and thresholds.

## Choosing a skill

| User says | Start with |
|---|---|
| "What does a booked job cost" | `cost-per-booked-job-local-ads` |
| "Which campaign books", "leads come in but nobody books" | `lead-to-booked-by-campaign-local-ads` |
| "Are our calls any good" | `call-quality-by-campaign-local-ads` |
| "Google and the CRM disagree" | `ad-platform-vs-crm-lead-check-local-ads` |
| "Ads show outside my area" | `service-area-spend-check-local-ads` |
| "Can we scale", "raise the budget" | `scale-or-hold-decision-local-ads`, after skills 1, 2, 3, 4, 5, and 13 (add 11 for tracking and 19 for brand). With no lead CRM, skills 2 and 4 can run on tagged files: the call-tracker bridge for a phone-led campaign, and the Meta lead download for a Meta campaign. When those meet T03 and T05, `approval_needed` is reachable. When a file is missing the result is `needs_data` or `hold`. Name the prerequisite: start lead-level source capture |
| "Weekly report" | `weekly-local-ads-readout-local-ads`, following the Monday routine in `local-ads-shared/examples/copy-paste-prompts.md` |
| "Calls are not tracked" | `call-tracking-audit-local-ads` |
| "Form submissions look wrong" | `form-lead-event-audit-local-ads` |
| "Upload booked jobs to Google" | `offline-conversion-import-check-local-ads` |
| "Conversions look wrong" in Google Ads | `google-ads-conversion-audit-local-ads` |
| "Leads have no source" | `utm-and-click-id-check-local-ads` |
| "Ads run when nobody answers" | `ad-schedule-vs-answer-rate-local-ads` |
| "Page does not match the ad" | `ad-to-page-promise-match-local-ads` |
| "Review my page" | `local-landing-page-review-local-ads` |
| "Form is too long" | `contact-form-friction-review-local-ads` |
| "Phone number on mobile" | `mobile-click-to-call-check-local-ads` |
| "Junk search terms" | `search-term-intent-filter-local-ads` |
| "Brand is carrying results" | `brand-vs-non-brand-split-local-ads` |
| "Meta leads are junk" | `meta-lead-form-quality-check-local-ads` |
| "Very few booked jobs", a small account | `weekly-local-ads-readout-local-ads`, which defaults to small account mode (T07). `cost_per_job` and `call_quality` take `--window-days 90` and `--pool`; weekly rows also need `--row-days 7` in `cost_per_job`; `lead_to_booked` and `meta_lead_quality` take `--pool` but not `--window-days`; the other helpers take neither, so pre-filter the file to 90 days |

When the request does not map to one skill, run `cost-per-booked-job-local-ads` first and follow its route.

## Judging a local lead-generation account

- Success is a booked job confirmed by the CRM or booking system. A platform conversion, a call, and a form fill are earlier events, not outcomes.
- A booked job has a lag. Count a lead in a booked rate only when it is old enough to have booked (T02). Recent leads are immature, not failed. Long cycles such as roofing, implants, listings, and law-firm consultations need a longer stated lag.
- Judge channels on cost per booked job against gross profit per job (T06), not on cost per lead.
- Brand search can hold a large share of booked jobs (T09). Judge new demand on the non-brand line.
- Calls need answering. A low answer rate (T21) or a schedule leak (T23) is a handling problem first, not an ad problem.
- Compare an account with its own history. This pack ships no outside benchmarks.
- An ecommerce or SaaS account judges on other outcomes. Do not apply this pack's logic to those. Say so and stop.
- Performance Max and Advantage+ campaigns may hide term and placement detail. Check what the current screens show. Mark that spend `needs_data` when no report exists, rather than estimating it.
- When many booked jobs have no source (T08), report `blended_media` as the headline and say how many jobs are unattributed. A blank channel or campaign is read as `unattributed`. Referral, repeat, organic, and Google Business Profile jobs are not paid and stay out of it.
- Helpers that read money take `--decimal-comma` for values like `1.200,50`, and a semicolon file with such a cell turns it on by itself. `cost_per_job`, `lead_to_booked`, `search_terms`, `meta_lead_quality`, `brand_split`, `schedule_answer`, and `service_area` accept the flag. `call_quality` and `click_id_check` read no money, so they need none. `lead_reconcile` reads counts and accepts the flag without effect.
- `lead_to_booked` takes `--from` and `--to`, both inclusive, to count the leads of one cohort week. It prints a `lead_window:` line when either is set.
- `lead_to_booked` reads an optional `existing_patient` (or `exclude`) column. Rows marked yes are left out of every figure and counted on an `excluded:` line, which prints only when the column exists. A call-tracker export must have existing-patient and repeat calls removed or marked, because a blank booked date means not booked. If they cannot be separated, call the rate a floor and tag it `hypothesis`. `call_quality` reads `lead_date` for `--window-days` when `call_date` is missing.

## Live-action boundary

- Never change a campaign, budget, bid, conversion action, tag, page, price, or form.
- Never upload conversions or send events.
- Never paste or request customer personal data. Ask for exports with names, emails, and phone numbers removed.
- For clinics and practices, prefer weekly counts per source over per-patient rows, drop exact dates where a weekly count works, and tell the user to check local health-privacy rules (HIPAA in the US, for example) before pasting patient-level files.
- Every recommendation ends in `approval_needed`, `hold`, `monitor`, or `needs_data`, as defined in `references/output-standard.md`.
- If an input is missing, stop that finding, name the missing input, return `needs_data`, and do not estimate. A count below a volume floor returns `needs_data` (T01), except a junk term under its click floor, which stays `monitor` (T19).

## Using the helpers

- `<skill-dir>` means the folder that holds the `SKILL.md` you are following. Run a helper in this form, with every path quoted:
  `python3 "<skill-dir>/../local-ads-shared/scripts/cost_per_job.py" "<absolute path to your CSV>"`
- Helpers use the standard library and no network, and they leave input files unchanged.
- Money columns may carry commas, spaces, and a currency symbol. Date columns may carry a time; `MM/DD/YYYY` dates need `--us-dates`. Semicolon-separated files and differently cased or dashed headers are read as they are, and an error lists the headers it found.
- A missing, blank, or non-numeric value exits with code 2 and a `needs_data` message. Do not fill the gap with an assumption. Ask for the data.
- Build the helper CSV from the raw exports the user attached, show it, and ask the user to confirm it before you run the helper. Skip that confirmation only when `client_profile.md` records a column mapping with a "Column mapping confirmed" date and the export headers match it. Then say which mapping you used and run the helper.
- Blank CSV headers for each helper that reads a file are in `local-ads-shared/templates/`. Helpers are `cost_per_job`, `lead_to_booked`, `call_quality`, `lead_reconcile`, `service_area`, `schedule_answer`, `brand_split`, `search_terms`, `meta_lead_quality`, and `click_id_check`. `client_profile.md` in the same folder holds the per-client facts no export carries, such as booking lag, booked-job definition, gross profit per job, brand terms, and staffed hours. Ask for it before you ask for those facts one by one.
- `scripts/validate-skills.py` checks the skills. `scripts/selftest.py` checks the helpers. `scripts/verify_install.sh` checks an install.

## Changing the pack

Add a skill by copying a folder, renaming it with the `-local-ads` suffix, and updating the count in `README.md`, `CHANGELOG.md`, and the `verify_install.sh` call. Add its prompt to `local-ads-shared/examples/copy-paste-prompts.md` under a heading that matches its title. Run the validator and the self-test before you commit.
