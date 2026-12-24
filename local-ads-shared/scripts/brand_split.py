#!/usr/bin/env python3
"""Brand vs Non-Brand Split helper (thresholds T01, T09, T10).

Input CSV columns: segment, spend, booked_jobs. segment is brand or non_brand
(non-brand and nonbrand also parse), one row or several per segment. Prints cost
per booked job for each segment and blended, with the T01 label. T09_verdict is
report_split when brand holds at least 40% of booked jobs, otherwise blended_ok.
T10_verdict is rests_on_brand when brand holds at least 50% of booked jobs, or
when the non-brand cost per booked job is at least 1.5 times the blended cost,
otherwise not_resting_on_brand. The non-brand line must meet the T01 floor for
the cost test, or the verdict is needs_data. Blended jobs below the T01 floor
make both verdicts needs_data. --decimal-comma reads money written 1.200,50.
The input file is left unchanged.
"""
import argparse
import re
import sys

sys.dont_write_bytecode = True
from local_ads_common import money_mode, num, read_table  # noqa: E402

MIN_BOOKED = 20  # T01
BRAND_SHARE = 0.40  # T09, brand share of booked jobs
REST_SHARE = 0.50  # T10, brand share of booked jobs
COST_RATIO = 1.5  # T10, non-brand cost over blended cost


def segment(value):
    text = re.sub(r"[\s_-]+", "", (value or "").strip().lower())
    if text == "brand":
        return "brand"
    if text == "nonbrand":
        return "non_brand"
    raise ValueError("segment must be brand or non_brand, got %r" % value)


def money(value):
    return "n/a" if value is None else f"{value:.2f}"


def label(booked):
    if booked == 0:
        return "no_booked_jobs"
    return "ok" if booked >= MIN_BOOKED else "insufficient_volume"


def main():
    parser = argparse.ArgumentParser(description="Brand vs non-brand split: csv with segment, spend, booked_jobs")
    parser.add_argument("csv_file")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["segment", "spend", "booked_jobs"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        totals = {"brand": [0.0, 0.0], "non_brand": [0.0, 0.0]}
        seen = set()
        for row in rows:
            key = segment(row["segment"])
            seen.add(key)
            totals[key][0] += num(row["spend"], dc)
            totals[key][1] += num(row["booked_jobs"], dc, count=True)
        if seen != {"brand", "non_brand"}:
            raise ValueError("the file needs both a brand and a non_brand segment")
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    spend_all = sum(v[0] for v in totals.values())
    booked_all = sum(v[1] for v in totals.values())
    print("segment\tspend\tbooked_jobs\tcost_per_booked_job\tshare_of_spend\tshare_of_booked\tT01_label")
    for key in ("brand", "non_brand"):
        spend, booked = totals[key]
        cost = spend / booked if booked else None
        share_spend = f"{spend / spend_all:.1%}" if spend_all else "n/a"
        share_booked = f"{booked / booked_all:.1%}" if booked_all else "n/a"
        print(f"{key}\t{spend:.2f}\t{booked:.0f}\t{money(cost)}\t{share_spend}\t{share_booked}\t{label(booked)}")
    blended = spend_all / booked_all if booked_all else None
    print(f"blended\t{spend_all:.2f}\t{booked_all:.0f}\t{money(blended)}\t100.0%\t100.0%\t{label(booked_all)}")
    brand_booked = totals["brand"][1]
    nb_spend, nb_booked = totals["non_brand"]
    if booked_all < MIN_BOOKED:
        t09 = "needs_data"
    else:
        t09 = "report_split" if brand_booked / booked_all >= BRAND_SHARE else "blended_ok"
    if booked_all < MIN_BOOKED:
        t10 = "needs_data"
    elif brand_booked / booked_all >= REST_SHARE:
        t10 = "rests_on_brand"
    elif nb_booked < MIN_BOOKED:
        t10 = "needs_data"
    else:
        t10 = "rests_on_brand" if (nb_spend / nb_booked) >= COST_RATIO * blended else "not_resting_on_brand"
    print(f"T09_verdict:\t{t09}")
    print(f"T10_verdict:\t{t10}")
    print("read:\tBrand searches come from people who already know the business. Judge new demand on the non_brand line.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
