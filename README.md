# Local Business Ads Claude Skills

Full guide: [20 Free Claude Skills for Local Business Ads](https://adlume.co/blog/local-business-ads-claude-skills/) on the AdLume blog.

Twenty Claude Skills for the most common problems of a local business that buys leads with Google Ads and Meta Ads:

- Platforms count calls and form fills, but few become booked jobs.
- Junk leads fill the CRM: spam, job seekers, out-of-area, wrong service.
- Calls go unanswered during the hours the ads run.
- Spend leaks outside the service area.
- Landing pages hide the phone number or the area served.
- Meta instant forms bring cheap leads that never book.

Each skill reads an export from your ad account, your CRM, or your call tracking tool, and says what to fix. None of them changes anything. Every output ends in a recommendation that a human approves.

**Who this is for:** owners of clinics (dental, physio, beauty), home and trade services (plumbing, HVAC, cleaning, roofing), real estate teams, and law firms, plus the in-house marketers, agencies, and freelancers who run their ads. Skills and thresholds are the same for all of them.

Open source, MIT licensed. No live account access is needed.

A booked job is the outcome that counts: a kept or booked appointment for a clinic, a booked job or estimate for home services, a booked viewing or signed listing for real estate, a signed engagement or a held consultation for a law firm. Say which one you count and keep it fixed. A call, a form fill, and a platform conversion are earlier events.

If you have fewer than 20 booked jobs per channel (T01), you get: a 90-day window, same-platform and same-intent campaigns pooled into one line labeled `pooled` (T07), and `needs_data` on any line still below the floor. Most small accounts live here, so this is the normal path. Weekly Local Ads Readout leads with it.

## What is inside

- 20 skills, one folder each, named `<job>-local-ads`.
- 10 Python helpers (standard library only, no network) for the jobs where a model should not eyeball arithmetic: cost per booked job, lead-to-booked cohorts, call quality, platform versus CRM leads, service area spend, ad schedule versus answer rate, brand versus non-brand, search term intent, Meta lead form quality, and click ID capture.
- One shared folder, `local-ads-shared`, with the threshold register, the evidence standard, the data-export guide, sample data, and copy-paste prompts.

## Install

```bash
git clone https://github.com/mardab96/local-business-ads-claude-skills.git
mkdir -p ~/.claude/skills
cp -r local-business-ads-claude-skills/*local-ads local-business-ads-claude-skills/local-ads-shared ~/.claude/skills/
```

Restart Claude Code. Skills call their helpers through `../local-ads-shared/`, so copy the shared folder with them.

Supported surface: Claude Code on macOS and Linux. On Windows, use WSL. Native Windows is untested: use `python` or `py -3` for `python3`, and `%USERPROFILE%\.claude\skills` for the skills folder. Uploading a single skill folder to claude.ai breaks the shared helpers and threshold reads, because each skill looks for `../local-ads-shared/`.

To check the install end to end in a throwaway home folder, run `sh local-business-ads-claude-skills/local-ads-shared/scripts/verify_install.sh local-business-ads-claude-skills 20`. It prints a line that starts with PASS.

## How to use a skill

1. Export the data the skill asks for. `local-ads-shared/references/getting-your-data.md` shows where each export lives.
2. Attach the file to Claude and name the skill, for example: "Use Cost Per Booked Job. Attached: channel spend and booked jobs for October."
3. Read the verdict labels. `confirmed` means supplied evidence settles it. `needs_data` means something is missing, and the skill tells you what.

Ready-made prompts for all 20 skills are in `local-ads-shared/examples/copy-paste-prompts.md`, which ends with a one-page Monday routine: exports in a fixed order, then one prompt. Blank CSV headers for the helpers that read a file are in `local-ads-shared/templates/`.

## Start here

| # | Skill | You give it | It tells you |
|---|---|---|---|
| 1 | Cost Per Booked Job | Spend and booked jobs by channel (CSV) | What each channel pays for one booked job, blended and per channel |
| 2 | Lead To Booked By Campaign | Leads with lead and booked dates (CSV) | Which campaigns turn leads into booked jobs, on matured leads only |
| 3 | Call Quality By Campaign | Call log with duration and answered (CSV) | Which campaigns bring calls that get answered and last |
| 4 | Ad Platform vs CRM Lead Check | Platform leads and CRM leads by source (CSV) | Where the two numbers disagree and why |
| 5 | Service Area Spend Check | Location report and your area list (CSV) | How much spend lands outside the area you serve |
| 6 | Scale Or Hold Decision | Outputs of skills 1 to 5 and 13, plus tracking and learning evidence | Whether a budget increase is supported |
| 7 | Weekly Local Ads Readout | A week of exports and the change log | A readout for the owner or the client, in small account mode when volume is thin |
| 8 | Call Tracking Audit | Call settings screenshots and a call export | Whether calls from ads are tracked and counted once |
| 9 | Form Lead Event Audit | Tag screenshots and two counts | Whether the form event fires once, on success |
| 10 | Offline Conversion Import Check | Leads with click IDs and booked dates (CSV) | How many booked jobs can be sent back to Google Ads |
| 11 | Google Ads Conversion Audit | Conversion settings screenshots | Which actions bid on real leads and which are noise |
| 12 | UTM and Click ID Check | Leads with source, UTM, and click IDs (CSV) | Where source and click IDs get lost |
| 13 | Ad Schedule vs Answer Rate | Spend and answered calls by hour block (CSV) | Hours that pay for calls nobody answers |
| 14 | Ad to Page Promise Match | Ad text and landing page text | Broken promises between ad and page |
| 15 | Local Landing Page Review | Page text and a phone screenshot | What a local visitor cannot find on the page |
| 16 | Contact Form Friction Review | Field list and form screenshots | Fields and steps to cut or test |
| 17 | Mobile Click to Call Check | Phone screenshots and page text | Whether a visitor can call in one tap |
| 18 | Search Term Intent Filter | Search terms export (CSV) | Job seekers, DIY, wrong-service, and out-of-area terms |
| 19 | Brand vs Non-Brand Split | Spend and booked jobs by segment (CSV) | What new demand really costs |
| 20 | Meta Lead Form Quality Check | Form-level leads, spam, reached, and booked (CSV) | Which forms bring real leads, not only cheap ones |

All 20 work from a pasted export, a screenshot, or page text. None needs live access to an account.

## Quick start packs

- **Is paid working?** Run 1, 2, 4, then 7. Run 6 only if a budget move is on the table. If many leads have no source, per-campaign results will say `unattributed`. Use `blended_media` (all media spend over paid and unattributed booked jobs) as the headline. Keep referral, repeat, and mixed-source jobs out of it, and fix capture (run 12). No lead CRM (clinic booking software)? Put new patients with no source on `nosource_mixed`, not `unattributed`; see `local-ads-shared/references/getting-your-data.md`, "Paid rows without a CRM".
- **Can I raise the budget?** Run 1, 2, 3, 4, 5, and 13, then 6. Skill 6 reads the outputs of all six. Add 11 for the tracking evidence, and 19 if brand campaigns carry booked jobs.
- **Fix measurement.** Run 8, 9, 11, 12, then 10.
- **Fix the phone.** Run 3, 13, then 17.
- **Fix junk leads.** Run 18, 5, 20, then 16.
- **Fix the page.** Run 14, 15, 16, then 17.
- **Weekly rhythm.** Run 7 on Monday (the Monday routine in the prompts file), and 6 before any budget change.
- **No CRM?** The first readable booked rate waits on two things: the booking delay (T02) and enough leads per source (T03). That takes several weeks of front-desk tagging, longer on a thin account. From the first tagged week you get a best case (`mixed_bound`) and a ceiling (the tagged paid rows). Before any tagging you get only the best case. Both are still a real answer.

## Agency week

For an agency or a consultant with several clients, run the Monday routine once per client.

1. Make one folder per client, with a dated subfolder for the week, such as `acme-plumbing/2026-11-16/`.
2. Use the same file names in every folder. Names from `local-ads-shared/templates/` work, such as `cost_by_channel.csv`, `lead_to_booked.csv`, and `call_log.csv`. Fill `local-ads-shared/templates/client_profile.md` once per client and keep a copy in each client folder. It holds the booking lag, booked-job definition, gross profit per job, brand terms, staffed hours, service area, time zone, and currency, so you do not retype them each week.
3. Give Claude one prompt that loops over the folders: "For each client folder, run Weekly Local Ads Readout on its files and write one readout per client."
4. Read each readout on its own. Never add or average numbers across clients.
5. Keep the weekly load small. Per client, the minimum is three files: the 90-day spend and booked jobs file, one row per channel per week, with booked jobs counted by booked date and joined from the CRM or booking software (`local-ads-shared/templates/small_account.csv`); the change log for the week; and the call log summary if calls matter to that client. For the monthly note, make the spend and booked jobs file 120 days long. Add the CRM lead export, the platform campaign tables, and the monthly files (hour blocks, locations, search terms) only when a finding needs them. A client with fewer booked jobs than the T01 floor in 90 days gets `needs_data` for its own cost, and the pooled line stands in.
6. Keep last week's readout in each client folder. Skills hold no history between runs, so attach it, and the readout can compare this week with the last.

## What they do not do

- They do not change campaigns, budgets, bids, tags, pages, prices, or forms.
- They do not promise results.
- They do not treat a platform conversion, a call, or a form fill as a booked job or as profit.
- They do not give legal advice on call recording or consent.

## Thresholds

Every numeric rule lives in `local-ads-shared/references/thresholds.md`, with a unit and a tag: `[heuristic]` is this pack's working rule, `[platform guidance]` is a number the platform documents, with its source and the date it was checked. Skills cite a T-ID, so you change a rule in one place.

## FAQ

**Does it work for Performance Max or Advantage+?** Partly. Cost per booked job by campaign still works. For search terms and placements, check what the current Google Ads and Ads Manager screens show for that campaign. If a search terms report exists, Search Term Intent Filter reads it. If it does not, that spend is `needs_data` and the skill does not estimate it.

**Does it work for ecommerce or SaaS accounts?** No. A skill says so and stops.

**What if I have few booked jobs?** Below the T01 floor a skill returns `needs_data`. Small account mode (T07) widens to 90 days and pools same-platform, same-intent campaigns. `cost_per_job.py` and `call_quality.py` take `--window-days 90` and `--pool`. A file of weekly rows also needs `--row-days 7` in `cost_per_job.py`. `lead_to_booked.py` and `meta_lead_quality.py` take `--pool` but not `--window-days`, so give them the 90-day file. `brand_split.py`, `schedule_answer.py`, `service_area.py`, and `search_terms.py` take neither, so cut the export to the last 90 days yourself. Weekly Local Ads Readout uses this path by default.

**Can I judge one week of leads?** Yes. `lead_to_booked.py` takes `--from` and `--to`, both inclusive, and prints a `lead_window:` line to confirm the range. Weekly Local Ads Readout uses them for its booked column.

**My jobs take months to close.** State a longer booking lag (T02). A roof replacement, an implant case, or a property listing needs a longer lag than a drain clearance. Leads younger than the lag are immature, not lost.

**Is a low brand cost real?** Not on its own. Brand and retargeting lines reach people who already knew you, so they can look cheap without adding jobs. Scale Or Hold Decision will not rank or scale one on its cost alone.

**Does it cover Google Business Profile, Local Services Ads, or SEO?** Not covered. This pack reads Google Ads, Meta Ads, your site and offer, and tracking.

**What about Apple Search Ads, TikTok, LinkedIn Ads, or Amazon?** Not covered. You can feed spend from another channel through a spend CSV, but the pack has no checks specific to it.

**I manage several clients.** Run Weekly Local Ads Readout once per client. Keep each client's numbers separate, and never add or average them across clients.

**Can a clinic or practice use it?** Yes, with care. Prefer weekly counts per source over per-patient rows, and drop exact dates where a weekly count works. Check your local health-privacy rules before you paste a patient-level file into an AI tool. HIPAA in the US is one example. `local-ads-shared/references/getting-your-data.md` has a recipe for clinics with no lead CRM.

**Windows?** See the install note above.

## Next step

These skills judge a snapshot you export by hand. Lumy is an AI agent that manages your ad campaigns in Slack. He works on the same areas: your site and offer, tracking, Google Ads, and Meta Ads. He connects to your Google Ads and Meta Ads accounts, checks them every 30 minutes, 24/7, and every change needs your approval.

Start a 7-day free trial of Lumy: https://app.adlume.co

Card required. 7 days free, then $89 a month or $828 a year. Cancel anytime.

## License

MIT. See `LICENSE`. Changes are in `CHANGELOG.md`. Notes for agents are in `AGENTS.md`.
