#!/usr/bin/env python3
"""Lead To Booked By Campaign helper (thresholds T02, T03, T04, T07, T08).

Input CSV columns: campaign, lead_date, booked_date. A blank booked_date means
the lead has not booked. An optional existing_patient column (or exclude) holds
yes for an existing-patient or repeat row, which is left out of every figure and
counted on an excluded line. Dates are YYYY-MM-DD, optionally with a time of day.
A blank campaign is read as unattributed (T08). --as-of is required: it is the
export date. A lead counts toward a booked rate only when it is at least
--lag-days old on that date (T02, default 14 days). Younger leads are reported
as immature and left out of every rate. A campaign with fewer than 30 matured
leads is insufficient_volume (T03). A campaign whose booked rate is at most 50%
of the base rate is weak_booked_rate (T04). The base rate leaves out the
unattributed row, which cannot be a campaign and never gets a T04 label (it
prints unattributed, or insufficient_volume under the floor). A T04_base line shows it.
Optional --spend FILE
(columns campaign, spend) adds cost per matured lead and cost per booked job.
That spend must cover only leads dated on or before the maturity date.
Optional --from and --to (YYYY-MM-DD, both inclusive) keep only leads whose
lead_date falls in that range, for a weekly cohort. A lead_window line shows the
range. Without them every lead is read.
Small account mode (T07): --pool name=a,b (repeatable) sums campaigns of the
same platform and intent into one line labeled pooled. A pooled line cannot be
split back out. The input file is left unchanged.
"""
import argparse
import datetime
import sys

sys.dont_write_bytecode = True
from local_ads_common import (  # noqa: E402
    UNATTRIBUTED,
    check_pool_members,
    money_mode,
    name_or_unattributed,
    num,
    parse_day,
    parse_pools,
    read_table,
    t08_line,
    yes_no,
)

MIN_MATURED = 30  # T03, matured leads per campaign
WEAK_RATIO = 0.5  # T04, campaign rate over account rate
DEFAULT_LAG = 14  # T02, days between lead and booking


def pct(value):
    return "n/a" if value is None else f"{value:.1%}"


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


T01_FLOOR = 20  # T01, booked jobs behind a cost per booked job


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--lag-days", type=int, default=DEFAULT_LAG, help="booking lag in days (T02)")
    parser.add_argument("--spend", help="CSV with columns campaign, spend")
    parser.add_argument("--pool", action="append", default=[], help="name=campaign_a,campaign_b (T07)")
    parser.add_argument("--from", dest="date_from", help="first lead date to keep, YYYY-MM-DD")
    parser.add_argument("--to", dest="date_to", help="last lead date to keep, YYYY-MM-DD")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    try:
        if args.lag_days < 0:
            raise ValueError("lag-days must be 0 or more")
        rows = read_table(args.csv_file, ["campaign", "lead_date", "booked_date"])
        flag = next((c for c in ("existing_patient", "exclude") if c in rows[0]), None)
        dropped = []
        if flag:
            kept = []
            for index, row in enumerate(rows, start=2):
                try:
                    drop = yes_no(row[flag]) if row[flag].strip() else False
                except ValueError:
                    raise ValueError("row %d: %s must be yes or no, got %r" % (index, flag, row[flag]))
                if drop:
                    dropped.append(row)
                else:
                    kept.append(row)
            if not kept:
                raise ValueError("every row is marked in %s, so no lead is left" % flag)
            rows = kept
        as_of = parse_day(args.as_of, args.us_dates)
        cutoff = as_of - datetime.timedelta(days=args.lag_days)
        pools = parse_pools(args.pool)
        date_from = parse_day(args.date_from, args.us_dates) if args.date_from else None
        date_to = parse_day(args.date_to, args.us_dates) if args.date_to else None
        if date_from and date_to and date_from > date_to:
            raise ValueError("--from is after --to")
        excluded = 0
        for row in dropped:
            lead = parse_day(row["lead_date"], args.us_dates)
            if not ((date_from and lead < date_from) or (date_to and lead > date_to)):
                excluded += 1
        check_pool_members(pools, [name_or_unattributed(r["campaign"]) for r in rows])
        stats = {}
        for index, row in enumerate(rows, start=2):
            name = name_or_unattributed(row["campaign"])
            lead = parse_day(row["lead_date"], args.us_dates)
            booked = parse_day(row["booked_date"], args.us_dates) if row["booked_date"].strip() else None
            if lead > as_of:
                raise ValueError("row %d: lead_date %s is after --as-of" % (index, lead.isoformat()))
            if booked and booked < lead:
                raise ValueError("row %d: booked_date is before lead_date" % index)
            if booked and booked > as_of:
                raise ValueError("row %d: booked_date %s is after --as-of" % (index, booked.isoformat()))
            if (date_from and lead < date_from) or (date_to and lead > date_to):
                continue
            entry = stats.setdefault(pools.get(name, name), [0, 0, 0, 0])
            entry[0] += 1
            if lead <= cutoff:
                entry[1] += 1
                entry[3] += 1 if booked else 0
            else:
                entry[2] += 1
        spend = None
        if args.spend:
            table = read_table(args.spend, ["campaign", "spend"])
            dc = money_mode(table, args.decimal_comma, ["spend"])
            spend = {}
            for row in table:
                key = name_or_unattributed(row["campaign"])
                key = pools.get(key, key)
                spend[key] = spend.get(key, 0.0) + num(row["spend"], dc)
            missing = sorted(name for name in stats if name != UNATTRIBUTED and name not in spend)
            if missing:
                raise ValueError("--spend has no row for: " + ", ".join(missing))
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    leads_all = sum(v[0] for v in stats.values())
    matured_all = sum(v[1] for v in stats.values())
    immature_all = sum(v[2] for v in stats.values())
    booked_all = sum(v[3] for v in stats.values())
    base_matured = matured_all - (stats[UNATTRIBUTED][1] if UNATTRIBUTED in stats else 0)
    base_booked = booked_all - (stats[UNATTRIBUTED][3] if UNATTRIBUTED in stats else 0)
    account_rate = base_booked / base_matured if base_matured else None
    pool_names = set(pools.values())
    print(f"maturity:\tleads dated after {cutoff.isoformat()} are immature (T02, {args.lag_days} days) and are left out of every rate")
    if flag:
        print(f"excluded:\t{excluded} existing-patient or repeat row(s) marked in {flag} are left out of every figure")
    if date_from or date_to:
        print(f"lead_window:\tonly leads dated {date_from.isoformat() if date_from else 'any'} to {date_to.isoformat() if date_to else 'any'} are read")
    head = "campaign\tleads\tmatured\timmature\tbooked\tbooked_rate"
    if spend is not None:
        head += "\tspend\tcost_per_matured_lead\tcost_per_booked"
    print(head + "\tlabel")

    def line(name, leads, matured, immature, booked, label, spend_value):
        rate = booked / matured if matured else None
        text = f"{name}\t{leads}\t{matured}\t{immature}\t{booked}\t{pct(rate)}"
        if spend is not None:
            if spend_value is None:
                text += "\tn/a\tn/a\tn/a"
            else:
                per_lead = spend_value / matured if matured else None
                per_booked = spend_value / booked if booked else None
                text += f"\t{spend_value:.2f}\t{money(per_lead)}\t{money(per_booked)}"
        print(text + "\t" + label)

    unattributed_booked = 0
    for name, (leads, matured, immature, booked) in stats.items():
        rate = booked / matured if matured else None
        if matured < MIN_MATURED:
            tag = "insufficient_volume"
        elif name == UNATTRIBUTED:
            tag = "unattributed"
        elif account_rate and rate <= WEAK_RATIO * account_rate:
            tag = "weak_booked_rate"
        else:
            tag = "pooled" if name in pool_names else "ok"
        if name == UNATTRIBUTED:
            unattributed_booked += booked
        line(name, leads, matured, immature, booked, tag, spend.get(name) if spend else None)
    account_tag = "ok" if matured_all >= MIN_MATURED else "insufficient_volume"
    spend_total = sum(v for k, v in spend.items() if k in stats) if spend else None
    line("account", leads_all, matured_all, immature_all, booked_all, account_tag, spend_total)
    if UNATTRIBUTED in stats and account_rate is not None:
        print(f"T04_base:\t{account_rate:.1%} booked rate on matured leads ({base_booked} booked of {base_matured}), leaving out the unattributed row (T04).")
    for member_pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == member_pool]
        print(f"pool:\t{member_pool} = {', '.join(members)}. A pooled line cannot be split back out (T07).")
    if spend is not None:
        print(f"spend_note:\tspend must cover only leads dated on or before {cutoff.isoformat()}, or the cost columns overstate cost")
        thin = [n for n, v in stats.items() if n != UNATTRIBUTED and 0 < v[3] < T01_FLOOR and spend.get(n) is not None]
        if 0 < booked_all < T01_FLOOR:
            thin.append("account")
        if thin:
            print(f"T01_note:\tcost_per_booked is below the T01 volume floor for {', '.join(thin)}. Arithmetic only: do not rank or move budget on it.")
    note = t08_line(unattributed_booked, booked_all)
    if note:
        print(note)
    print("read:\tBooked rate counts only matured leads. A weak campaign is a review flag, not a stop order.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
