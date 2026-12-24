#!/usr/bin/env python3
"""Ad Platform vs CRM Lead Check helper (thresholds T03, T05).

Input CSV columns: source, platform_reported, crm_leads. platform_reported is
the lead count the ad platform shows for its own conversion action, and
crm_leads is the lead count the CRM or booking system shows for the same source
and dates. Several rows per source are summed. ratio = platform_reported over
crm_leads. A ratio above 1.25 is platform_over and a ratio below 0.75 is
platform_under (T05). Zero CRM leads prints n/a and needs_data. A source with
fewer than 30 CRM leads (T03) prints its ratio as arithmetic and the label
insufficient_volume, because a small count moves the ratio too much to judge.
The ratio is a triage signal only: dates, timezone, conversion definition, and
attribution window must match before it means anything. Google Ads counts can be
fractional under data-driven attribution; a file that writes them with a comma
("117,83") needs --decimal-comma, and a semicolon file with such a cell turns it
on by itself. The input file is left unchanged.
"""
import argparse
import sys

sys.dont_write_bytecode = True
from local_ads_common import money_mode, name_or_unattributed, num, read_table  # noqa: E402

UPPER = 1.25  # T05
LOWER = 0.75  # T05
MIN_LEADS = 30  # T03, CRM leads per source


def main():
    parser = argparse.ArgumentParser(description="Platform lead count against CRM lead count: csv with source, platform_reported, crm_leads")
    parser.add_argument("csv_file")
    parser.add_argument("--decimal-comma", action="store_true", help="counts are written 117,83")
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["source", "platform_reported", "crm_leads"])
        dc = money_mode(rows, args.decimal_comma, ["platform_reported", "crm_leads"])
        totals = {}
        for row in rows:
            entry = totals.setdefault(name_or_unattributed(row["source"]), [0.0, 0.0])
            entry[0] += num(row["platform_reported"], dc, count=True)
            entry[1] += num(row["crm_leads"], dc, count=True)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    print("source\tplatform_reported\tcrm_leads\tratio\tT05_label")
    for name, (platform, crm) in totals.items():
        if crm == 0:
            ratio, tag = "n/a", "needs_data"
        else:
            value = platform / crm
            ratio = f"{value:.2f}"
            if crm < MIN_LEADS:
                tag = "insufficient_volume"
            else:
                tag = "platform_over" if value > UPPER else "platform_under" if value < LOWER else "within_band"
        print(f"{name}\t{platform:g}\t{crm:g}\t{ratio}\t{tag}")
    print("read:\tRatio is a triage signal, not truth. Match dates, timezone, conversion definition, and attribution window first (T05).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
