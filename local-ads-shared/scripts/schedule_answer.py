#!/usr/bin/env python3
"""Ad Schedule vs Answer Rate helper (thresholds T21, T23).

Input CSV columns: bucket, spend, calls, answered. A bucket is one hour, one
day part, or one weekday and hour, written the same way on every row, such as
08, 12-14, or Sat 18. Several rows per bucket are summed. A bucket with fewer
than 20 calls is insufficient_volume. A bucket with at least 20 calls and an
answered rate under 70% (T21) is low_answer. When the spend in low_answer
buckets is at least 15% of all spend, the verdict is schedule_leak (T23). When
no bucket has 20 calls, the verdict is needs_data. --decimal-comma reads money
written 1.200,50. The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from local_ads_common import money_mode, num, read_table  # noqa: E402

MIN_BUCKET_CALLS = 20  # T23, calls in a bucket
LEAK_SHARE = 0.15  # T23, share of all spend
ANSWER_FLOOR = 0.70  # T21, answered share


def main():
    parser = argparse.ArgumentParser(description="Answer rate by hour: csv with bucket, spend, calls, answered")
    parser.add_argument("csv_file")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["bucket", "spend", "calls", "answered"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        buckets = {}
        for index, row in enumerate(rows, start=2):
            name = row["bucket"].strip()
            if not name:
                raise ValueError("row %d: bucket is blank" % index)
            entry = buckets.setdefault(name, [0.0, 0.0, 0.0])
            entry[0] += num(row["spend"], dc)
            entry[1] += num(row["calls"], dc, count=True)
            entry[2] += num(row["answered"], dc, count=True)
        for name, (_, calls, answered) in buckets.items():
            if answered > calls:
                raise ValueError("bucket %s: answered is higher than calls" % name)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    total = sum(v[0] for v in buckets.values())
    if total == 0:
        print("ERROR: needs_data: total spend is zero", file=sys.stderr)
        return 2
    print("bucket\tspend\tshare_of_spend\tcalls\tanswered\tanswered_rate\tlabel")
    leak = judged = 0.0
    for name, (spend, calls, answered) in buckets.items():
        if calls < MIN_BUCKET_CALLS:
            tag, rate = "insufficient_volume", "n/a" if calls == 0 else f"{answered / calls:.1%}"
        else:
            judged += spend
            low = answered / calls < ANSWER_FLOOR
            leak += spend if low else 0.0
            tag, rate = ("low_answer" if low else "ok"), f"{answered / calls:.1%}"
        print(f"{name}\t{spend:.2f}\t{spend / total:.1%}\t{calls:g}\t{answered:g}\t{rate}\t{tag}")
    print(f"spend_in_judged_buckets:\t{judged / total:.1%}")
    print(f"low_answer_spend_share:\t{leak / total:.1%}")
    if judged == 0:
        verdict = "needs_data"
    else:
        verdict = "schedule_leak" if leak / total >= LEAK_SHARE else "within_limit"
    print(f"T23_verdict:\t{verdict}")
    print("read:\tLow answer is a staffing or routing signal. Check call routing and opening hours before cutting ad hours.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
