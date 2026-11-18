#!/usr/bin/env python3
"""UTM And Click ID Check helper (thresholds T11, T14).

Input CSV columns: lead_date, source, gclid, booked_date. Optional columns:
gbraid, wbraid (counted as Google click IDs), fbclid, meta_lead_id (either one
counts as the Meta ID, so instant-form leads that carry only a lead ID are not
counted as missing), utm_source, and medium or utm_medium. A blank booked_date
means the lead has not booked. A row is paid only when its source is clearly
paid: google ads, adwords, google cpc, google ppc, gads for Google; meta, meta
ads, facebook ads, instagram ads, fb ads, paid social for Meta. A bare google,
facebook, instagram, fb, or ig is paid only when the medium column says cpc,
ppc, paid, or paid social, because many CRMs write the same word for organic
search and Business Profile leads. Those bare rows without a paid medium are
left out and counted only on an unclear_source_rows line, never in not_paid_rows. A blank source is counted on
its own blank_source_rows line, not as paid and not as organic, so read it as
needs_data. Add names with
--paid-sources, for example --paid-sources "google=google ppc" --paid-sources
"meta=fb ads". Every other row, including organic, google business profile,
referral, and direct, is not paid and is left out. --as-of is required: it is
the export date.
Capture share is the share of paid leads that carry a stored click ID. A source
with fewer than 30 paid leads is insufficient_volume, and a share under 80% is
capture_gap (T11). For booked Google leads the helper counts those with an ID
whose lead date is at most 90 days before --as-of (importable), those older than
that (too_old), and those with no ID (T14). The lead date stands in for the
click date, so treat the 90-day count as an estimate for the days it uses.
Meta gets counts only: no day limit is checked for Meta. With a utm_source
column the helper also lists each spelling of the value and its count, over every row, paid or not.
The input file is left unchanged.
"""
import argparse
import re
import datetime
import sys

sys.dont_write_bytecode = True
from local_ads_common import parse_day, read_table  # noqa: E402

MIN_LEADS = 30  # T11, paid leads per source
CAPTURE_FLOOR = 0.80  # T11, share of paid leads with a stored click ID
GOOGLE_DAYS = 90  # T14, days from the click


GOOGLE_PAID = {"google ads", "adwords", "google cpc", "google ppc", "gads"}
META_PAID = {"meta", "meta ads", "facebook ads", "instagram ads", "fb ads", "paid social"}
BARE_GOOGLE = {"google"}
BARE_META = {"facebook", "instagram", "fb", "ig"}
PAID_MEDIUM = {"cpc", "ppc", "paid", "paid social", "paidsocial", "paid search", "paid media"}


def squash(value):
    return re.sub(r"[\s_\-/]+", " ", (value or "").strip().lower())


def source_of(value, medium, google_names, meta_names):
    """Return (kind, unclear). A bare platform name needs a paid medium to be paid."""
    text = squash(value)
    if not text:
        return "blank", False
    if text in google_names:
        return "google", False
    if text in meta_names:
        return "meta", False
    if text in BARE_GOOGLE or text in BARE_META:
        if squash(medium) in PAID_MEDIUM:
            return ("google" if text in BARE_GOOGLE else "meta"), False
        return "other", not squash(medium)
    return "other", False


def has(row, columns):
    return any((row.get(column) or "").strip() for column in columns)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", required=True, help="export date, YYYY-MM-DD")
    parser.add_argument("--us-dates", action="store_true", help="read dates as MM/DD/YYYY")
    parser.add_argument("--paid-sources", action="append", default=[], help='extra paid source names, such as "google=google ppc" or "meta=fb ads"')
    args = parser.parse_args()
    try:
        rows = read_table(args.csv_file, ["lead_date", "source", "gclid", "booked_date"])
        google_names, meta_names = set(GOOGLE_PAID), set(META_PAID)
        for spec in args.paid_sources:
            kind, _, names = spec.partition("=")
            if kind.strip().lower() not in ("google", "meta") or not names.strip():
                raise ValueError("--paid-sources needs google=name,name or meta=name,name, got %r" % spec)
            (google_names if kind.strip().lower() == "google" else meta_names).update(squash(n) for n in names.split(",") if n.strip())
        as_of = parse_day(args.as_of, args.us_dates)
        stats = {"google": [0, 0], "meta": [0, 0]}
        booked = {"google": [0, 0, 0, 0], "meta": [0, 0, 0, 0]}
        utm_counts = {}
        other = 0
        blank = 0
        unclear = 0
        for index, row in enumerate(rows, start=2):
            lead = parse_day(row["lead_date"], args.us_dates)
            done = parse_day(row["booked_date"], args.us_dates) if row["booked_date"].strip() else None
            if lead > as_of:
                raise ValueError("row %d: lead_date is after --as-of" % index)
            if done and done < lead:
                raise ValueError("row %d: booked_date is before lead_date" % index)
            medium = row.get("medium") or row.get("utm_medium") or ""
            kind, bare = source_of(row["source"], medium, google_names, meta_names)
            if "utm_source" in row:
                value = row["utm_source"].strip() or "(blank)"
                utm_counts[value] = utm_counts.get(value, 0) + 1
            if kind == "blank":
                blank += 1
                continue
            if kind == "other":
                if bare:
                    unclear += 1
                else:
                    other += 1
                continue
            has_id = has(row, ["gclid", "gbraid", "wbraid"]) if kind == "google" else has(row, ["fbclid", "meta_lead_id"])
            stats[kind][0] += 1
            stats[kind][1] += 1 if has_id else 0
            if done:
                booked[kind][0] += 1
                if not has_id:
                    booked[kind][3] += 1
                elif kind == "google":
                    old = (as_of - lead) > datetime.timedelta(days=GOOGLE_DAYS)
                    booked[kind][2 if old else 1] += 1
                else:
                    booked[kind][1] += 1
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    print(f"as_of:\t{as_of.isoformat()}")
    print("source\tpaid_leads\twith_click_id\tcapture_share\tT11_label")
    for kind in ("google", "meta"):
        leads, with_id = stats[kind]
        if leads == 0:
            print(f"{kind}\t0\t0\tn/a\tneeds_data")
            continue
        share = with_id / leads
        tag = "insufficient_volume" if leads < MIN_LEADS else "capture_gap" if share < CAPTURE_FLOOR else "ok"
        print(f"{kind}\t{leads}\t{with_id}\t{share:.1%}\t{tag}")
    total, ok_rows, old, missing = booked["google"]
    print(f"google_booked:\t{total}; importable (ID, lead within {GOOGLE_DAYS} days, T14) {ok_rows}; too_old {old}; no_id {missing}")
    total, with_id, _, missing = booked["meta"]
    print(f"meta_booked:\t{total}; with fbclid or meta_lead_id {with_id}; no_id {missing}")
    if utm_counts:
        spellings = ", ".join(f"{k} x{v}" for k, v in sorted(utm_counts.items(), key=lambda kv: (-kv[1], kv[0])))
        print(f"utm_source_spellings:\t{spellings}")
    print(f"not_paid_rows:\t{other}")
    if blank:
        print(f"blank_source_rows:\t{blank} (no source on the lead, so it is not counted as paid or as organic. Treat it as needs_data until the source is known)")
    if unclear:
        print(f"unclear_source_rows:\t{unclear} (a bare google, facebook, instagram, fb, or ig with no medium; left out of the paid leads and not counted in not_paid_rows. Add a medium column or --paid-sources to count them)")
    print("read:\tCapture share is judged on paid leads only. Lead date stands in for click date in the 90 day count.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
