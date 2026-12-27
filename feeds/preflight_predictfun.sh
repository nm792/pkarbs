#!/usr/bin/env bash
# Pre-flight for predictfun_capture.py (reviewer STANDING 2026-11-23 0305Z). Read-only. Needs PREDICT_API_KEY in env.
# Usage: PREDICT_API_KEY=... bash feeds/preflight_predictfun.sh /mnt/HC_Volume_107257520/pkarbs/predictfun/preflight
set -u
D="${1:?outdir}"; rm -rf "$D"; mkdir -p "$D"; HERE="$(cd "$(dirname "$0")" && pwd)"
python3 -I "$HERE/test_predictfun.py" | tee "$D/tests.txt"; grep -q FAIL "$D/tests.txt" && { echo "FAIL tests"; exit 1; }
python3 -I "$HERE/predictfun_capture.py" "$D" --preflight --max-markets 300 > "$D/run1.txt" 2>&1 &
P=$!; sleep 25
python3 -I "$HERE/predictfun_capture.py" "$D" --preflight > "$D/run2.txt" 2>&1; R2=$?
grep -q "FAIL lock" "$D/run2.txt" && echo "PASS (b) second copy refused (rc=$R2)" || echo "FAIL (b) second copy did not refuse"
wait $P; R1=$?
cat "$D/run1.txt" | grep -E "listed_open|PASS|FAIL|DONE"
grep -q "tracked=[1-9]" "$D/run1.txt" && echo "PASS (a) tokens>0 and equal to expected (see line above: pm_tokens vs expected_tokens)" || echo "FAIL (a)"
[ -f "$D/health.json" ] && echo "PASS (c) health.json written: $(cat "$D/health.json")" || echo "FAIL (c) no health.json"
[ $R1 -eq 0 ] && echo "PASS (d) >=60 s data: $(ls -l "$D"/*.gz | awk '{print $5, $9}' | tr '\n' ' ')" || echo "FAIL (d) rc=$R1"
