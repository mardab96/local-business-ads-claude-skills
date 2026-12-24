#!/usr/bin/env python3
"""Meta Lead Form Quality Check helper (thresholds T02, T03, T04, T07, T24, T25).

Input CSV columns: form, spend, leads, spam_or_invalid, reached, booked_jobs.
form is the campaign, ad set, or instant form name. leads is the lead count
Ads Manager shows, spam_or_invalid is how many of them the business discarded as
fake or unusable, reached is how many of the remaining valid leads the business
spoke to (a conversation, not a self-booking), and booked_jobs is how many valid leads
booked. Use only leads old enough to have booked (T02), or the booked columns
look worse than they are. An optional lead_date column does that for you: with
--as-of (the export date) and --lag-days (default 14), a row dated after the
cutoff is immature and left out of every figure, and a maturity line says how
many leads were dropped. Date a row by its newest lead. Without lead_date the
maturity line says it was not checked.
Labels: spam_heavy when spam or invalid leads are at least 20% of leads (T24), judged on leads of at least 30 (T03) even when valid leads are fewer; insufficient_volume under 30 valid leads, which is leads minus spam or invalid (T03); low_contact when 40% or more of
valid leads were never reached (T25); weak_booked_rate when the booked rate on
valid leads is at most 50% of the base rate (T04). The base rate leaves out forms
whose name contains retargeting or remarketing, because those reach people who
already knew the business, and a T04_base line shows it. Several labels join with +,
for example spam_heavy+insufficient_volume. The account row gets the T24 and T25 checks, not T04.
Small account mode (T07): --pool name=a,b (repeatable) sums forms of the same
platform and intent into one line labeled pooled.
The input file is left unchanged.
"""
import argparse
import datetime
import re
import sys

sys.dont_write_bytecode = True
from local_ads_common import (  # noqa: E402
    check_pool_members,
    money_mode,
    name_or_unattributed,
    num,
    parse_day,
    parse_pools,
    read_table,
)

MIN_LEADS = 30  # T03
SPAM_SHARE = 0.20  # T24, share of leads
UNREACHED_SHARE = 0.40  # T25, share of valid leads
WEAK_RATIO = 0.5  # T04


def pct(value):
    return "n/a" if value is None else f"{value:.1%}"


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


def labels(leads, spam, valid, reached, rate, account_rate, pooled):
    found = []
    if leads >= MIN_LEADS and spam / leads >= SPAM_SHARE:
        found.append("spam_heavy")
    if valid < MIN_LEADS:
        found.append("insufficient_volume")
        return "+".join(found)
    if valid and (valid - reached) / valid >= UNREACHED_SHARE:
        found.append("low_contact")
    if account_rate and rate is not None and rate <= WEAK_RATIO * account_rate:
        found.append("weak_booked_rate")
    return "+".join(found) if found else ("pooled" if pooled else "ok")


T01_FLOOR = 20  # T01, booked jobs behind a cost per booked job
RETARGET = re.compile(r"retarget|remarket", re.IGNORECASE)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--pool", action="append", default=[], help="name=form_a,form_b (T07)")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    parser.add_argument("--as-of", help="export date, YYYY-MM-DD (needed with a lead_date column)")
    parser.add_argument("--lag-days", type=int, default=14, help="booking lag in days (T02)")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["form", "spend", "leads", "spam_or_invalid", "reached", "booked_jobs"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        pools = parse_pools(args.pool)
        check_pool_members(pools, [name_or_unattributed(r["form"]) for r in rows])
        has_date = bool(rows) and "lead_date" in rows[0]
        cutoff = None
        immature_rows = 0
        immature_leads = 0.0
        if has_date:
            if not args.as_of:
                raise ValueError("a lead_date column needs --as-of, the export date")
            if args.lag_days < 0:
                raise ValueError("lag-days must be 0 or more")
            as_of = parse_day(args.as_of, args.us_dates)
            cutoff = as_of - datetime.timedelta(days=args.lag_days)
        stats = {}
        for index, row in enumerate(rows, start=2):
            name = name_or_unattributed(row["form"])
            if has_date:
                lead_day = parse_day(row["lead_date"], args.us_dates)
                if lead_day > as_of:
                    raise ValueError("row %d: lead_date %s is after --as-of" % (index, lead_day.isoformat()))
                if lead_day > cutoff:
                    immature_rows += 1
                    immature_leads += num(row["leads"], dc, count=True)
                    continue
            entry = stats.setdefault(pools.get(name, name), [0.0] * 5)
            for i, column in enumerate(["spend", "leads", "spam_or_invalid", "reached", "booked_jobs"]):
                entry[i] += num(row[column], dc, count=column != "spend")
        if has_date and not stats:
            raise ValueError("every row is younger than the booking lag (T02), so no lead is old enough to judge")
        for name, (_, leads, spam, reached, booked) in stats.items():
            if spam > leads:
                raise ValueError("%s: spam_or_invalid is higher than leads" % name)
            if reached > leads - spam:
                raise ValueError("%s: reached is higher than valid leads" % name)
            if booked > leads - spam:
                raise ValueError("%s: booked_jobs is higher than valid leads" % name)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    sums = [sum(v[i] for v in stats.values()) for i in range(5)]
    base = [sum(v[i] for n, v in stats.items() if not RETARGET.search(n)) for i in range(5)]
    base_valid = base[1] - base[2]
    account_rate = base[4] / base_valid if base_valid else None
    self_booked = [n for n, v in stats.items() if v[4] > v[3]]
    pool_names = set(pools.values())
    if has_date:
        print(f"maturity:\t{immature_rows} row(s) with {immature_leads:g} leads are dated after {cutoff.isoformat()} and are left out (T02, {args.lag_days} days)")
    else:
        print("maturity:\tnot checked. Every row must hold only leads at least the booking lag old (T02), or add a lead_date column and --as-of.")
    print("form\tspend\tleads\tcost_per_lead\tspam_share\treach_rate\tbooked_jobs\tbooked_rate\tcost_per_booked\tlabel")

    def line(name, values, tag):
        spend, leads, spam, reached, booked = values
        valid = leads - spam
        rate = booked / valid if valid else None
        print(
            f"{name}\t{spend:.2f}\t{leads:g}\t{money(spend / leads if leads else None)}\t{pct(spam / leads if leads else None)}"
            f"\t{pct(reached / valid if valid else None)}\t{booked:g}\t{pct(rate)}\t{money(spend / booked if booked else None)}\t{tag}"
        )

    for name, values in stats.items():
        spend, leads, spam, reached, booked = values
        valid = leads - spam
        rate = booked / valid if valid else None
        tag = labels(leads, spam, valid, reached, rate, account_rate, name in pool_names) if leads else "insufficient_volume"
        line(name, values, tag)
    line("account", sums, labels(sums[1], sums[2], sums[1] - sums[2], sums[3], None, None, False))
    if account_rate is not None:
        print(f"T04_base:\t{account_rate:.1%} booked rate on valid leads ({base[4]:g} booked of {base_valid:g}), leaving out retargeting and remarketing forms (T04).")
    if self_booked:
        print(f"self_booked_note:\t{', '.join(self_booked)} booked more jobs than reached leads, so some leads booked without a conversation. Reached counts conversations only, so the unreached share for these forms can read too high.")
    thin = [n for n, v in stats.items() if 0 < v[4] < T01_FLOOR]
    if 0 < sums[4] < T01_FLOOR:
        thin.append("account")
    if thin:
        print(f"T01_note:\tcost_per_booked is below the T01 volume floor for {', '.join(thin)}. Arithmetic only: do not rank or move budget on it.")
    for member_pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == member_pool]
        print(f"pool:\t{member_pool} = {', '.join(members)}. A pooled line cannot be split back out (T07).")
    print("read:\tCheap leads that never book are not cheap. Compare forms on cost per booked job once volume allows.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
