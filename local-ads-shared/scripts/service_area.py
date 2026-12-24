#!/usr/bin/env python3
"""Service Area Spend Check helper (threshold T20).

usage: service_area.py <location report CSV> <in-area list CSV> [--decimal-comma]

Location report columns: location, spend, plus optional clicks, leads,
booked_jobs. The in-area list has one column, location, with one place per row
(city, suburb, county, postcode, or ZIP, spelled the way the report spells it).
An entry that ends with * matches by prefix, so SW1* covers every postcode that
starts with SW1. Matching ignores case and extra spaces. A blank location, or
unknown, other, or not set, is unmapped. Every other location that is not on the
list is out_of_area. Out-of-area spend at or above 10% of all spend is an
area_leak (T20). When unmapped spend alone is at or above that line and the
out-of-area share is below it, the verdict is needs_data, because unmapped spend
could hide a leak. Title rows above the header and Total rows of a raw Google Ads
download are skipped. The input files are left unchanged.
"""
import argparse
import re
import sys

sys.dont_write_bytecode = True
from local_ads_common import money_mode, num, read_table  # noqa: E402

LEAK_SHARE = 0.10  # T20, out-of-area share of spend
UNMAPPED_NAMES = {"", "unknown", "other", "not set", "(not set)", "undefined"}


def norm(text):
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def classify(name, exact, prefixes):
    key = norm(name)
    if key in UNMAPPED_NAMES:
        return "unmapped"
    if key in exact or any(key.startswith(p) for p in prefixes):
        return "in_area"
    return "out_of_area"


def main():
    parser = argparse.ArgumentParser(description="Spend by location against an in-area list")
    parser.add_argument("location_report")
    parser.add_argument("in_area_list")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    try:
        rows = read_table(args.location_report, ["location", "spend"])
        listed = read_table(args.in_area_list, ["location"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        exact, prefixes = set(), []
        for row in listed:
            entry = norm(row["location"])
            if entry.endswith("*") and len(entry) > 1:
                prefixes.append(entry[:-1])
            elif entry:
                exact.add(entry)
        if not exact and not prefixes:
            raise ValueError("the in-area list has no entries")
        optional = [c for c in ("clicks", "leads", "booked_jobs") if c in rows[0]]
        groups = {k: {"locations": set(), "spend": 0.0, **{c: 0.0 for c in optional}} for k in ("in_area", "out_of_area", "unmapped")}
        per_location = {}
        for row in rows:
            name = row["location"].strip()
            kind = classify(name, exact, prefixes)
            spend = num(row["spend"], dc)
            groups[kind]["locations"].add(norm(name))
            groups[kind]["spend"] += spend
            for column in optional:
                groups[kind][column] += num(row[column], dc, count=True) if row[column].strip() else 0.0
            if kind == "out_of_area":
                entry = per_location.setdefault(name, {"spend": 0.0, "leads": 0.0, "booked_jobs": 0.0})
                entry["spend"] += spend
                for column in ("leads", "booked_jobs"):
                    if column in optional and row[column].strip():
                        entry[column] += num(row[column], dc, count=True)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    total = sum(g["spend"] for g in groups.values())
    if total == 0:
        print("ERROR: needs_data: total spend is zero", file=sys.stderr)
        return 2
    print("class\tlocations\tspend\tshare_of_spend\t" + "\t".join(optional if optional else ["extra_columns"]))
    for kind in ("in_area", "out_of_area", "unmapped"):
        g = groups[kind]
        extras = "\t".join(f"{g[c]:g}" for c in optional) if optional else "n/a"
        print(f"{kind}\t{len(g['locations'])}\t{g['spend']:.2f}\t{g['spend'] / total:.1%}\t{extras}")
    print(f"total\t{sum(len(g['locations']) for g in groups.values())}\t{total:.2f}\t100.0%")
    out_share = groups["out_of_area"]["spend"] / total
    unmapped_share = groups["unmapped"]["spend"] / total
    if out_share >= LEAK_SHARE:
        verdict = "area_leak"
    elif unmapped_share >= LEAK_SHARE:
        verdict = "needs_data"
    else:
        verdict = "within_limit"
    print(f"T20_verdict:\t{verdict}")
    if per_location:
        extra = [c for c in ("leads", "booked_jobs") if c in optional]
        print("top_out_of_area:\tlocation\tspend\tshare_of_spend" + "".join("\t" + c for c in extra))
        for name, entry in sorted(per_location.items(), key=lambda kv: (-kv[1]["spend"], kv[0]))[:5]:
            print(f"\t{name}\t{entry['spend']:.2f}\t{entry['spend'] / total:.1%}" + "".join(f"\t{entry[c]:g}" for c in extra))
    if "booked_jobs" in optional and groups["out_of_area"]["booked_jobs"] > 0:
        print(
            f"out_of_area_booked_jobs:\t{groups['out_of_area']['booked_jobs']:g}. "
            "Check that the in-area list is complete before treating this spend as waste."
        )
    print("read:\tA location report shows where clicks came from, not the location setting. Check whether the campaign targets people in the area only (presence) or also people who show interest in it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
