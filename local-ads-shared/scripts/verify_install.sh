#!/bin/sh
# Installs the pack into a throwaway HOME and checks it end to end.
# usage: verify_install.sh <repo-url-or-local-path> <count>
set -eu
source=${1:?usage: verify_install.sh <repo-url-or-local-path> <count>}
expected=${2:?count}
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [ -d "$source" ]; then cp -R "$source" "$tmp/local-business-ads-claude-skills"; else git clone "$source" "$tmp/local-business-ads-claude-skills"; fi
# A decoy shared folder proves the skills resolve their own pack folder, not a neighbor.
# The marker is built at run time, so this script's own text (shipped in local-ads-shared) never matches it.
marker="decoy-$$-$(date +%s)"
mkdir -p "$tmp/home/.claude/skills/references"
echo "$marker" > "$tmp/home/.claude/skills/references/thresholds.md"
(cd "$tmp" && HOME="$tmp/home" sh -c 'mkdir -p ~/.claude/skills; cp -r local-business-ads-claude-skills/*local-ads local-business-ads-claude-skills/local-ads-shared ~/.claude/skills/')
i="$tmp/home/.claude/skills"
count=0
for s in "$i"/*local-ads; do
  if [ -f "$s/SKILL.md" ]; then count=$((count+1)); fi
done
[ "$count" = "$expected" ] || { echo "FAIL: found $count skill folders, expected $expected"; exit 1; }
paths=0
for s in "$i"/*local-ads/SKILL.md; do
  for r in $(grep -Eo '\.\./local-ads-shared/(scripts|references)/[A-Za-z0-9_.-]+' "$s" | sort -u); do
    test -e "$(dirname "$s")/$r" || { echo "FAIL: $s points at missing $r"; exit 1; }
    paths=$((paths+1))
  done
done
if grep -R -- "$marker" "$i/local-ads-shared" >/dev/null; then echo "FAIL: decoy resolved"; exit 1; fi
python3 "$i/local-ads-shared/scripts/validate-skills.py" --expect "$expected"
python3 "$i/local-ads-shared/scripts/selftest.py"
s="$i/local-ads-shared/scripts"
d="$i/local-ads-shared/examples/data"
python3 "$s/cost_per_job.py" "$d/cost_by_channel.csv" --extra-cost 1800 --gross-profit-per-job 420 >/dev/null
python3 "$s/cost_per_job.py" "$d/small_account.csv" --window-days 90 --as-of 2026-11-16 --pool meta_leadform=meta_leadform_a,meta_leadform_b >/dev/null
python3 "$s/lead_to_booked.py" "$d/lead_to_booked.csv" --as-of 2026-11-16 --spend "$d/lead_spend.csv" >/dev/null
python3 "$s/call_quality.py" "$d/call_log.csv" >/dev/null
python3 "$s/lead_reconcile.py" "$d/platform_vs_crm.csv" >/dev/null
python3 "$s/service_area.py" "$d/location_report.csv" "$d/service_area.csv" >/dev/null
python3 "$s/schedule_answer.py" "$d/hour_blocks.csv" >/dev/null
python3 "$s/brand_split.py" "$d/brand_split.csv" >/dev/null
python3 "$s/search_terms.py" "$d/search_terms.csv" --out-of-area springfield --wrong-service commercial --target-cost-per-lead 40 --lag-cleared >/dev/null
python3 "$s/meta_lead_quality.py" "$d/meta_forms.csv" >/dev/null
python3 "$s/click_id_check.py" "$d/click_ids.csv" --as-of 2026-11-16 >/dev/null
echo "PASS: installed $count skill folders; checked $paths shared paths; decoy collision did not resolve; ran 11 installed helpers"
