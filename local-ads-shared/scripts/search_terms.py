#!/usr/bin/env python3
"""Search Term Intent Filter helper (thresholds T18, T19).

Input CSV columns: search_term, clicks, spend, conversions (the Google Ads
"Search term", "Clicks", "Cost", and "Conversions" columns). Optional flags:
  --wrong-service "commercial,industrial"   words for services you do not sell
  --out-of-area "springfield,shelbyville"   places you do not serve
  --target-cost-per-lead 40                 enables the T18 waste check
  --lag-cleared                             the conversion lag has passed
Built-in word lists tag job seekers, do-it-yourself searches, free searches,
and deal seekers. Job tags are phrases only ("now hiring", "jobs near me",
"careers at", "average salary", "training course"), because bare "career",
"salary", "school", "training", "course" and "certification" also appear in
searches from real customers. An offer word ("estimate", "quote", "consultation",
"inspection", "assessment", "evaluation", "appraisal", "valuation", "exam",
"checkup", "x-ray", "second opinion") that follows "free" within two words is
never tagged, because those are offers a local business makes ("free estimate",
"free dental exam", "free new patient checkup"). "Pain free", "hands-free" and
"free standing" are not free searches either. A coupon or promo code search is
a deal_seeker: the label is always monitor, never a negative candidate. Plain
"employment", "hiring", and "manual" are not tagged, since "employment lawyer"
and "manual therapy" are services. Only job phrases ("now hiring", "employment
opportunities") and instruction-manual phrases ("repair manual", "user manual") are.
A term that ends in "jobs" or "careers" ("hvac technician jobs") is also a
job_seeker. Buyer research is never do-it-yourself: "how to choose", "how to
find", "how to hire", "how to pick", and "best ... near me" are not tagged, and
"reddit" is not a tag at all.
A tagged term with zero conversions and at least 5 clicks is a
negative_candidate (T19). A tagged term with fewer clicks is monitor. A tagged
term that converted is review_converting. An untagged term with at least 30
clicks, zero conversions, and spend of at least 2 times the target cost per
lead is waste_review (T18), and only when --lag-cleared is set; without it the
label is needs_data. Every negative candidate needs approval before any change
in the account. The input file is left unchanged.
"""
import argparse
import re
import sys

sys.dont_write_bytecode = True
from local_ads_common import money_mode, num, read_table  # noqa: E402

MIN_JUNK_CLICKS = 5  # T19
WASTE_CLICKS = 30  # T18
WASTE_MULTIPLE = 2.0  # T18, spend over target cost per lead

JOB = ["jobs near me", "job near me", "job opening", "job openings", "now hiring", "hiring near me", "hiring now", "we are hiring",
       "careers at", "career opportunities", "career opportunity", "career change", "average salary", "salary range", "starting salary",
       "salary for", "apprenticeship", "job vacancy", "job vacancies", "vacancies at", "submit resume", "resume template",
       "employment opportunities", "employment opportunity", "employment application", "internship near me",
       "internship opportunities", "recruitment agency", "training course", "training courses", "training program",
       "training programs", "certification course", "certification courses", "certification program", "online course",
       "online courses", "trade school"]
DIY = ["diy", "how to", "how do i", "tutorial", "youtube", "yourself", "instructions", "service manual", "repair manual", "user manual",
       "owner manual", "owners manual", "instruction manual", "kit", "video tutorial", "parts diagram"]
JOB_END = re.compile(r"\b(?:jobs|careers)$")
HIRE = re.compile(r"\bhow (?:to|do i|do you|can i) (?:choose|find|hire|pick|select)\b|\bbest\b.*\bnear me\b")
FREE = ["free", "gratis", "no cost", "freebie"]
DEAL = ["coupon", "coupons", "promo code", "discount code", "groupon"]
OFFERS = ["estimate", "estimates", "quote", "quotes", "consultation", "consultations", "inspection",
          "inspections", "assessment", "evaluation", "appraisal", "valuation", "exam", "exams", "checkup",
          "checkups", "check up", "check ups", "x-ray", "x-rays", "second opinion", "second opinions"]
NOT_FREE = re.compile(r"\b(?:pain|hands|hassle|stress|worry|interest|toll|lead|odor|odour|maintenance)[- ]free\b|\b\w+-free\b|\bfree[- ]standing\b")
ORDER = ["job_seeker", "diy", "free", "deal_seeker", "wrong_service", "out_of_area"]


def words(text):
    return [w.strip().lower() for w in (text or "").split(",") if w.strip()]


def matcher(terms):
    if not terms:
        return None
    return re.compile(r"\b(?:" + "|".join(re.escape(t) for t in terms) + r")\b")


def classify(term, patterns, offer_pattern):
    text = re.sub(r"\s+", " ", term.lower()).strip()
    if JOB_END.search(text):
        return "job_seeker"
    for name in ORDER:
        pattern = patterns.get(name)
        if not pattern or (name == "diy" and HIRE.search(text)):
            continue
        subject = offer_pattern.sub(" ", NOT_FREE.sub(" ", text)) if name == "free" else text
        if pattern.search(subject):
            return name
    return "none"


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv_file")
    parser.add_argument("--wrong-service", default="")
    parser.add_argument("--out-of-area", default="")
    parser.add_argument("--target-cost-per-lead")
    parser.add_argument("--lag-cleared", action="store_true")
    parser.add_argument("--decimal-comma", action="store_true", help="money is written 1.200,50")
    args = parser.parse_args()
    patterns = {
        "job_seeker": matcher(JOB),
        "diy": matcher(DIY),
        "free": matcher(FREE),
        "deal_seeker": matcher(DEAL),
        "wrong_service": matcher(words(args.wrong_service)),
        "out_of_area": matcher(words(args.out_of_area)),
    }
    offer_pattern = re.compile(r"\bfree (?:[a-z0-9']+ ){0,2}(?:" + "|".join(OFFERS) + r")\b")
    try:
        rows = read_table(args.csv_file, ["search_term", "clicks", "spend", "conversions"])
        dc = money_mode(rows, args.decimal_comma, ["spend"])
        target = num(args.target_cost_per_lead, dc) if args.target_cost_per_lead is not None else None
        terms = {}
        for row in rows:
            name = row["search_term"].strip().lower()
            if not name:
                raise ValueError("a search_term cell is blank")
            entry = terms.setdefault(name, [0.0, 0.0, 0.0])
            entry[0] += num(row["clicks"], dc, count=True)
            entry[1] += num(row["spend"], dc)
            entry[2] += num(row["conversions"], dc)
    except (OSError, ValueError) as error:
        print("ERROR: needs_data:", error, file=sys.stderr)
        return 2
    total = sum(v[1] for v in terms.values())
    classes = {name: [0, 0.0] for name in ORDER + ["none"]}
    flagged = []
    candidate_spend = 0.0
    for term, (clicks, spend, conversions) in terms.items():
        kind = classify(term, patterns, offer_pattern)
        classes[kind][0] += 1
        classes[kind][1] += spend
        tag = "ok"
        if kind == "deal_seeker":
            tag = "monitor"
        elif kind != "none":
            if conversions > 0:
                tag = "review_converting"
            elif clicks >= MIN_JUNK_CLICKS:
                tag = "negative_candidate"
                candidate_spend += spend
            else:
                tag = "monitor"
        elif target is not None and clicks >= WASTE_CLICKS and conversions == 0 and spend >= WASTE_MULTIPLE * target:
            tag = "waste_review" if args.lag_cleared else "needs_data"
        if tag != "ok":
            flagged.append((term, clicks, spend, conversions, kind, tag))
    print("search_term\tclicks\tspend\tconversions\tclass\tlabel")
    for term, clicks, spend, conversions, kind, tag in sorted(flagged, key=lambda r: (-r[2], r[0])):
        print(f"{term}\t{clicks:g}\t{spend:.2f}\t{conversions:g}\t{kind}\t{tag}")
    print("class\tterms\tspend\tshare_of_spend")
    for name in ORDER:
        count, spend = classes[name]
        if count:
            print(f"{name}\t{count}\t{spend:.2f}\t{(spend / total if total else 0):.1%}")
    print(f"total_spend:\t{total:.2f}")
    print(f"negative_candidate_spend:\t{candidate_spend:.2f} ({(candidate_spend / total if total else 0):.1%})")
    if target is None:
        print("waste_check:\tskipped, pass --target-cost-per-lead to run the T18 check")
    elif not args.lag_cleared:
        print("waste_check:\tterms that meet the T18 test are needs_data until you confirm the conversion lag has passed (--lag-cleared)")
    print("read:\tEvery negative candidate needs approval. Check the matched keyword and the match type before adding a negative.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
