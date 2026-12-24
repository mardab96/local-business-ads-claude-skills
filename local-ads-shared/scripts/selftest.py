#!/usr/bin/env python3
"""Self-test for the local-ads-shared helpers.

Runs every helper on the sample CSVs and on edge cases, and checks the output.
Needs only the Python 3 standard library. Writes temporary files only in the
system temp folder.
"""
import csv
import datetime
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "examples", "data")
TEMPLATES = os.path.join(HERE, "..", "templates")


def run(script, *args):
    result = subprocess.run(
        [sys.executable, os.path.join(HERE, script), *args],
        capture_output=True,
        text=True,
    )
    return result.returncode, result.stdout, result.stderr


def sample(name):
    return os.path.join(DATA, name)


def temp_csv(text):
    handle = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    handle.write(text)
    handle.close()
    return handle.name


FAILURES = []


def check(name, condition, detail=""):
    if condition:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name} {detail}")
        FAILURES.append(name)


def example_block(skill):
    path = os.path.join(HERE, "..", "..", skill, "SKILL.md")
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    section = text.split("## Practical example", 1)[1]
    start = section.index("```text") + len("```text")
    return section[start:section.index("```", start)].splitlines()


def cost_checks():
    code, out, _ = run("cost_per_job.py", sample("cost_by_channel.csv"), "--extra-cost", "1800", "--gross-profit-per-job", "420")
    check(
        "cost sample with gross profit",
        code == 0
        and "google_search_nonbrand\t9600.00\t38\t252.63\t52.7%\t46.3%\tok\t60.2%\treview" in out
        and "google_pmax\t3000.00\t9\t333.33\t16.5%\t11.0%\tinsufficient_volume\tn/a\tneeds_data" in out
        and "blended_with_extra_cost\t20000.00\t82\t243.90" in out,
        out,
    )
    code, out, _ = run("cost_per_job.py", sample("cost_by_channel.csv"))
    check("cost sample without gross profit has no T06 column", code == 0 and "T06_verdict" not in out and "blended_media\t18200.00\t82\t221.95" in out, out)

    small = sample("small_account.csv")
    pool = "meta_leadform=meta_leadform_a,meta_leadform_b"
    window = ["--window-days", "90", "--as-of", "2026-11-16"]
    code, out, _ = run("cost_per_job.py", small, *window, "--pool", pool)
    check(
        "cost pool and window",
        code == 0
        and "window:\t2026-08-19..2026-11-16 (90 days)" in out
        and "meta_leadform\t6600.00\t21\t314.29\t44.0%\t42.9%\tpooled" in out
        and "pool:\tmeta_leadform = meta_leadform_a, meta_leadform_b" in out,
        out,
    )
    code, out, _ = run("cost_per_job.py", small, *window)
    check("cost without a pool leaves ad sets thin", code == 0 and "meta_leadform_a\t3600.00\t10\t360.00" in out and "pooled" not in out, out)
    check("cost window with full coverage has no coverage_note", "coverage_note" not in out, out)
    weeks = "channel,spend,booked_jobs,date\n" + "".join(
        "search,100,1,%s\n" % (datetime.date(2026, 7, 6) + datetime.timedelta(days=7 * i)).isoformat() for i in range(13)
    )
    path = temp_csv(weeks)
    code, out, _ = run("cost_per_job.py", path, "--window-days", "90", "--as-of", "2026-10-04")
    check("cost weekly rows dated by week start lose the straddling week by default", code == 0 and "search\t1200.00\t12" in out, out)
    code, out, _ = run("cost_per_job.py", path, "--window-days", "90", "--as-of", "2026-10-04", "--row-days", "7")
    check(
        "cost --row-days 7 keeps the week that straddles the window start",
        code == 0 and "search\t1300.00\t13" in out and "rows of 7 days kept when they overlap" in out and "coverage_note" not in out,
        out,
    )
    path = temp_csv("channel,spend,booked_jobs,date\n" + "".join(
        "search,100,1,%s\n" % (datetime.date(2026, 7, 20) + datetime.timedelta(days=7 * i)).isoformat() for i in range(11)
    ))
    code, out, _ = run("cost_per_job.py", path, "--window-days", "90", "--as-of", "2026-10-04", "--row-days", "7")
    check("cost --row-days 7 still reports a file that starts after the window", code == 0 and "coverage_note" in out, out)
    check("cost --row-days 0 rejected", run("cost_per_job.py", path, "--window-days", "90", "--row-days", "0")[0] == 2)
    check("cost pool across platforms rejected", run("cost_per_job.py", small, "--pool", "x=meta_leadform_a,google_search_nonbrand")[0] == 2)
    check("cost pool with an unknown member rejected", run("cost_per_job.py", small, "--pool", "x=meta_leadform_a,nope")[0] == 2)
    check("cost pool of one member rejected", run("cost_per_job.py", small, "--pool", "x=meta_leadform_a")[0] == 2)
    check(
        "cost pool with a member in two pools rejected",
        run("cost_per_job.py", small, "--pool", "x=meta_leadform_a,meta_leadform_b", "--pool", "y=meta_leadform_b,google_search_nonbrand")[0] == 2,
    )
    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_brand,100,30\ngoogle_search_nonbrand,500,25\n")
    check("cost pool mixing brand with non-brand rejected", run("cost_per_job.py", path, "--pool", "x=google_search_brand,google_search_nonbrand")[0] == 2)
    path = temp_csv("channel,spend,booked_jobs\nmeta_leadform_roofing,100,30\nmeta_retargeting,50,25\n")
    check("cost pool mixing retargeting with prospecting rejected", run("cost_per_job.py", path, "--pool", "x=meta_leadform_roofing,meta_retargeting")[0] == 2)
    path = temp_csv("channel,spend,booked_jobs\nmeta_leadform_roofing,100,30\nmeta_remarketing_gutters,50,25\n")
    code, _, err = run("cost_per_job.py", path, "--pool", "x=meta_leadform_roofing,meta_remarketing_gutters")
    check("cost pool mixing remarketing with prospecting rejected", code == 2 and "retargeting or remarketing" in err, err)
    path = temp_csv("channel,spend,booked_jobs\nmeta_leadform_roofing,100,30\nmeta_leadform_gutters,50,25\n")
    code, out, _ = run("cost_per_job.py", path, "--pool", "x=meta_leadform_roofing,meta_leadform_gutters")
    check("cost pool of two cold Meta campaigns accepted", code == 0 and "x\t150.00\t55\t2.73" in out, out)
    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_nonbrand,500,25\ngoogle_mixed,0,10\n")
    code, out, _ = run("cost_per_job.py", path)
    check(
        "cost a mixed row stays out of blended_media and prints a mixed line",
        code == 0
        and "mixed:\tgoogle_mixed 10." in out
        and "google_mixed\t0.00" not in out
        and "blended_media\t500.00\t25\t20.00" in out,
        out,
    )
    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_nonbrand,500,25\ngoogle_mixed,100,10\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost spend on a mixed row is listed as ignored", code == 0 and "non_paid_spend_ignored:\tgoogle_mixed 100.00" in out and "blended_media\t500.00\t25\t20.00" in out, out)
    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_nonbrand,1800,0\ngoogle_mixed,0,26\nmeta_leadform,1000,10\n")
    code, out, _ = run("cost_per_job.py", path, "--gross-profit-per-job", "420")
    check("cost mixed jobs do not lower blended cost", code == 0 and "blended_media\t2800.00\t10\t280.00" in out and "mixed:\tgoogle_mixed 26." in out, out)
    path = temp_csv("channel,spend,booked_jobs\ngoogle_ads,6000,10\nmeta_leadform,3000,8\ngoogle_mixed,0,30\nfacebook_mixed,0,10\nunattributed,0,0\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost mixed_bound gives best case cost over paid and mixed jobs", code == 0 and "mixed_bound:\tBest case 155.17 per booked job" in out and "(9000.00 paid spend over 58 jobs)" in out and "blended_media\t9000.00\t18\t500.00" in out, out)
    path = temp_csv("channel,spend,booked_jobs\ngoogle_ads,6000,24\nmeta_leadform,3000,12\nunattributed,0,30\ngoogle_mixed,0,10\nfacebook_mixed,0,4\n")
    code, out, _ = run("cost_per_job.py", path, "--gross-profit-per-job", "300")
    check(
        "cost mixed_bound says the range holds only if unattributed jobs came from ads",
        code == 0
        and "google_ads\t6000.00\t24\t250.00" in out
        and "blended_media\t9000.00\t66\t136.36" in out
        and "mixed_bound:\tBest case 112.50 per booked job" in out
        and "only if every unattributed job also came from a paid click" in out
        and "the paid per-channel costs are the ceiling" in out,
        out,
    )
    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_nonbrand,500,25\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost no mixed row prints no mixed_bound", code == 0 and "mixed_bound:" not in out, out)
    path = temp_csv("channel,spend,booked_jobs,job_value\nsearch,1000,25,5000\nmeta,500,10,\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost blank job_value on a booked row is listed", code == 0 and "blank_job_value:\tmeta 1 row(s)" in out, out)

    path = temp_csv("Channel;Spend;Booked Jobs\nsearch;1200;25\nmeta;500;10\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost semicolon file and spaced headers", code == 0 and "search\t1200.00\t25\t48.00" in out and "blended_media\t1700.00\t35\t48.57" in out, out)
    code, out, err = run("cost_per_job.py", temp_csv("foo,bar\n1,2\n"))
    check("cost error lists the headers found", code == 2 and "headers found" in err and "foo" in err, err)
    path = temp_csv("channel,spend,booked_jobs,date\na,100,5,10/01/2026\n")
    check("cost US date needs the flag", run("cost_per_job.py", path, "--window-days", "30", "--as-of", "2026-11-16")[0] == 2)
    code, out, _ = run("cost_per_job.py", path, "--window-days", "60", "--as-of", "2026-11-16", "--us-dates")
    check("cost accepts US dates with the flag", code == 0 and "a\t100.00\t5\t20.00" in out, out)
    rows = "channel,spend,booked_jobs,date\n" + "".join("a,10,1,2026-09-%02d\n" % day for day in range(1, 31))
    path = temp_csv(rows)
    code, out, _ = run("cost_per_job.py", path, "--window-days", "90", "--as-of", "2026-09-30")
    check(
        "cost window warns when the file starts after the window start",
        code == 0 and "coverage_note:\tthe first date in the file is 2026-09-01, later than the window start 2026-07-03" in out and "holds 30 of 90 days" in out,
        out,
    )

    path = temp_csv("channel,spend,booked_jobs\nzero,500,0\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost zero booked jobs prints n/a", code == 0 and "zero\t500.00\t0\tn/a" in out and "no_booked_jobs" in out, out)
    check("cost blank cell is missing", run("cost_per_job.py", temp_csv("channel,spend,booked_jobs\nblank,500,\n"))[0] == 2)
    check("cost NaN rejected", run("cost_per_job.py", temp_csv("channel,spend,booked_jobs\nnan,nan,5\n"))[0] == 2)
    check("cost double dash rejected", run("cost_per_job.py", temp_csv("channel,spend,booked_jobs\ndash,--,5\n"))[0] == 2)
    path = temp_csv(
        "channel,spend,booked_jobs\n"
        'search,"1,200.50",25\n'
        "meta,\u20ac500,10\n"
        "zl,500 z\u0142,2\n"
        "pln,PLN 300,3\n"
        'usd,"$2 000.00 USD",4\n'
    )
    code, out, _ = run("cost_per_job.py", path)
    check(
        "cost money formats parse",
        code == 0
        and "search\t1200.50\t25\t48.02" in out
        and "meta\t500.00\t10\t50.00" in out
        and "zl\t500.00\t2\t250.00" in out
        and "pln\t300.00\t3\t100.00" in out
        and "usd\t2000.00\t4\t500.00" in out,
        out,
    )
    path = temp_csv('channel,spend,booked_jobs\nsearch,"1.200,50",25\n')
    check("cost European decimal comma rejected without the flag", run("cost_per_job.py", path)[0] == 2)
    code, out, _ = run("cost_per_job.py", path, "--decimal-comma")
    check("cost decimal comma flag parses", code == 0 and "search\t1200.50\t25\t48.02" in out, out)
    path = temp_csv("channel,spend,booked_jobs\nsearch,1000,25\nunattributed,0,7\n")
    code, out, _ = run("cost_per_job.py", path)
    check(
        "cost unattributed prints n/a and its label",
        code == 0
        and "unattributed\t0.00\t7\tn/a\t0.0%\t21.9%\tunattributed" in out
        and "blended_media\t1000.00\t32\t31.25" in out
        and "T08:" in out,
        out,
    )
    path = temp_csv("channel,spend,booked_jobs\nsearch,1000,25\n,200,3\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost blank channel is read as unattributed", code == 0 and "unattributed" in out, out)


def lead_to_booked_checks():
    base = ["--as-of", "2026-11-16"]
    code, out, _ = run("lead_to_booked.py", sample("lead_to_booked.csv"), *base)
    check(
        "lead_to_booked sample",
        code == 0
        and "maturity:\tleads dated after 2026-11-02 are immature (T02, 14 days)" in out
        and "meta_lead_form\t70\t59\t11\t6\t10.2%\tweak_booked_rate" in out
        and "account\t188\t161\t27\t41\t25.5%\tok" in out,
        out,
    )
    code, out, _ = run("lead_to_booked.py", sample("lead_to_booked.csv"), *base, "--spend", sample("lead_spend.csv"))
    check(
        "lead_to_booked spend adds cost columns",
        code == 0
        and "google_search_nonbrand\t70\t59\t11\t24\t40.7%\t5200.00\t88.14\t216.67\tok" in out
        and "account\t188\t161\t27\t41\t25.5%\t10400.00\t64.60\t253.66\tok" in out
        and "spend_note:" in out,
        out,
    )
    check("lead_to_booked needs --as-of", run("lead_to_booked.py", sample("lead_to_booked.csv"))[0] == 2)
    code, out, _ = run("lead_to_booked.py", sample("lead_to_booked.csv"), *base, "--lag-days", "30")
    check("lead_to_booked longer lag changes maturity", code == 0 and "leads dated after 2026-10-17 are immature (T02, 30 days)" in out, out)
    path = temp_csv("campaign,lead_date,booked_date\na,2026-11-01,2026-10-30\n")
    check("lead_to_booked booked before lead rejected", run("lead_to_booked.py", path, *base)[0] == 2)
    path = temp_csv("campaign,lead_date,booked_date\na,2026-11-20,\n")
    check("lead_to_booked future lead rejected", run("lead_to_booked.py", path, *base)[0] == 2)
    path = temp_csv("campaign,lead_date,booked_date\na,10/01/2026,10/05/2026\n")
    check("lead_to_booked US date needs the flag", run("lead_to_booked.py", path, *base)[0] == 2)
    code, out, _ = run("lead_to_booked.py", path, *base, "--us-dates")
    check("lead_to_booked accepts US dates with the flag", code == 0 and "a\t1\t1\t0\t1\t100.0%" in out, out)
    path = temp_csv(
        "campaign,lead_date,booked_date\n"
        "a,2026-10-01 09:30:00,2026-10-05T14:00:00\n"
        "a,2026-10-02T08:15,\n"
        "a,2026-10-03 10:00,2026-10-20 11:45:10\n"
    )
    code, out, _ = run("lead_to_booked.py", path, "--as-of", "2026-11-16T08:00:00")
    check("lead_to_booked timestamps parse", code == 0 and "a\t3\t3\t0\t2\t66.7%" in out, out)
    rows = "campaign,lead_date,booked_date\n" + "".join(f"meta_a,2026-09-01,{'2026-09-05' if i < 6 else ''}\n" for i in range(20))
    rows += "".join(f"meta_b,2026-09-02,{'2026-09-06' if i < 6 else ''}\n" for i in range(20))
    path = temp_csv(rows)
    code, out, _ = run("lead_to_booked.py", path, *base, "--pool", "meta=meta_a,meta_b")
    check("lead_to_booked pool label", code == 0 and "meta\t40\t40\t0\t12\t30.0%" in out and "pooled" in out, out)
    code, out, _ = run("lead_to_booked.py", path, *base)
    check("lead_to_booked without a pool is insufficient_volume", code == 0 and "meta_a\t20\t20\t0\t6\t30.0%" in out and "insufficient_volume" in out, out)
    check("lead_to_booked pool of an unknown member rejected", run("lead_to_booked.py", path, *base, "--pool", "meta=meta_a,nope")[0] == 2)
    path = temp_csv("campaign,spend\nmeta_lead_form,\"$1,200\"\n")
    check("lead_to_booked spend missing a campaign needs_data", run("lead_to_booked.py", sample("lead_to_booked.csv"), *base, "--spend", path)[0] == 2)
    path = temp_csv("campaign,lead_date,booked_date\na,2026-10-19,2026-10-22\na,2026-10-20,\na,2026-10-26,2026-10-30\na,2026-10-10,2026-10-12\n")
    code, out, _ = run("lead_to_booked.py", path, *base, "--from", "2026-10-19", "--to", "2026-10-25")
    check(
        "lead_to_booked --from and --to keep one lead week",
        code == 0
        and "lead_window:\tonly leads dated 2026-10-19 to 2026-10-25 are read" in out
        and "a\t2\t2\t0\t1\t50.0%\tinsufficient_volume" in out
        and "account\t2\t2\t0\t1\t50.0%\tinsufficient_volume" in out,
        out,
    )
    path = temp_csv("campaign,lead_date,booked_date,existing_patient\na,2026-10-19,2026-10-22,no\na,2026-10-20,,\na,2026-10-21,,yes\na,2026-10-22,2026-10-24,yes\n")
    code, out, _ = run("lead_to_booked.py", path, *base)
    check(
        "lead_to_booked drops existing-patient rows and says so",
        code == 0
        and "excluded:\t2 existing-patient or repeat row(s) marked in existing_patient are left out of every figure" in out
        and "a\t2\t2\t0\t1\t50.0%\tinsufficient_volume" in out,
        out,
    )
    path = temp_csv("campaign,lead_date,booked_date,exclude\na,2026-10-19,2026-10-22,\na,2026-10-21,,y\n")
    code, out, _ = run("lead_to_booked.py", path, *base)
    check("lead_to_booked reads an exclude column", code == 0 and "marked in exclude" in out and "a\t1\t1\t0\t1\t100.0%" in out, out)
    path = temp_csv("campaign,lead_date,booked_date,existing_patient\na,2026-10-19,2026-10-22,maybe\n")
    check("lead_to_booked existing_patient value other than yes or no rejected", run("lead_to_booked.py", path, *base)[0] == 2)
    path = temp_csv("campaign,lead_date,booked_date,existing_patient\na,2026-10-19,2026-10-22,yes\n")
    check("lead_to_booked every row excluded rejected", run("lead_to_booked.py", path, *base)[0] == 2)
    path = temp_csv("campaign,lead_date,booked_date,existing_patient\na,2026-10-19,2026-10-22,no\na,2026-10-20,,yes\na,2026-10-27,,yes\na,2026-10-28,,\n")
    code, out, _ = run("lead_to_booked.py", path, *base, "--from", "2026-10-19", "--to", "2026-10-25")
    check(
        "lead_to_booked excluded count respects --from and --to",
        code == 0 and "excluded:\t1 existing-patient" in out and "a\t1\t1\t0\t1\t100.0%" in out,
        out,
    )
    path = temp_csv("campaign,lead_date,booked_date\na,2026-10-19,2026-10-22\n")
    check("lead_to_booked --from after --to rejected", run("lead_to_booked.py", path, *base, "--from", "2026-10-25", "--to", "2026-10-19")[0] == 2)


def call_checks():
    code, out, _ = run("call_quality.py", sample("call_log.csv"))
    check(
        "call quality sample",
        code == 0
        and "duration_floor_seconds:\t60 (T22)" in out
        and "google_pmax\t40\t22\t55.0%\t20\t90.9%\tlow_answer_rate" in out
        and "google_search_call_assets\t35\t30\t85.7%\t9\t30.0%\tshort_calls" in out
        and "google_search_brand\t12\t11\t91.7%\t9\t81.8%\tinsufficient_volume" in out
        and "account\t147\t115\t78.2%\t78\t67.8%\tok" in out,
        out,
    )
    path = temp_csv("campaign,duration_seconds,answered\na,30,yes\na,0,no\n")
    code, out, _ = run("call_quality.py", path)
    check("call quality yes and no parse", code == 0 and "a\t2\t1\t50.0%\t0\t0.0%\tinsufficient_volume" in out, out)
    path = temp_csv("campaign,duration_seconds,answered\na,30,maybe\n")
    check("call quality unknown answered value rejected", run("call_quality.py", path)[0] == 2)
    path = temp_csv("campaign,duration_seconds,answered\na,-5,yes\n")
    check("call quality negative duration rejected", run("call_quality.py", path)[0] == 2)
    path = temp_csv("campaign,duration_seconds,answered\na,,no\na,70,yes\n")
    code, out, _ = run("call_quality.py", path)
    check("call quality blank duration on an unanswered call is fine", code == 0 and "a\t2\t1\t50.0%\t1\t100.0%\tinsufficient_volume" in out, out)
    path = temp_csv("campaign,duration_seconds,answered\na,,yes\n")
    check("call quality blank duration on an answered call rejected", run("call_quality.py", path)[0] == 2)
    rows = "campaign,duration_seconds,answered\n" + "".join(f"call_a,90,yes\n" for _ in range(10))
    rows += "".join("call_b,90,yes\n" for _ in range(10)) + "".join("call_b,0,no\n" for _ in range(12))
    path = temp_csv(rows)
    code, out, _ = run("call_quality.py", path, "--pool", "calls=call_a,call_b")
    check("call quality pool label", code == 0 and "calls\t32\t20\t62.5%\t20\t100.0%\tlow_answer_rate" in out or "calls\t32\t20\t62.5%" in out, out)
    check("call quality pool of an unknown member rejected", run("call_quality.py", path, "--pool", "calls=call_a,nope")[0] == 2)
    path = temp_csv("campaign,duration_seconds,answered,lead_date\na,70,yes,2026-10-01\na,70,yes,2026-11-10\n")
    code, out, _ = run("call_quality.py", path, "--window-days", "7", "--as-of", "2026-11-16")
    check("call quality reads lead_date when call_date is missing", code == 0 and "window:\t2026-11-10..2026-11-16 (7 days)" in out and "a\t1\t1\t100.0%\t1\t100.0%\tinsufficient_volume" in out, out)


def reconcile_checks():
    code, out, _ = run("lead_reconcile.py", sample("platform_vs_crm.csv"))
    check(
        "reconcile labels",
        code == 0
        and "google_ads\t118\t96\t1.23\twithin_band" in out
        and "meta_ads\t140\t71\t1.97\tplatform_over" in out
        and "google_calls\t45\t66\t0.68\tplatform_under" in out,
        out,
    )
    path = temp_csv("source,platform_reported,crm_leads\nx,10,0\n")
    code, out, _ = run("lead_reconcile.py", path)
    check("reconcile zero CRM needs_data", code == 0 and "x\t10\t0\tn/a\tneeds_data" in out, out)
    path = temp_csv('source,platform_reported,crm_leads\nx,"1,000",800\n')
    code, out, _ = run("lead_reconcile.py", path)
    check("reconcile thousands comma parses", code == 0 and "x\t1000\t800\t1.25\twithin_band" in out, out)
    for helper, text, *extra in (
        ("lead_reconcile.py", "source,platform_reported,crm_leads\nx,1.620,941\n"),
        ("lead_reconcile.py", "source,platform_reported,crm_leads\nx,941,1.620\n"),
        ("search_terms.py", "search_term,clicks,spend,conversions\nplumber,1.120,980,9\n", "--target-cost-per-lead", "60"),
        ("cost_per_job.py", "channel,spend,booked_jobs\nx,600,1.130\n"),
        ("cost_per_job.py", "channel,spend,booked_jobs\nreferral,,1.130\nx,600,30\n", "--non-paid-channels", "referral"),
        ("brand_split.py", "segment,spend,booked_jobs\nbrand,600,1.130\nnon_brand,600,900\n"),
        ("schedule_answer.py", "bucket,spend,calls,answered\n06-08,300,1.200,900\n"),
        ("meta_lead_quality.py", "form,spend,leads,spam_or_invalid,reached,booked_jobs\nx,2400,1.118,31,41,4\n"),
    ):
        code, out, err = run(helper, temp_csv(text), *extra)
        check(f"{helper} stops on a count with a dot between thousands", code == 2 and "remove the dot" in err, out + err)
    path = temp_csv('source,platform_reported,crm_leads\ngoogle_ads,"117,83",96\n')
    code, out, _ = run("lead_reconcile.py", path, "--decimal-comma")
    check("reconcile --decimal-comma reads a fractional count", code == 0 and "google_ads\t117.83\t96\t1.23\twithin_band" in out, out)
    check("reconcile without the flag rejects a comma decimal", run("lead_reconcile.py", path)[0] == 2)
    path = temp_csv("source;platform_reported;crm_leads\ngoogle_ads;117,83;96\n")
    code, out, _ = run("lead_reconcile.py", path)
    check("reconcile semicolon file turns decimal comma on by itself", code == 0 and "google_ads\t117.83\t96\t1.23\twithin_band" in out, out)


def area_checks():
    code, out, _ = run("service_area.py", sample("location_report.csv"), sample("service_area.csv"))
    check(
        "service area sample",
        code == 0
        and "in_area\t5\t6900.00\t82.1%\t2110\t112\t44" in out
        and "out_of_area\t3\t1320.00\t15.7%\t390\t12\t1" in out
        and "unmapped\t1\t180.00\t2.1%\t50\t1\t0" in out
        and "T20_verdict:\tarea_leak" in out
        and "\tMillbrook\t650.00\t7.7%" in out
        and "out_of_area_booked_jobs:\t1." in out,
        out,
    )
    report = temp_csv("location,spend\nRiverton,900\nMillbrook,50\n")
    inarea = temp_csv("location\nRiverton\nMillbrook\n")
    code, out, _ = run("service_area.py", report, inarea)
    check("service area within limit", code == 0 and "T20_verdict:\twithin_limit" in out, out)
    report = temp_csv("location,spend\nRiverton,800\nOther,200\n")
    code, out, _ = run("service_area.py", report, inarea)
    check("service area unmapped share is needs_data", code == 0 and "T20_verdict:\tneeds_data" in out, out)
    code, out, _ = run("service_area.py", temp_csv("location,spend\nriverton,900\nMillbrook,50\n"), inarea)
    check("service area matches case-insensitively", code == 0 and "in_area\t2" in out, out)
    check("service area needs a location column in the list", run("service_area.py", report, temp_csv("place\nRiverton\n"))[0] == 2)
    check("service area needs two arguments", run("service_area.py", report)[0] == 2)


def schedule_checks():
    code, out, _ = run("schedule_answer.py", sample("hour_blocks.csv"))
    check(
        "schedule sample",
        code == 0
        and "18-20\t700.00\t11.7%\t30\t14\t46.7%\tlow_answer" in out
        and "06-08\t300.00\t5.0%\t18\t6\t33.3%\tinsufficient_volume" in out
        and "low_answer_spend_share:\t20.8%" in out
        and "T23_verdict:\tschedule_leak" in out,
        out,
    )
    path = temp_csv("bucket,spend,calls,answered\na,100,30,28\nb,100,30,27\n")
    code, out, _ = run("schedule_answer.py", path)
    check("schedule within limit", code == 0 and "T23_verdict:\twithin_limit" in out, out)
    path = temp_csv("bucket,spend,calls,answered\na,100,10,2\nb,100,5,5\n")
    code, out, _ = run("schedule_answer.py", path)
    check("schedule thin buckets are needs_data", code == 0 and "T23_verdict:\tneeds_data" in out, out)
    check("schedule answered above calls rejected", run("schedule_answer.py", temp_csv("bucket,spend,calls,answered\na,100,10,12\n"))[0] == 2)


def brand_checks():
    code, out, _ = run("brand_split.py", sample("brand_split.csv"))
    check(
        "brand sample",
        code == 0
        and "blended\t14100.00\t75\t188.00" in out
        and "non_brand\t12600.00\t44\t286.36" in out
        and "T09_verdict:\treport_split" in out
        and "T10_verdict:\trests_on_brand" in out,
        out,
    )
    check("brand needs both segments", run("brand_split.py", temp_csv("segment,spend,booked_jobs\nbrand,100,5\n"))[0] == 2)
    check("brand rejects other segment", run("brand_split.py", temp_csv("segment,spend,booked_jobs\nbrand,100,5\nother,100,5\n"))[0] == 2)
    path = temp_csv('segment,spend,booked_jobs\nbrand,"$1,800",45\nnon_brand,\u20ac16 200,64\n')
    code, out, _ = run("brand_split.py", path)
    check("brand money formats parse", code == 0 and "brand\t1800.00\t45\t40.00" in out and "non_brand\t16200.00\t64\t253.12" in out, out)
    path = temp_csv("segment,spend,booked_jobs\nbrand,100,5\nnon-brand,100,5\n")
    code, out, _ = run("brand_split.py", path)
    check("brand accepts the non-brand spelling", code == 0 and "non_brand" in out, out)
    path = temp_csv("segment,spend,booked_jobs\nbrand,100,5\nnon_brand,100,10\n")
    code, out, _ = run("brand_split.py", path)
    check("brand thin segments are needs_data", code == 0 and "T10_verdict:\tneeds_data" in out, out)


def terms_checks():
    args = [sample("search_terms.csv"), "--out-of-area", "springfield", "--wrong-service", "commercial", "--target-cost-per-lead", "40", "--lag-cleared"]
    code, out, _ = run("search_terms.py", *args)
    check(
        "search terms sample",
        code == 0
        and "blocked drain\t35\t300.00\t0\tnone\twaste_review" in out
        and "plumbing jobs near me\t14\t96.00\t0\tjob_seeker\tnegative_candidate" in out
        and "plumber springfield\t16\t130.00\t0\tout_of_area\tnegative_candidate" in out
        and "youtube pipe repair\t8\t50.00\t1\tdiy\treview_converting" in out
        and "plumbing training course\t3\t20.00\t0\tjob_seeker\tmonitor" in out
        and "negative_candidate_spend:\t621.00 (22.0%)" in out
        and "free estimate plumber" not in out.split("class\tterms")[0],
        out,
    )
    code, out, _ = run("search_terms.py", sample("search_terms.csv"), "--out-of-area", "springfield", "--wrong-service", "commercial", "--target-cost-per-lead", "40")
    check("search terms without the lag flag is needs_data", code == 0 and "blocked drain\t35\t300.00\t0\tnone\tneeds_data" in out, out)
    path = temp_csv("search_term,clicks,spend,conversions\nfree estimate roofer,10,80,0\nfree roofer,6,40,0\n")
    code, out, _ = run("search_terms.py", path)
    check("search terms free estimate is not a free term", code == 0 and "free roofer\t6\t40.00\t0\tfree\tnegative_candidate" in out and "free estimate roofer" not in out.split("class\tterms")[0], out)
    probes = temp_csv(
        "search_term,clicks,spend,conversions\n"
        "employment lawyer near me,40,600,0\n"
        "cost of hiring a plumber,12,90,0\n"
        "manual therapy clinic,8,60,0\n"
        "pain free dentist,9,80,0\n"
        "free roof inspection,7,50,0\n"
        "free in home estimate,6,40,0\n"
        "free ac estimate,6,40,0\n"
        "hands-free phone system,6,40,0\n"
        "now hiring plumbers,6,40,0\n"
        "repair manual for furnace,6,40,0\n"
        "free roofer,6,40,0\n"
        "unpaid salary lawyer,6,40,0\n"
        "school bus accident lawyer,6,40,0\n"
        "botox training,6,40,0\n"
        "hvac tune up coupon,6,40,0\n"
        "free standing tub installation,6,40,0\n"
        "free-standing tub installation,6,40,0\n"
        "free dental exam,6,40,0\n"
        "free new patient checkup,6,40,0\n"
        "free x-ray dentist,6,40,0\n"
        "free second opinion surgeon,6,40,0\n"
        "dental school clinic near me,6,40,0\n"
    )
    code, out, _ = run("search_terms.py", probes)
    head = out.split("class\tterms")[0]
    core = ["employment lawyer near me", "cost of hiring a plumber", "manual therapy clinic", "pain free dentist", "free roof inspection", "free in home estimate", "free ac estimate", "hands-free phone system",
            "unpaid salary lawyer", "school bus accident lawyer", "botox training", "free standing tub installation", "free-standing tub installation", "free dental exam", "free new patient checkup",
            "free x-ray dentist", "free second opinion surgeon", "dental school clinic near me"]
    check(
        "search terms never tag core service or offer terms as junk",
        code == 0
        and not [t for t in core if t in head]
        and "now hiring plumbers\t6\t40.00\t0\tjob_seeker\tnegative_candidate" in out
        and "repair manual for furnace\t6\t40.00\t0\tdiy\tnegative_candidate" in out
        and "free roofer\t6\t40.00\t0\tfree\tnegative_candidate" in out,
        out,
    )
    check(
        "search terms: a coupon search is deal_seeker and only monitor",
        "hvac tune up coupon\t6\t40.00\t0\tdeal_seeker\tmonitor" in out and "deal_seeker\t1\t40.00" in out,
        out,
    )
    path = temp_csv(
        "search_term,clicks,spend,conversions\n"
        "how to choose a roofer,12,80,0\n"
        "how to find a dentist,8,50,0\n"
        "how to hire a plumber,7,50,0\n"
        "how to pick a lawyer,6,40,0\n"
        "best roofer near me,9,60,0\n"
        "reddit best dentist,6,40,0\n"
        "how to fix a leaking pipe,8,50,0\n"
        "hvac technician jobs,6,40,0\n"
        "medical spa careers,6,40,0\n"
        "employment lawyer,6,40,0\n"
    )
    code, out, _ = run("search_terms.py", path)
    head = out.split("class\tterms")[0]
    buyers = ["how to choose a roofer", "how to find a dentist", "how to hire a plumber", "how to pick a lawyer", "best roofer near me", "reddit best dentist", "employment lawyer"]
    check(
        "search terms: buyer research is not diy, and a term ending in jobs or careers is a job seeker",
        code == 0
        and not [t for t in buyers if t in head]
        and "how to fix a leaking pipe\t8\t50.00\t0\tdiy\tnegative_candidate" in out
        and "hvac technician jobs\t6\t40.00\t0\tjob_seeker\tnegative_candidate" in out
        and "medical spa careers\t6\t40.00\t0\tjob_seeker\tnegative_candidate" in out,
        out,
    )
    code, out, _ = run("cost_per_job.py", temp_csv("Channel,Spend,Booked-Jobs\nsearch,1200,25\n"))
    check("a dashed header such as Booked-Jobs is matched", code == 0 and "search\t1200.00\t25\t48.00" in out, out)
    path = temp_csv('search_term,clicks,spend,conversions\n"a, b",5,"$1,000.50",0\n')
    check("search terms quoted comma and money parse", run("search_terms.py", path)[0] == 0)
    check("search terms negative clicks rejected", run("search_terms.py", temp_csv("search_term,clicks,spend,conversions\na,-2,10,0\n"))[0] == 2)


def meta_checks():
    code, out, _ = run("meta_lead_quality.py", sample("meta_forms.csv"))
    check(
        "meta forms sample",
        code == 0
        and "meta_leadform_more_volume\t2400.00\t118\t20.34\t26.3%\t47.1%\t4\t4.6%\t600.00\tspam_heavy+low_contact+weak_booked_rate" in out
        and "meta_leadform_higher_intent\t1900.00\t44\t43.18\t6.8%\t80.5%\t9\t22.0%\t211.11\tok" in out
        and "meta_retargeting_form\t600.00\t20\t30.00\t0.0%\t75.0%\t4\t20.0%\t150.00\tinsufficient_volume" in out
        and "account\t4900.00\t182\t26.92\t18.7%\t60.1%\t17\t11.5%\t288.24\tok" in out,
        out,
    )
    check("meta forms spam above leads rejected", run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\na,100,10,12,0,0\n"))[0] == 2)
    check("meta forms reached above valid leads rejected", run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\na,100,10,5,9,0\n"))[0] == 2)
    code, out, _ = run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\na,100,10,0,5,6\n"))
    check("meta forms self-booked leads are allowed with a note", code == 0 and "self_booked_note:" in out, out)
    check("meta forms booked above valid leads rejected", run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\na,100,10,0,5,11\n"))[0] == 2)
    rows = "form,spend,leads,spam_or_invalid,reached,booked_jobs\nf_a,500,20,1,15,4\nf_b,500,20,1,15,4\n"
    code, out, _ = run("meta_lead_quality.py", temp_csv(rows), "--pool", "forms=f_a,f_b")
    check("meta forms pool label", code == 0 and "forms\t1000.00\t40\t25.00" in out and "pooled" in out, out)
    check("meta forms pool of an unknown member rejected", run("meta_lead_quality.py", temp_csv(rows), "--pool", "forms=f_a,nope")[0] == 2)
    code, out, _ = run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\nthin,300,30,10,15,5\nfull,300,34,4,25,6\n"))
    check("meta forms floor counts valid leads, not raw leads", code == 0 and "thin\t300.00\t30\t10.00\t33.3%\t75.0%\t5\t25.0%\t60.00\tspam_heavy+insufficient_volume" in out and "full\t300.00\t34\t8.82\t11.8%\t83.3%\t6\t20.0%\t50.00\tok" in out, out)
    code, out, _ = run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\nmeta_leadform_a,2000,100,75,10,2\nsmall,100,12,6,3,1\n"))
    check(
        "meta forms heavy spam under the valid-lead floor is flagged, small forms are not",
        code == 0
        and "meta_leadform_a\t2000.00\t100\t20.00\t75.0%\t40.0%\t2\t8.0%\t1000.00\tspam_heavy+insufficient_volume" in out
        and "small\t100.00\t12\t8.33\t50.0%\t50.0%\t1\t16.7%\t100.00\tinsufficient_volume" in out,
        out,
    )
    code, out, _ = run("meta_lead_quality.py", temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\na,100,20,0,10,2\nb,100,20,0,10,2\n"))
    check("meta forms account row gets the T25 check", code == 0 and "account\t200.00\t40\t5.00\t0.0%\t50.0%\t4\t10.0%\t50.00\tlow_contact" in out, out)
    code, out, _ = run("meta_lead_quality.py", sample("meta_forms.csv"))
    check("meta forms without lead_date say maturity was not checked", code == 0 and "maturity:\tnot checked" in out, out)
    rows = "form,lead_date,spend,leads,spam_or_invalid,reached,booked_jobs\nf,2026-10-01,300,40,4,30,8\nf,2026-11-10,100,20,2,15,0\n"
    code, out, _ = run("meta_lead_quality.py", temp_csv(rows), "--as-of", "2026-11-16")
    check("meta forms drop rows younger than the lag", code == 0 and "maturity:\t1 row(s) with 20 leads are dated after 2026-11-02" in out and "f\t300.00\t40\t7.50" in out, out)
    check("meta forms lead_date needs --as-of", run("meta_lead_quality.py", temp_csv(rows))[0] == 2)
    check("meta forms with only immature rows are rejected", run("meta_lead_quality.py", temp_csv(rows), "--as-of", "2026-10-05")[0] == 2)


def click_checks():
    code, out, _ = run("click_id_check.py", sample("click_ids.csv"), "--as-of", "2026-11-16")
    check(
        "click ids sample",
        code == 0
        and "google\t45\t29\t64.4%\tcapture_gap" in out
        and "meta\t36\t33\t91.7%\tok" in out
        and "google_booked:\t15; importable (ID, lead within 90 days, T14) 7; too_old 3; no_id 5" in out
        and "meta_booked:\t9; with fbclid or meta_lead_id 9; no_id 0" in out
        and "utm_source_spellings:\tgoogle x32" in out
        and "not_paid_rows:\t6" in out,
        out,
    )
    path = temp_csv("lead_date,source,gclid,booked_date,utm_source\n2026-10-01,google ads,abc,,google\n2026-10-01,google,,,Google\n2026-10-01,,,,Search\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check("click ids count UTM spellings on unclear and blank rows too", code == 0 and "utm_source_spellings:\tGoogle x1, Search x1, google x1" in out, out)
    check("click ids needs --as-of", run("click_id_check.py", sample("click_ids.csv"))[0] == 2)
    path = temp_csv("lead_date,source,gclid,fbclid,booked_date\n10/01/2026,google ads,abc,,\n")
    check("click ids US date needs the flag", run("click_id_check.py", path, "--as-of", "2026-11-16")[0] == 2)
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16", "--us-dates")
    check("click ids accepts US dates with the flag", code == 0 and "google\t1\t1\t100.0%\tinsufficient_volume" in out, out)
    path = temp_csv("lead_date,source,gclid,fbclid,booked_date\n2026-11-20,google ads,abc,,\n")
    check("click ids future lead rejected", run("click_id_check.py", path, "--as-of", "2026-11-16")[0] == 2)


def template_checks():
    pairs = {
        "cost_per_job.py": ("cost_by_channel.csv", []),
        "lead_to_booked.py": ("lead_to_booked.csv", ["--as-of", "2026-11-16"]),
        "call_quality.py": ("call_log.csv", []),
        "lead_reconcile.py": ("platform_vs_crm.csv", []),
        "schedule_answer.py": ("hour_blocks.csv", []),
        "brand_split.py": ("brand_split.csv", []),
        "search_terms.py": ("search_terms.csv", []),
        "meta_lead_quality.py": ("meta_forms.csv", []),
        "click_id_check.py": ("click_ids.csv", ["--as-of", "2026-11-16"]),
    }
    for helper, (name, extra) in pairs.items():
        template = os.path.join(TEMPLATES, name)
        with open(template, newline="", encoding="utf-8") as handle:
            template_rows = list(csv.reader(handle))
        with open(sample(name), newline="", encoding="utf-8") as handle:
            sample_header = next(csv.reader(handle))
        check(f"template {name} is header-only and matches the sample header", len(template_rows) == 1 and template_rows[0] == sample_header, str(template_rows))
        code, _, err = run(helper, template, *extra)
        check(f"{helper} on an empty template says needs_data", code == 2 and "no data rows" in err, err)
    template = os.path.join(TEMPLATES, "location_report.csv")
    code, _, err = run("service_area.py", template, os.path.join(TEMPLATES, "service_area.csv"))
    check("service_area.py on empty templates says needs_data", code == 2 and "no data rows" in err, err)
    for name in ["small_account.csv", "service_area.csv", "location_report.csv", "lead_spend.csv"]:
        with open(os.path.join(TEMPLATES, name), newline="", encoding="utf-8") as handle:
            template_rows = list(csv.reader(handle))
        with open(sample(name), newline="", encoding="utf-8") as handle:
            sample_header = next(csv.reader(handle))
        check(f"template {name} is header-only and matches the sample header", len(template_rows) == 1 and template_rows[0] == sample_header, str(template_rows))


def example_checks():
    base = ["--as-of", "2026-11-16"]
    examples = {
        "cost-per-booked-job-local-ads": ("cost_per_job.py", [sample("cost_by_channel.csv"), "--extra-cost", "1800", "--gross-profit-per-job", "420"]),
        "lead-to-booked-by-campaign-local-ads": ("lead_to_booked.py", [sample("lead_to_booked.csv"), *base, "--spend", sample("lead_spend.csv")]),
        "call-quality-by-campaign-local-ads": ("call_quality.py", [sample("call_log.csv")]),
        "ad-platform-vs-crm-lead-check-local-ads": ("lead_reconcile.py", [sample("platform_vs_crm.csv")]),
        "service-area-spend-check-local-ads": ("service_area.py", [sample("location_report.csv"), sample("service_area.csv")]),
        "offline-conversion-import-check-local-ads": ("click_id_check.py", [sample("click_ids.csv"), *base]),
        "utm-and-click-id-check-local-ads": ("click_id_check.py", [sample("click_ids.csv"), *base]),
        "ad-schedule-vs-answer-rate-local-ads": ("schedule_answer.py", [sample("hour_blocks.csv")]),
        "search-term-intent-filter-local-ads": (
            "search_terms.py",
            [sample("search_terms.csv"), "--out-of-area", "springfield", "--wrong-service", "commercial", "--target-cost-per-lead", "40", "--lag-cleared"],
        ),
        "brand-vs-non-brand-split-local-ads": ("brand_split.py", [sample("brand_split.csv")]),
        "meta-lead-form-quality-check-local-ads": ("meta_lead_quality.py", [sample("meta_forms.csv")]),
    }
    for skill, (script, args) in examples.items():
        code, out, _ = run(script, *args)
        block = example_block(skill)
        missing = [line for line in out.splitlines() if line.strip() and line not in block]
        check(f"{skill} example block matches the {script} output", code == 0 and not missing, str(missing))


def demo_checks():
    with open(os.path.join(DATA, "..", "demo-outputs.md"), encoding="utf-8") as handle:
        text = handle.read()
    for chunk in text.split("```text")[1:]:
        block = chunk.split("```", 1)[0].lstrip("\n").splitlines()
        words = block[0].split()
        args = [sample(word) if word.endswith(".csv") else word for word in words[1:]]
        code, out, _ = run(words[0], *args)
        printed = out.splitlines()
        missing = [line for line in printed if line.strip() and line not in block]
        stale = [line for line in block[1:] if line.strip() and line not in printed]
        check(f"demo-outputs block for {' '.join(words)} matches the helper output", code == 0 and not missing and not stale, str(missing + stale))


def extra_checks():
    path = temp_csv("channel,spend,booked_jobs\nsearch,1000,25\nreferral,0,30\nrepeat_work,0,12\n")
    code, out, _ = run("cost_per_job.py", path, "--non-paid-channels", "repeat work")
    check(
        "cost non-paid channels stay out of the headline",
        code == 0
        and "blended_media\t1000.00\t25\t40.00" in out
        and "non_paid:\treferral 30, repeat_work 12." in out
        and "unattributed" not in out,
        out,
    )
    header = "lead_date,source,gclid,fbclid,meta_lead_id,booked_date\n"
    path = temp_csv(header + "2026-10-01,google business profile,,,,\n2026-10-02,google ads,abc,,,\n2026-10-03,organic,xyz,,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check("click ids: business profile and organic rows are not paid", code == 0 and "google\t1\t1\t100.0%" in out and "not_paid_rows:\t2" in out, out)
    path = temp_csv(header + "2026-10-01,facebook ads,,,L1,2026-10-05\n2026-10-02,meta,,,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check("click ids: an instant-form lead ID counts as the Meta ID", code == 0 and "meta\t2\t1\t50.0%" in out and "with fbclid or meta_lead_id 1" in out, out)
    path = temp_csv(header + "2026-10-02,google ppc,abc,,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16", "--paid-sources", "google=google ppc")
    check("click ids: --paid-sources adds a paid name", code == 0 and "google\t1\t1\t100.0%" in out, out)
    check("click ids: --paid-sources needs a kind", run("click_id_check.py", path, "--as-of", "2026-11-16", "--paid-sources", "bing=x")[0] == 2)
    path = temp_csv(header + "2026-10-01,google,abc,,,\n2026-10-02,facebook,,f1,,\n2026-10-03,Google,,,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check(
        "click ids: a bare google or facebook source without a paid medium is not paid",
        code == 0 and "google\t0\t0\tn/a\tneeds_data" in out and "meta\t0\t0\tn/a\tneeds_data" in out and "not_paid_rows:\t0" in out and "unclear_source_rows:\t3" in out,
        out,
    )
    path = temp_csv("lead_date,source,medium,gclid,booked_date\n2026-10-01,google,cpc,abc,\n2026-10-02,google,organic,,\n2026-10-03,google,,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check("click ids: a bare google source counts as paid only with a paid medium", code == 0 and "google\t1\t1\t100.0%" in out and "not_paid_rows:\t1" in out and "unclear_source_rows:\t1" in out, out)
    path = temp_csv("lead_date,source,gclid,booked_date\n2026-10-01,,,\n2026-10-02,,,\n2026-10-03,google,,\n")
    code, out, _ = run("click_id_check.py", path, "--as-of", "2026-11-16")
    check("click ids: a blank source is its own line, not not_paid", code == 0 and "blank_source_rows:\t2" in out and "not_paid_rows:\t0" in out and "unclear_source_rows:\t1" in out, out)
    path = temp_csv("Campaign,Call duration,Call status\na,1:15,Received\na,0:20,Missed\na,45,abandoned\na,90,Answered\na,0:00:30,No answer\n")
    code, out, _ = run("call_quality.py", path)
    check("call tracker status words and clock durations parse", code == 0 and "a\t5\t2\t40.0%\t2\t100.0%" in out, out)
    path = temp_csv("channel,spend,booked_jobs,job_value\nsearch,1000,10,4000\nmeta,500,5,500\nreferral,40,3,900\n")
    code, out, _ = run("cost_per_job.py", path)
    check(
        "cost job_value table and ignored non-paid spend",
        code == 0
        and "search\t4000.00\t400.00\t0.250" in out
        and "meta\t500.00\t100.00\t1.000" in out
        and "non_paid_spend_ignored:\treferral 40.00." in out
        and "job_value_note:" in out,
        out,
    )
    path = temp_csv("form,spend,leads,spam_or_invalid,reached,booked_jobs\ncold,1000,40,2,30,10\nretargeting_form,200,40,0,30,20\n")
    code, out, _ = run("meta_lead_quality.py", path)
    check("meta forms: the T04 base leaves out retargeting", code == 0 and "T04_base:\t26.3% booked rate on valid leads (10 booked of 38)" in out, out)
    path = temp_csv("campaign,lead_date,booked_date\nc1,2026-09-01,2026-09-05\nunattributed,2026-09-01,\n")
    code, out, _ = run("lead_to_booked.py", path, "--as-of", "2026-11-16")
    check("lead_to_booked: the T04 base leaves out unattributed", code == 0 and "T04_base:\t100.0% booked rate on matured leads (1 booked of 1)" in out, out)
    rows = "campaign,lead_date,booked_date\n" + "c1,2026-09-01,2026-09-05\n" * 30 + "unattributed,2026-09-01,\n" * 30
    code, out, _ = run("lead_to_booked.py", temp_csv(rows), "--as-of", "2026-11-16")
    check("lead_to_booked: unattributed never gets a T04 label", code == 0 and "unattributed\t30\t30\t0\t0\t0.0%\tunattributed" in out and "weak_booked_rate" not in out, out)
    path = temp_csv("channel,spend,booked_jobs\na,1000,30\nb,1000,10\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost T08_carrier names a channel 15 points ahead", code == 0 and "T08_carrier:\tcarries the blend: a (25.0 points)" in out, out)
    path = temp_csv("channel,spend,booked_jobs\nx,1000,10\ny,1000,10\n")
    code, out, _ = run("cost_per_job.py", path)
    check("cost T08_carrier says none when shares match", code == 0 and "T08_carrier:\tnone." in out, out)
    path = temp_csv("Campaign,Call duration,Call status\na,60,answered call\na,60,abandoned call\n")
    code, out, _ = run("call_quality.py", path)
    check("call tracker: answered call and abandoned call parse", code == 0 and "a\t2\t1\t50.0%" in out, out)

    path = temp_csv('segment,spend,booked_jobs\nbrand,"1.800,00",45\nnon_brand,"16.200,50",64\n')
    code, out, _ = run("brand_split.py", path, "--decimal-comma")
    check("brand accepts --decimal-comma", code == 0 and "brand\t1800.00\t45\t40.00" in out, out)
    path = temp_csv('bucket,spend,calls,answered\na,"1.000,50",30,28\n')
    code, out, _ = run("schedule_answer.py", path, "--decimal-comma")
    check("schedule accepts --decimal-comma", code == 0 and "a\t1000.50" in out, out)
    report = temp_csv('location,spend\nRiverton,"1.000,50"\n')
    inarea = temp_csv("location\nRiverton\n")
    code, out, _ = run("service_area.py", report, inarea, "--decimal-comma")
    check("service area accepts --decimal-comma", code == 0 and "in_area\t1\t1000.50" in out, out)
    code, out, _ = run("lead_reconcile.py", temp_csv("source,platform_reported,crm_leads\nx,12,10\n"), "--decimal-comma")
    check("reconcile below the T03 floor is insufficient_volume", code == 0 and "x\t12\t10\t1.20\tinsufficient_volume" in out, out)

    path = temp_csv("channel,spend,booked_jobs\ngoogle_search_brand,100,30\ngoogle_search_plumbing,500,25\n")
    check("cost pool of brand with a plain campaign rejected", run("cost_per_job.py", path, "--pool", "x=google_search_brand,google_search_plumbing")[0] == 2)

    path = temp_csv("Search terms report\n1 Nov 2026 - 15 Nov 2026\nsearch_term,clicks,spend,conversions\nplumber,10,50,1\nTotal: Account,10,50,1\n")
    code, out, _ = run("search_terms.py", path)
    check("raw Google download: title rows and Total row are skipped", code == 0 and "total_spend:\t50.00" in out, out)


def main():
    cost_checks()
    lead_to_booked_checks()
    call_checks()
    reconcile_checks()
    area_checks()
    schedule_checks()
    brand_checks()
    terms_checks()
    meta_checks()
    click_checks()
    template_checks()
    example_checks()
    demo_checks()
    extra_checks()

    if FAILURES:
        print(f"FAILED: {len(FAILURES)} check(s): {', '.join(FAILURES)}")
        return 1
    print("PASS: all helper self-tests passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
