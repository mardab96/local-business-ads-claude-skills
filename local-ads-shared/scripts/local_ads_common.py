"""Shared parsing for the local-ads helpers. Standard library only.

num():        "1,200.50", "$1,200.50", "EUR 500", "500 zl", "PLN 500" all parse.
              Commas must be thousands separators, so a European decimal comma
              ("1.200,50") is rejected instead of misread. With
              decimal_comma=True (the --decimal-comma flag) the reverse holds:
              "1.200,50" and "1200,50" parse, and a dot may only group
              thousands.
parse_day():  "2026-11-01", "2026-11-01 09:30", "2026-11-01 09:30:15",
              "2026-11-01T09:30:15Z" all parse. Time of day is validated and
              then dropped, so ages are counted in whole days. MM/DD/YYYY
              parses only with us=True (the --us-dates flag).
yes_no():     yes, y, true, 1, answered parse as True; no, n, false, 0, missed,
              voicemail parse as False. Anything else raises ValueError.
read_table(): reads a CSV with a comma or semicolon delimiter, lower-cases
              headers, trims them, turns spaces and dashes into underscores, and drops a
              trailing unit in brackets, so "Spend (USD)" reads as spend. When a
              required column is missing, one export synonym is used instead:
              cost, amount_spent -> spend; campaign_name -> campaign;
              channel_name -> channel. A column that already has the required
              name always wins. Every renamed header prints a header_mapping
              line on stderr, so a CSV on stdout stays clean. A missing column
              error lists the headers that were found. The result is a list of
              dicts that also carries the detected delimiter.
money_mode(): True when --decimal-comma was passed, or when the file uses a
              semicolon delimiter and a money cell looks like 1.200,50.
name_or_unattributed(): a blank channel or campaign becomes "unattributed".
t08_line():   the T08 note when unattributed booked jobs are 10% or more.
parse_pools():  --pool name=a,b specs, with the T07 checks.
apply_window(): the T07 rolling window for a file with a date column.
"""
import csv
import datetime
import io
import os
import re
import sys

_CODES = re.compile(r"(PLN|USD|EUR|GBP)", re.IGNORECASE)
_SYMBOLS = ("$", "\u20ac", "\u00a3", "z\u0142", "Z\u0141")
_SPACES = re.compile(r"[\s\u00a0\u202f]+")
_GROUPED = re.compile(r"^\d{1,3}(,\d{3})+(\.\d+)?$")
_PLAIN = re.compile(r"^(\d+(\.\d*)?|\.\d+)$")
_EU_FORMS = re.compile(r"^(\d{1,3}(\.\d{3})+(,\d+)?|\d+,\d+)$")
_EU_MONEY = re.compile(r"^\d{1,3}(\.\d{3})*,\d{2}$")
_TIME = r"(\d{2}:\d{2}(?::\d{2})?(?:\.\d+)?)(?:Z|[+-]\d{2}:?\d{2})?"
_STAMP = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:[ T]" + _TIME + r")?$")
_US = re.compile(r"^(\d{1,2})/(\d{1,2})/(\d{4})(?:[ T]" + _TIME + r")?$")

UNATTRIBUTED = "unattributed"
T08_SHARE = 0.10  # T08, share of booked jobs
T08_TEXT = (
    "unattributed booked jobs are at least 10% of the total, so they can change a channel ranking. "
    "Start capturing the source and campaign when the lead is created."
)
YES = {"yes", "y", "true", "1", "answered", "answered call", "received", "connected", "completed", "human", "live", "answered by agent"}
NO = {"no", "n", "false", "0", "missed", "voicemail", "abandoned", "abandoned call", "no answer", "unanswered", "not answered", "busy", "failed", "cancelled", "canceled", "missed call", "dropped"}


class Table(list):
    """Rows from read_table. The delimiter attribute holds the one that was detected."""

    delimiter = ","


def _strip_money(value):
    text = "" if value is None else str(value)
    text = _CODES.sub("", text)
    for symbol in _SYMBOLS:
        text = text.replace(symbol, "")
    return _SPACES.sub("", text)


def num(value, decimal_comma=False, count=False):
    """Return a finite, non-negative float or raise ValueError."""
    text = _strip_money(value)
    if count and not decimal_comma and re.fullmatch(r"[1-9]\d{0,2}(\.\d{3})+", text):
        raise ValueError("a count such as %r looks like thousands written with a dot; remove the dot" % str(value))
    if decimal_comma and ("," in text or "." in text):
        if not _EU_FORMS.match(text):
            raise ValueError("with --decimal-comma use 1.200,50 or 1200,50, got %r" % str(value))
        text = text.replace(".", "").replace(",", ".")
    elif "," in text:
        if not _GROUPED.match(text):
            raise ValueError(
                "comma must be a thousands separator, got %r; rerun with --decimal-comma if this file writes decimals with a comma"
                % str(value)
            )
        text = text.replace(",", "")
    if not _PLAIN.match(text):
        raise ValueError("not a non-negative number: %r" % str(value))
    return float(text)


def yes_no(value):
    """Return True or False for an answered or booked flag, else raise ValueError.

    Call tracker status words map too: received, connected, and completed are yes;
    missed, abandoned, no answer, voicemail, and busy are no. Case, underscores,
    and dashes do not matter.
    """
    text = re.sub(r"[\s_-]+", " ", ("" if value is None else str(value)).strip().lower())
    if text in YES:
        return True
    if text in NO:
        return False
    raise ValueError("expected yes or no, got %r" % str(value))


_CLOCK = re.compile(r"^(\d+):([0-5]\d)(?::([0-5]\d))?$")


def seconds_value(value, decimal_comma=False):
    """Return call length in seconds from plain seconds or a clock value such as 1:15 or 0:01:15."""
    text = ("" if value is None else str(value)).strip()
    match = _CLOCK.match(text)
    if match:
        parts = [int(p) for p in match.groups() if p is not None]
        while len(parts) < 3:
            parts.insert(0, 0)
        return float(parts[0] * 3600 + parts[1] * 60 + parts[2])
    return num(text, decimal_comma)


def parse_day(value, us=False):
    """Return a datetime.date from YYYY-MM-DD, or MM/DD/YYYY when us is true."""
    text = "" if value is None else str(value).strip()
    match = _US.match(text)
    if match:
        if not us:
            raise ValueError(
                "date %r is not YYYY-MM-DD; convert it, or rerun with --us-dates if it is MM/DD/YYYY" % text
            )
        month, day, year = int(match.group(1)), int(match.group(2)), int(match.group(3))
        text = "%04d-%02d-%02d" % (year, month, day) + (" " + match.group(4) if match.group(4) else "")
    match = _STAMP.match(text)
    if not match:
        raise ValueError(
            "date must be YYYY-MM-DD, optionally followed by HH:MM or HH:MM:SS "
            "after a space or T, got %r" % text
        )
    day = datetime.date.fromisoformat(match.group(1))
    if match.group(2):
        parts = [int(float(part)) for part in match.group(2).split(":")]
        datetime.time(parts[0], parts[1], parts[2] if len(parts) > 2 else 0)
    return day


_UNIT = re.compile(r"\s*[\(\[][^)\]]*[\)\]]\s*$")
ALIASES = {
    "cost": "spend",
    "amount_spent": "spend",
    "campaign_name": "campaign",
    "channel_name": "channel",
    "duration": "duration_seconds",
    "call_duration": "duration_seconds",
    "call_length": "duration_seconds",
    "call_status": "answered",
    "status": "answered",
    "call_answered": "answered",
}


def _squash(text):
    return re.sub(r"[\s-]+", "_", (text or "").replace("\ufeff", "").strip().lower())


def normalise_header(text):
    """Lower-case, trim, turn spaces into underscores, and drop a trailing unit such as (USD)."""
    return _squash(_UNIT.sub("", (text or "").replace("\ufeff", "").strip()))


def _map_header(cells, required):
    header = [normalise_header(cell) for cell in cells]
    renamed = {i for i, cell in enumerate(cells) if header[i] != _squash(cell)}
    for target in required:
        if target in header:
            continue
        for i, name in enumerate(header):
            if ALIASES.get(name) == target:
                header[i] = target
                renamed.add(i)
                break
    return header, renamed


def _is_total_row(cells):
    first = next((cell.strip().lower() for cell in cells if cell.strip()), "")
    return first == "total" or first.startswith("total:")


def read_table(path, required):
    """Return rows as dicts keyed by normalised header. Raise ValueError with the headers found.

    Report title and date-range rows above the header are skipped, and rows that
    start with Total or Total: (the totals rows of a Google Ads download) are dropped."""
    with open(path, newline="", encoding="utf-8-sig") as handle:
        text = handle.read()
    top = text.splitlines()[:12]
    delimiter = ";" if sum(line.count(";") for line in top) > sum(line.count(",") for line in top) else ","
    raw = list(csv.reader(io.StringIO(text), delimiter=delimiter))
    if not raw:
        raise ValueError("%s: no data rows" % path)
    start = 0
    for index in range(min(len(raw), 12)):
        header, renamed = _map_header(raw[index], required)
        if set(required) <= set(header):
            start = index
            break
    else:
        header, renamed = _map_header(raw[0], required)
    if not set(required) <= set(header):
        raise ValueError(
            "required columns: %s; headers found: %s" % (", ".join(required), ", ".join(h for h in header if h) or "none")
        )
    if start:
        print("header_row:\t%s: skipped %d rows above the header" % (os.path.basename(path), start), file=sys.stderr)
    if renamed:
        pairs = "; ".join("%s -> %s" % (raw[start][i].replace("\ufeff", "").strip(), header[i]) for i in sorted(renamed))
        print("header_mapping:\t%s: %s" % (os.path.basename(path), pairs), file=sys.stderr)
    rows = Table()
    rows.delimiter = delimiter
    for cells in raw[start + 1:]:
        if not any(cell.strip() for cell in cells) or _is_total_row(cells):
            continue
        cells = cells + [""] * (len(header) - len(cells))
        rows.append(dict(zip(header, cells)))
    if not rows:
        raise ValueError("%s: no data rows" % path)
    return rows


def money_mode(table, flag, columns):
    """Return True when money cells use a decimal comma: the flag, or a semicolon file with a 1.200,50 style cell."""
    if flag:
        return True
    if getattr(table, "delimiter", ",") != ";":
        return False
    return any(_EU_MONEY.match(_strip_money(row.get(column))) for row in table for column in columns)


def name_or_unattributed(value):
    """Blank channel or campaign names become unattributed (T08)."""
    text = (value or "").strip()
    return UNATTRIBUTED if not text or text.lower() == UNATTRIBUTED else text


def t08_line(unattributed, total):
    """Return the T08 note line when unattributed booked jobs are at least 10% of the total, else None."""
    if total and unattributed / total >= T08_SHARE:
        return "T08:\t" + T08_TEXT
    return None


def segment_of(name):
    lowered = name.lower()
    if re.search(r"non[_\s-]?brand", lowered):
        return "non_brand"
    if "brand" in lowered:
        return "brand"
    return "other"


def platform_of(name):
    return re.split(r"[_\s-]+", name.strip().lower())[0]


def is_retargeting(name):
    return bool(re.search(r"re[_\s-]?target|re[_\s-]?market", name.lower()))


def parse_pools(specs):
    """Return {member: pool name}. Enforce T07: no brand with non-brand, no retargeting with prospecting, no cross-platform pool."""
    members_to_pool = {}
    for spec in specs or []:
        name, sep, rest = spec.partition("=")
        name = name.strip()
        members = [m.strip() for m in rest.split(",") if m.strip()]
        if not sep or not name or len(members) < 2:
            raise ValueError("--pool needs name=first,second (at least two members), got %r" % spec)
        kinds = {segment_of(m) for m in members}
        if "brand" in kinds and len(kinds) > 1:
            raise ValueError("never pool brand with a campaign that is not brand (T07): %s" % spec)
        if len({is_retargeting(m) for m in members}) > 1:
            raise ValueError("never pool retargeting or remarketing with prospecting (T07): %s" % spec)
        if len({platform_of(m) for m in members}) > 1:
            raise ValueError(
                "never pool across platforms (T07): %s. Members must start with the same platform word, such as google_ or meta_" % spec
            )
        for member in members:
            if member in members_to_pool:
                raise ValueError("%s is in two pools" % member)
            members_to_pool[member] = name
    return members_to_pool


def check_pool_members(pools, found):
    missing = sorted(m for m in pools if m not in set(found))
    if missing:
        raise ValueError("pool member not found in the file: %s; names found: %s" % (", ".join(missing), ", ".join(sorted(set(found)))))


def apply_window(rows, column, window_days, as_of, us_dates, row_days=1):
    """Return (rows kept, window line) for the T07 rolling window. Raise ValueError on bad input.

    A row dated D covers row_days days from D (1 for a daily or per-call row, 7 for a weekly row dated by
    its first day). It is kept when it overlaps the window, so a week that straddles the window start
    is not dropped."""
    if row_days < 1:
        raise ValueError("row-days must be 1 or more")
    if window_days < 1:
        raise ValueError("window-days must be 1 or more")
    if column not in rows[0]:
        raise ValueError("--window-days needs a %s column; headers found: %s" % (column, ", ".join(rows[0])))
    days = [parse_day(r[column], us_dates) for r in rows]
    end = parse_day(as_of, us_dates) if as_of else max(days)
    start = end - datetime.timedelta(days=window_days - 1)
    kept = [r for r, d in zip(rows, days) if d <= end and d + datetime.timedelta(days=row_days - 1) >= start]
    if not kept:
        raise ValueError("no rows dated %s..%s" % (start.isoformat(), end.isoformat()))
    line = "window:\t%s..%s (%d days)" % (start.isoformat(), end.isoformat(), window_days)
    if row_days > 1:
        line += ", rows of %d days kept when they overlap the window" % row_days
    first = min(days)
    if first > start:
        line += "\ncoverage_note:\tthe first date in the file is %s, later than the window start %s, so the window holds %d of %d days. A cost or rate from a partial window is not comparable with a full one. If the export did start earlier, ask for the full range." % (
            first.isoformat(), start.isoformat(), (end - first).days + 1, window_days)
    return kept, line
