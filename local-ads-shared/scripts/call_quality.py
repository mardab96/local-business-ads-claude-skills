#!/usr/bin/env python3
"""Call Quality By Campaign helper (thresholds T07, T21, T22).

Input CSV columns: campaign, duration_seconds, answered, plus an optional
call_date column (lead_date is read when call_date is missing, so one call export
can serve this helper and lead_to_booked.py). Headers "Duration", "Call duration", and "Call length" read
as duration_seconds, and "Call status" or "Status" reads as answered. answered
is yes or no (also y, n, true, false, 1, 0, answered, received, connected,
missed, abandoned, no answer, voicemail, busy). duration_seconds is a number
of seconds, or a clock value such as 1:15. A campaign with fewer than 30 calls
is insufficient_volume (T21). A campaign with an answered rate under 70% is
low_answer_rate (T21). Of the answered calls, a call qualifies when it lasts at
least 60 seconds (T22); a campaign where fewer than 50% of answered calls
qualify is short_calls (T22). Both problems give low_answer_and_short. A blank
campaign is unattributed. A blank duration is fine on an unanswered call, since
duration is read only for answered calls.
Small account mode (T07): --window-days N keeps calls dated in the N days that
end on the latest date (or --as-of), and --pool name=a,b (repeatable) sums
campaigns of the same platform and intent into one line labeled pooled.
The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from local_ads_common import (  # noqa: E402
    apply_window,
    check_pool_members,
    name_or_unattributed,
    num,
    seconds_value,
    parse_pools,
    read_table,
    yes_no,
)

MIN_CALLS = 30  # T21, calls per campaign
ANSWER_FLOOR = 0.70  # T21, answered share
DURATION_FLOOR = 60  # T22, seconds
QUALIFIED_FLOOR = 0.50  # T22, share of answered calls that reach the duration floor


def pct(value):
    return "n/a" if value is None else f"{value:.1%}"


def label(calls, answered, qualified, pooled):
    if calls < MIN_CALLS:
        return "insufficient_volume"
    low_answer = answered / calls < ANSWER_FLOOR
    short = answered > 0 and qualified / answered < QUALIFIED_FLOOR
    if low_answer and short:
        return "low_answer_and_short"
    if low_answer:
        return "low_answer_rate"
    if short:
        return "short_calls"
    return "pooled" if pooled else "ok"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--pool", action="append", default=[], help="name=campaign_a,campaign_b (T07)")
    parser.add_argument("--window-days", type=int, help="T07 window; needs a call_date column")
    parser.add_argument("--as-of", help="last date of the window, default the latest date in the file")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["campaign", "duration_seconds", "answered"])
        pools = parse_pools(args.pool)
        check_pool_members(pools, [name_or_unattributed(r["campaign"]) for r in rows])
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    window_line = None
    if args.window_days is not None:
        try:
            column = "call_date" if "call_date" in rows[0] or "lead_date" not in rows[0] else "lead_date"
            rows, window_line = apply_window(rows, column, args.window_days, args.as_of, args.us_dates)
        except ValueError as error:
            print("ERROR: needs_data:", error, file=sys.stderr)
            return 2
    stats = {}
    try:
        for index, row in enumerate(rows, start=2):
            name = name_or_unattributed(row["campaign"])
            entry = stats.setdefault(pools.get(name, name), [0, 0, 0])
            entry[0] += 1
            if yes_no(row["answered"]):
                seconds = seconds_value(row["duration_seconds"])
                entry[1] += 1
                entry[2] += 1 if seconds >= DURATION_FLOOR else 0
    except ValueError as error:
        print(f"ERROR: needs_data: invalid or missing duration or answered flag ({error})", file=sys.stderr)
        return 2
    pool_names = set(pools.values())
    if window_line:
        print(window_line)
    print(f"duration_floor_seconds:\t{DURATION_FLOOR} (T22)")
    print("campaign\tcalls\tanswered\tanswered_rate\tqualified\tqualified_share_of_answered\tlabel")
    totals = [0, 0, 0]
    for name, (calls, answered, qualified) in stats.items():
        totals = [totals[0] + calls, totals[1] + answered, totals[2] + qualified]
        share = qualified / answered if answered else None
        print(f"{name}\t{calls}\t{answered}\t{pct(answered / calls)}\t{qualified}\t{pct(share)}\t{label(calls, answered, qualified, name in pool_names)}")
    calls, answered, qualified = totals
    share = qualified / answered if answered else None
    print(f"account\t{calls}\t{answered}\t{pct(answered / calls)}\t{qualified}\t{pct(share)}\t{label(calls, answered, qualified, False)}")
    for member_pool in sorted(pool_names):
        members = [m for m, p in pools.items() if p == member_pool]
        print(f"pool:\t{member_pool} = {', '.join(members)}. A pooled line cannot be split back out (T07).")
    print("read:\tA qualified call is a signal, not a booked job. Check booked jobs by campaign before moving budget.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
