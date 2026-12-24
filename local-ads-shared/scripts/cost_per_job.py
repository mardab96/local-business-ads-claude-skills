#!/usr/bin/env python3
"""Cost Per Booked Job helper (thresholds T01, T06, T07, T08).

Input CSV columns: channel, spend, booked_jobs, plus an optional date column.
Headers are case-insensitive, and a semicolon delimiter works. Several rows per
channel are summed. Money may carry thousands commas and a currency symbol or
code ("1,200.50", "EUR 500"). A file that writes decimals with a comma
("1.200,50") needs --decimal-comma; a semicolon file with such a cell turns it
on by itself. Optional --extra-cost adds non-media cost (agency fee, call
tracking, tools) to a second blended line. Optional --gross-profit-per-job adds
the T06 check: cost per booked job against the gross profit of one job.
A blank channel is read as unattributed (T08). Any row with zero spend and
booked jobs is unattributed too: it prints n/a and the label unattributed,
never 0.00. Unattributed jobs stay in the headline, blended_media, because the
media paid for them. A channel that is a known non-paid source (referral,
repeat, organic, google business profile, direct, and similar, or any name in
--non-paid-channels) never enters a paid line or blended_media: it prints on one
non_paid line, and any spend entered on such a row is listed on a
non_paid_spend_ignored line instead of vanishing. A channel whose name ends in
mixed (google_mixed, for jobs from a CRM source that holds ads and non-paid
leads together) is also kept out of every paid line, of blended_media, and of
the T08 share, and prints on a mixed line. Its jobs are not counted as paid, so
blended cost and its T06 verdict rest on paid-attributed and unattributed jobs,
without mixed rows. A mixed_bound line gives the best case: paid spend over paid,
unattributed, and mixed jobs. Blended_media is the other end only if every
unattributed job also came from a paid click. If some did not, the paid
per-channel costs are the ceiling. Zero booked
jobs print n/a.
When unattributed booked jobs are at least 10% of all booked jobs, a T08 line says so.
An optional job_value column (the total value of the booked jobs in the row,
in the same currency) adds a second table of value per booked job and spend per
1 of value by channel. It is the value you supply, not gross profit; T06 still
uses --gross-profit-per-job. A row with booked jobs and a blank job_value counts as 0 and is listed on a blank_job_value line.
Small account mode (T07): --window-days N keeps rows dated in the N days that
end on the latest date (or --as-of), and --pool name=a,b (repeatable) sums
channels of the same platform and intent into one line labeled pooled.
A weekly row dated by its first day needs --row-days 7: it is then kept when its
week overlaps the window, so the week that straddles the window start is not dropped.
The input file is left unchanged.
"""
import argparse
import re
import sys

sys.dont_write_bytecode = True
from local_ads_common import (  # noqa: E402
    UNATTRIBUTED,
    apply_window,
    check_pool_members,
    money_mode,
    name_or_unattributed,
    num,
    parse_pools,
    read_table,
    t08_line,
)

MIN_BOOKED = 20  # T01, booked jobs per channel in the window
REVIEW_RATIO = 0.5  # T06, cost per booked job over gross profit per job
HOLD_RATIO = 1.0  # T06
CARRIER_POINTS = 0.15  # T08, share of booked jobs over share of spend
NON_PAID = {
    "referral", "referrals", "repeat", "repeat customer", "repeat customers", "organic", "google business profile",
    "gbp", "direct", "word of mouth", "walk in", "existing customer", "existing customers",
}


def squash(name):
    return re.sub(r"[\s_\-]+", " ", name.strip().lower())


def is_mixed(name):
    """A channel whose name ends in mixed holds ad jobs and non-paid jobs together."""
    return squash(name).split(" ")[-1] == "mixed"


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


def pct(value):
    return "n/a" if value is None else f"{value:.1%}"


def label(booked, pooled=False):
    if booked == 0:
        return "no_booked_jobs"
    if booked < MIN_BOOKED:
        return "insufficient_volume"
    return "pooled" if pooled else "ok"


def affordability(cost, tag, gross_profit):
    """Return the cost share and the T06 verdict, or n/a and needs_data when T01 is not met."""
    if cost is None or tag not in ("ok", "pooled"):
        return "n/a", "needs_data"
    ratio = cost / gross_profit
    verdict = "hold" if ratio >= HOLD_RATIO else "review" if ratio >= REVIEW_RATIO else "ok"
    return f"{ratio:.1%}", verdict


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--extra-cost", default="0")
    parser.add_argument("--gross-profit-per-job", help="gross profit of one booked job, after job costs")
    parser.add_argument("--pool", action="append", default=[], help="name=channel_a,channel_b (T07)")
    parser.add_argument("--window-days", type=int, help="T07 window; needs a date column")
    parser.add_argument("--as-of", help="last date of the window, default the latest date in the file")
    parser.add_argument("--row-days", type=int, default=1, help="days one row covers; 7 for weekly rows dated by their first day")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    parser.add_argument("--non-paid-channels", default="", help="extra channel names that are not paid, comma separated")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["channel", "spend", "booked_jobs"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        extra_cost = num(args.extra_cost, dc)
        gross_profit = num(args.gross_profit_per_job, dc) if args.gross_profit_per_job is not None else None
        if gross_profit == 0:
            raise ValueError("gross-profit-per-job must be above zero")
        pools = parse_pools(args.pool)
        check_pool_members(pools, [name_or_unattributed(r["channel"]) for r in rows])
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    window_line = None
    if args.window_days is not None:
        try:
            rows, window_line = apply_window(rows, "date", args.window_days, args.as_of, args.us_dates, args.row_days)
        except ValueError as error:
            print("ERROR: needs_data:", error, file=sys.stderr)
            return 2
    totals = {}
    non_paid = {}
    mixed = {}
    non_paid_spend = {}
    blank_value = {}
    has_value = "job_value" in rows[0] if rows else False
    skip = NON_PAID | {squash(n) for n in args.non_paid_channels.split(",") if n.strip()}
    try:
        for row in rows:
            name = name_or_unattributed(row["channel"])
            if squash(name) in skip or is_mixed(name):
                target = mixed if is_mixed(name) and squash(name) not in skip else non_paid
                target[name] = target.get(name, 0.0) + num(row["booked_jobs"], dc, count=True)
                if row["spend"].strip():
                    non_paid_spend[name] = non_paid_spend.get(name, 0.0) + num(row["spend"], dc)
                continue
            entry = totals.setdefault(pools.get(name, name), [0.0, 0.0, 0.0])
            entry[0] += num(row["spend"], dc)
            entry[1] += num(row["booked_jobs"], dc, count=True)
            if has_value:
                if row["job_value"].strip():
                    entry[2] += num(row["job_value"], dc)
                elif num(row["booked_jobs"], dc) > 0:
                    key = pools.get(name, name)
                    blank_value[key] = blank_value.get(key, 0) + 1
    except ValueError as error:
        print(f"ERROR: needs_data: invalid or missing spend or booked job count ({error})", file=sys.stderr)
        return 2
    pool_names = set(pools.values())
    spend_all = sum(v[0] for v in totals.values())
    booked_all = sum(v[1] for v in totals.values())
    if window_line:
        print(window_line)
    head = "channel\tspend\tbooked_jobs\tcost_per_booked_job\tshare_of_spend\tshare_of_booked\tT01_label"
    if gross_profit is not None:
        head += "\tcost_vs_gross_profit\tT06_verdict"
    print(head)

    def line(name, spend, booked, cost, share_spend, share_booked, tag):
        text = f"{name}\t{spend:.2f}\t{booked:.0f}\t{money(cost)}\t{share_spend}\t{share_booked}\t{tag}"
        if gross_profit is not None:
            text += "\t%s\t%s" % affordability(cost, tag, gross_profit)
        print(text)

    unattributed_booked = 0.0
    for name, (spend, booked, _) in totals.items():
        share_spend = pct(spend / spend_all if spend_all else None)
        share_booked = pct(booked / booked_all if booked_all else None)
        if name == UNATTRIBUTED or (spend == 0 and booked > 0):
            cost, tag = None, UNATTRIBUTED
            unattributed_booked += booked
        else:
            cost, tag = (spend / booked if booked else None), label(booked, name in pool_names)
        line(name, spend, booked, cost, share_spend, share_booked, tag)
    blended = spend_all / booked_all if booked_all else None
    line("blended_media", spend_all, booked_all, blended, "100.0%", "100.0%", label(booked_all))
    if non_paid:
        jobs = ", ".join(f"{n} {v:g}" for n, v in sorted(non_paid.items()))
        print(f"non_paid:\t{jobs}. Left out of every paid line and of blended_media.")
    if mixed:
        jobs = ", ".join(f"{n} {v:g}" for n, v in sorted(mixed.items()))
        print(f"mixed:\t{jobs}. Left out of every paid line, of blended_media, and of the T08 share. These jobs came from ads and from non-paid sources together, so no channel cost is read from them. Blended cost and its T06 verdict use paid-attributed and unattributed jobs, without mixed rows, so they can overstate the true cost.")
        mixed_total = sum(mixed.values())
        if spend_all and booked_all + mixed_total:
            best = spend_all / (booked_all + mixed_total)
            print(f"mixed_bound:\tBest case {best:.2f} per booked job, if every mixed job came from ads ({spend_all:.2f} paid spend over {booked_all + mixed_total:g} jobs). Blended_media is the other end only if every unattributed job also came from a paid click. If some did not, the paid per-channel costs are the ceiling, and this range is not a true bound. Put on a mixed row only jobs that are not already on a paid row, or the best case comes out too low.")
    spent = {n: v for n, v in non_paid_spend.items() if v > 0}
    if spent:
        listed = ", ".join(f"{n} {v:.2f}" for n, v in sorted(spent.items()))
        print(f"non_paid_spend_ignored:\t{listed}. Spend on non-paid or mixed rows is not in any paid line or in blended_media. Move it to a paid channel row if it was ad spend.")
    if has_value:
        print("channel\tjob_value\tvalue_per_booked_job\tspend_per_1_of_value")
        value_all = sum(v[2] for v in totals.values())
        for name, (spend, booked, value) in totals.items():
            per_value = "n/a" if name == UNATTRIBUTED or (spend == 0 and booked > 0) or not value else f"{spend / value:.3f}"
            print(f"{name}\t{value:.2f}\t{money(value / booked if booked else None)}\t{per_value}")
        print(f"blended_media\t{value_all:.2f}\t{money(value_all / booked_all if booked_all else None)}\t{f'{spend_all / value_all:.3f}' if value_all else 'n/a'}")
        print("job_value_note:\tValue is the CRM figure you supplied, not gross profit. A cheap job and a large job count the same in cost per booked job, so read this table beside it.")
        if blank_value:
            listed = ", ".join(f"{n} {v}" for n, v in sorted(blank_value.items()))
            print(f"blank_job_value:\t{listed} row(s) with booked jobs and a blank job_value. A blank counts as 0, so value per booked job reads too low for these channels. Fill the value or do not use those lines.")
    if extra_cost:
        full = (spend_all + extra_cost) / booked_all if booked_all else None
        line("blended_with_extra_cost", spend_all + extra_cost, booked_all, full, "-", "-", label(booked_all))
    for member_pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == member_pool]
        print(f"pool:\t{member_pool} = {', '.join(members)}. A pooled line cannot be split back out (T07).")
    carriers = []
    if spend_all and booked_all:
        for name, (spend, booked, _) in totals.items():
            if name == UNATTRIBUTED or (spend == 0 and booked > 0):
                continue
            gap = booked / booked_all - spend / spend_all
            if gap >= CARRIER_POINTS:
                carriers.append(f"{name} ({gap * 100:.1f} points)")
    if booked_all:
        print("T08_carrier:\t" + (("carries the blend: " + ", ".join(carriers) + ". Share of booked jobs beats share of spend by the T08 margin. Report it on its own line.") if carriers else "none. No channel's share of booked jobs beats its share of spend by the T08 margin."))
    note = t08_line(unattributed_booked, booked_all)
    if note:
        print(note)
    print("read:\tCost per booked job uses jobs booked in the CRM or booking system. Platform conversions are not booked jobs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
