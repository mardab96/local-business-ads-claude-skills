# Copy-paste prompts

One prompt for each of the 20 skills. Run them in Claude Code after the documented install. Replace the bracketed parts, and attach the files or give an absolute path, such as `~/.claude/skills/local-ads-shared/examples/data/cost_by_channel.csv`.

Helpers run from the skill's own folder. Each `SKILL.md` gives the command in this form, where `<skill-dir>` is the folder that holds that `SKILL.md`:

```text
python3 "<skill-dir>/../local-ads-shared/scripts/cost_per_job.py" "<absolute path to your CSV>"
```

Quote every path, so folders with spaces still work. Remove customer names, emails, and caller phone numbers from every file before you attach it. Your business's own ad and tracking numbers are not personal data, so give those in full when a prompt asks. If a prompt says "run the helper", the skill supplies the exact command. Money columns may carry commas and a currency symbol, date columns may carry a time, and files separated by semicolons are read as they are. Money written with a decimal comma ("1.200,50") needs the `--decimal-comma` flag on the helpers that read money, and a semicolon file with such a cell turns it on by itself.

Blank CSV templates for the helpers that read a file are in `local-ads-shared/templates/`. Find the weekly routine in the last section, "Monday routine".

A booked job means a kept or booked appointment (clinic), a booked job or estimate (home services), a booked viewing or signed listing (real estate), or a signed engagement or held consultation (law firm). Say which one you count.

## Cost Per Booked Job

```text
Use Cost Per Booked Job for local ads.
Attached: CSV with channel, spend, booked_jobs for [dates], currency [USD]. Booked jobs come from [CRM or booking system].
Gross profit of one job: [amount or unknown]. Extra non-media cost for the period: [amount or none].
Booked jobs with an unknown source: [count or none]. If I have no lead CRM: tagged booked calls on the Google Ads tracking numbers, booked website forms with a click ID or paid UTM, and the booked rows of the Meta lead download, counted per week.
Run the helper and return cost per booked job per channel and blended, the volume labels, and what to check next. If a channel has too few booked jobs, use a 90-day window and pool same-platform, same-intent campaigns (small account mode), and say what is pooled.
```

## Lead To Booked By Campaign

```text
Use Lead To Booked By Campaign for local ads.
Attached: CSV with campaign, lead_date, booked_date, one row per lead, and a spend CSV with campaign, spend.
Export date: [YYYY-MM-DD]. Booking lag for this service: [days].
Run the helper with --as-of and --spend.
Return booked rate on matured leads per campaign, the immature count, cost per booked job, the weak campaigns, and the checks to run before any change.
```

## Call Quality By Campaign

```text
Use Call Quality By Campaign.
Attached: CSV with campaign, duration_seconds, answered, one row per call, for [dates]. Caller numbers removed.
Minimum call length set in the Google Ads call action: [seconds or unknown].
Run the helper.
Return answered rate and the share of answered calls that reach the duration floor per campaign, the labels, and the likeliest reasons in order.
```

## Ad Platform vs CRM Lead Check

```text
Use Ad Platform vs CRM Lead Check.
Attached: CSV with source, platform_reported, crm_leads for the same dates [dates], time zone [tz]. Platform actions counted: [list]. CRM records counted: [list]. If I have no lead CRM: crm_leads is the calls in my call tracker per source, or the rows in the Meta lead download minus spam.
Run the helper.
Return each source's label, the likeliest reasons in order, and what data would confirm them.
```

## Service Area Spend Check

```text
Use Service Area Spend Check.
Attached: a location report CSV with location, spend, and optionally clicks, leads, booked_jobs, plus a CSV with one column, location, listing every place I serve. Date range [dates].
Location setting in the campaign, as the current screen labels it: [the option shown, or unknown].
Run the helper.
Return spend by class, the threshold verdict, the top out-of-area places, whether out-of-area places still book, and approval-ready fixes.
```

## Scale Or Hold Decision

```text
Use Scale Or Hold Decision for [campaign].
Attached: outputs from Cost Per Booked Job, Lead To Booked By Campaign, Ad Platform vs CRM Lead Check, Call Quality By Campaign, Ad Schedule vs Answer Rate, and Service Area Spend Check, plus a screenshot of the campaign's learning or bid status, and the primary conversion and click counts for the last two comparable weeks (or a Google Ads Conversion Audit).
Gross profit per job: [amount]. Proposed budget step: [percent]. Last budget change: [date]. Can the team take more jobs: [yes, no, unknown].
Return the gate table, the first failed gate, the where-the-next-budget-goes table, and an approval-ready step or a hold with its prerequisite.
```

Minimum set, when I have only some of the files:

```text
Use Scale Or Hold Decision for [campaign] with only these files: Cost Per Booked Job output, Lead To Booked By Campaign output, and a screenshot of the campaign's learning or bid status.
Gross profit per job: [amount]. Proposed budget step: [percent]. Last budget change: [date]. Can the team take more jobs: [yes, no, unknown].
Run the gates that these files can settle. Return "cannot evaluate" for every gate that needs a file I did not attach, and name the file. Return the verdict, the first failed gate, and what to collect next.
```

## Weekly Local Ads Readout

```text
Use Weekly Local Ads Readout.
Week: [dates]. Comparison: [dates]. Time zone: [tz]. Goal: [cost per booked job target or booked jobs per week].
Attached: Google Ads and Meta Ads exports, a CRM export of the last 90 days of leads with lead date, booked date, and source or campaign, a 90-day spend and booked jobs file by channel with a date column, call log summary, the change log, tracking notes.
Write a client-ready or owner-ready readout: scorecard with booked jobs from the latest matured cohort under the booking lag, tracking health, what changed, at most three actions with owners, and data gaps. Take cost per booked job only from the cost helper on matching dates or from the 90-day pooled line, never from one week's spend over another week's jobs. Give the answered rate with its call count. Use small account mode when a source is below the volume floor. For several clients, give one readout per client and a roll-up with no summed numbers.
```

## Call Tracking Audit

```text
Use Call Tracking Audit.
Attached: screenshots of the Google Ads call asset, the call conversion action settings, and the call tracking tool's number pool and source settings. A 30-day call export with campaign, duration, answered, and no caller numbers. Business numbers shown on ads and on the page, and the tracking number for each source, all in full.
Return a pass or fail per check, the double counting risk, and approval-ready fixes.
```

## Form Lead Event Audit

```text
Use Form Lead Event Audit.
Attached: a screenshot of the form event trigger, the form page and thank-you page URLs, the platform's form event count and the CRM's form lead count for [dates], time zone [tz].
Return where the event fires, the counting setting, the event to CRM ratio, and the test to run first.
```

## Offline Conversion Import Check

```text
Use Offline Conversion Import Check.
Attached: CSV with lead_date, source, gclid, booked_date, one row per lead, plus fbclid or meta_lead_id for Meta leads, and utm_source if I have it. Export date [YYYY-MM-DD]. No customer names, emails, or phone numbers.
Run the helper with --as-of.
Return the click ID capture share, how many booked Google leads could be imported today, how many are too old or have no ID, and what blocks an import.
```

## Google Ads Conversion Audit

```text
Use Google Ads Conversion Audit.
Attached: screenshots of Goals, Conversions, Summary, each action's settings page, the campaign list with conversion goals, and conversion counts for the last 30 days.
Business goal: [booked call, form lead, or booking].
Return each action's role, the counting setting, duplicates, primary actions that are noise, and approval-ready edits.
```

## UTM and Click ID Check

```text
Use UTM and Click ID Check.
Attached: CSV with lead_date, source, gclid, booked_date, utm_source, one row per lead, plus fbclid or meta_lead_id for Meta leads. Export date [YYYY-MM-DD]. Google Ads final URL suffix and Meta URL parameters, as text. Naming rule I want: [rule].
Run the helper with --as-of.
Return the capture share per platform, every spelling of the UTM source, the entry paths that likely drop values, and a naming proposal for approval.
```

## Ad Schedule vs Answer Rate

```text
Use Ad Schedule vs Answer Rate.
Attached: CSV with bucket, spend, calls, answered, one row per hour block, for [dates], time zone [tz]. Phone staffed [hours]. Outside those hours calls go to [voicemail, service, or unknown].
Run the helper.
Return low-answer blocks, the share of spend in them, the verdict, and options ranked by effort for a named decision maker.
```

## Ad to Page Promise Match

```text
Use Ad to Page Promise Match.
Attached: exact ad text for [campaign] with the keyword or audience, the final URL, the page text as copied, and a phone screenshot of the first screen.
Offer terms: [estimate, price, hours, area].
Return a promise list marked matched, partial, missing, or contradicted, ranked mismatches, and whether to change the ad or the page.
```

## Local Landing Page Review

```text
Use Local Landing Page Review.
Attached: the page text of [URL] in order, a phone screenshot of the first screen, the ad that sends traffic, the main action I want, and the proof I can show.
Return first-screen findings, phone, proof, offer, and speed checks, and fixes ranked by effort. Use supplied facts only.
```

## Contact Form Friction Review

```text
Use Contact Form Friction Review.
Attached: phone screenshots of the form steps and the confirmation, the field list with required or optional, and the spam share in my CRM if I know it.
Return required fields against the limit, which fields can wait, the phone field check, and a proposed test with a check date after volume and the booking lag.
```

## Mobile Click to Call Check

```text
Use Mobile Click to Call Check.
Attached: a phone screenshot of the first screen and one after scrolling, the page text near the number, the business's number on the ad and on the page, and the number the call tracking tool assigns to that source, all in full. A PageSpeed result if I have one, marked field or lab.
Return whether the number is tappable on the first screen, the sticky button check, target size, number match, and fixes ranked by effort.
```

## Search Term Intent Filter

```text
Use Search Term Intent Filter.
Attached: CSV with search_term, clicks, spend, conversions from the Google Ads search terms report for [dates].
Services I do not sell: [list]. Places I do not serve: [list]. Target cost per lead: [amount]. Conversion lag has passed: [yes or no]. If a campaign is Performance Max, I have attached its search terms report: [yes or no].
Run the helper.
Return intent classes, negative keyword candidates for approval with evidence, waste review terms, and converting terms to look at first.
```

## Brand vs Non-Brand Split

```text
Use Brand vs Non-Brand Split.
Attached: CSV with segment (brand or non_brand), spend, booked_jobs for [dates]. My brand terms: [list]. Competitor terms are labeled non_brand.
Run the helper.
Return cost per booked job per segment, whether brand carries the result, and what the blend hides.
```

## Meta Lead Form Quality Check

```text
Use Meta Lead Form Quality Check.
Attached: CSV with form, spend, leads, spam_or_invalid, reached, booked_jobs for [dates], leads old enough to book. Booking lag used: [days]. If I have no lead CRM: the Meta instant-form lead download with my front desk's spam_or_invalid, reached (spoke to the lead), and booked yes/no columns, names, emails, and phones deleted, counted per form.
Run the helper.
Return labels per form, cost per booked job per form, and which check to run first. Treat form design as a hypothesis.
```

## Monday routine

One page, in two parts. Part one is a one-time setup, needed only if you have no lead CRM. Part two is the list of exports you pull each Monday.

### First week setup (once, no lead CRM)

- Call tracker: the front desk tags every tracked call as booked (a new patient or new job was booked), existing patient or repeat caller, or neither. Existing-patient and repeat rows are deleted before export, or kept and marked yes in an `existing_patient` column. Only new-patient calls count as leads.
- Meta instant forms: the front desk fills `spam_or_invalid`, `reached` (spoke to the lead), and `booked` as yes or no on the lead download, then deletes names, emails, and phones.
- Website forms: each lead keeps its `gclid` or paid UTM, and the front desk marks the ones that booked.
- Booking software: each new patient is asked how they found you, with a fixed list of answers, so new patients per source per week can be counted.
- Fill `local-ads-shared/templates/client_profile.md` once: booking lag, booked-job definition, gross profit per job, service area, time zone, and currency.

### Weekly exports

Pull the exports in this order, with the same end date, time zone, and currency for every file. Files that cover 90 days and files that cover two weeks end on the same day. Then paste one prompt.

1. CRM or booking system: leads for the last 90 days with lead date, booked date, and source or campaign, so the latest matured week can be counted. Remove customer names, emails, and phone numbers. With no lead CRM (a clinic or practice with booking software only), use the tagged files from the setup instead: calls the front desk marked booked on the Google Ads tracking numbers, booked website-form leads that carry a `gclid` or paid UTM, the Meta lead download with the `spam_or_invalid`, `reached`, and `booked` columns filled in (see the Meta Lead Form Quality Check prompt), and new patients per source per week from the booking software for the `google_mixed`, `facebook_mixed`, and `nosource_mixed` rows. Then the cohort line is `needs_data`, and the pooled line carries the readout. If the front desk marks booked calls in the call tracker, also export 90 days of calls as `campaign`, `lead_date`, and `booked_date` (filled for booked calls only), with no caller numbers and with existing-patient and repeat calls removed or marked in `existing_patient`. That gives a phone-lead booked rate. If new-patient calls cannot be separated, it is a floor, not a rate.
2. Call tracking: calls for the same two weeks with campaign, duration, and answered.
3. Google Ads: spend by campaign for the last 90 days with a date column (weekly rows dated by the first day of the week are enough; the prompt below then adds --row-days 7), and the campaign table for the last two weeks (cost, clicks, conversions).
4. Meta Ads Manager: the same, with the attribution setting visible.
5. Claude builds the 90-day spend and booked jobs file. You do not build it. Claude uses items 1, 3, and 4, as the prompt below says: booked jobs per channel per week by booked date, the day the job was booked, not the lead date, in `booked_jobs` on that channel's row beside the spend for the same channel and week, with the week's first day in `date` (`local-ads-shared/templates/small_account.csv`). Claude uses the same rule on every row, including the no-CRM paid rows, and shows you a short check and then the file before it runs anything.
6. Each platform's change history for the week.
7. Optional, once a month: the hour-block table, the location report, and the search terms report.

Then run this one prompt:

```text
Use Weekly Local Ads Readout for [account], week [dates], compared with [dates], time zone [tz], currency [USD].
Attached: the exports above in that order, the change log, and client_profile.md (from local-ads-shared/templates/client_profile.md).
First, build the 90-day spend and booked jobs file from the leads export and the spend exports, in the `small_account.csv` layout, one row per channel per week, with booked jobs counted by booked date. Show me a short check first: total spend per channel against each platform's own total for the same dates, booked jobs per channel against my tagged counts, and any row you had to guess. Then show the file and wait for my yes before you run anything. Then run Cost Per Booked Job (the 90-day pooled line, with --window-days 90, --as-of, and --row-days 7 if the rows are weekly) and Lead To Booked By Campaign (with --as-of, and --from and --to set to the latest matured lead week) on the attached files. Name the matured lead week and the pooled line in the readout, and use small account mode for any channel with too few booked jobs. If I have no lead CRM, build `google_ads` and `meta_leadform` rows from the no-CRM paid rows, put practice-software Google and Facebook counts, and patients with no source, on `google_mixed`, `facebook_mixed`, and `nosource_mixed` rows only for jobs not already on a paid row, and report the mixed_bound line as a best case, with the paid per-channel costs as the ceiling. Skip Lead To Booked By Campaign for form leads and report that cohort line as needs_data with the reason "no lead-level booked date". If my front desk marks booked calls in the call tracker, run Lead To Booked By Campaign on the call export for a phone-lead line, labeled "phone leads, front-desk tags". Use the pooled line for cost.
Then write the readout: scorecard, tracking health, what changed, at most three actions with owners, and data gaps.
If I want more budget this week, stop and run Scale Or Hold Decision instead, using the optional files from item 7.
```

Monthly client variant. Run it once a month for each client, from the same files:

```text
Use Weekly Local Ads Readout in its monthly client version for [client], month [dates], compared with the month before, time zone [tz], currency [USD].
Attached: the 120-day CRM leads export (or weekly new-patient counts by referral source), the 120-day spend and booked jobs file by channel, the change log for the month, and client_profile.md (from local-ads-shared/templates/client_profile.md).
Give the scorecard over 30 days or the 90-day pooled line, one trend line of the pooled cost per booked job against a month earlier with each booked-job count, tracking health, what changed, and at most three actions with owners and approval flags. Keep this client's numbers apart from every other client.
```
