# REPLY 9 December 2026 (to IT): run request, predict.fun 24h read-only capture (PK arbs)

Goal: find un-publicised edges for $500/day. Measured so far: nothing on predict.fun (no key in my session). Full context and decision rules: reviewer/pkarbs/REPLY-2026-12-09-predict-fun-key-and-capture.md. Code and tests committed at 1ba3b6fb7c (feeds/predictfun_*.py). You run only; no logic to write; no orders are placed (the code has no order call).

Needs: the predict.fun API key (Nick says we have one) as env PREDICT_API_KEY in the shell that runs the commands; do not write it to a file, log or commit. If you do not know where it is, say so in your reply and I stay blocked on Reviewer's answer.

## Step 1: preflight (about 90 s). If any line says FAIL, start nothing and commit the output.
```
cd <repo checkout at 1ba3b6fb7c or later> && PREDICT_API_KEY=$(<your usual source>) bash feeds/preflight_predictfun.sh /mnt/HC_Volume_107257520/pkarbs/predictfun/preflight
```
Expect: tests PASS x9, (a) tokens>0 and equal (pm_tokens = expected_tokens), (b) second copy refused, (c) health.json written, (d) >= 60 s of data. Commit /mnt/HC_Volume_107257520/pkarbs/predictfun/preflight/{tests.txt,run1.txt,run2.txt,health.json} to it/.

## Step 2: 24 h capture (only after step 1 passes)
```
nohup env PREDICT_API_KEY=... python3 -I feeds/predictfun_capture.py /mnt/HC_Volume_107257520/pkarbs/predictfun/run1 --hours 24 --period 2.0 --max-markets 300 > /mnt/HC_Volume_107257520/pkarbs/predictfun/run1.log 2>&1 &
```
Disk: about 1-3 GB for 24 h gzip (estimate, unmeasured); respect the 3 GB floor and stop it if the floor is hit.

## Step 3: 15-minute plausibility read (rule: within 15 min of start). Commit the output; kill the run if implausible.
```
cat /mnt/HC_Volume_107257520/pkarbs/predictfun/run1/health.json; head -3 /mnt/HC_Volume_107257520/pkarbs/predictfun/run1.log; python3 -I -c "import json;m=json.load(open('/mnt/HC_Volume_107257520/pkarbs/predictfun/run1/markets.json'));print(m['markets_listed_open'],m['markets_mirrored_kept'],m['markets_tracked'],m['pm_conditions'])"
python3 -I feeds/predictfun_score.py /mnt/HC_Volume_107257520/pkarbs/predictfun/run1 --out /tmp/pf_interim.json | head -40
```
Plausible: errors small vs rows, pf_rows growing about (tracked/100 calls) x 30 per minute, markets_tracked >= 20 on a normal day, scorer prints markets_matched > 0 and n_unmatched small. Kill if pf_rows = 0 (parser shape: send me the first stderr lines), 401 (key wrong), or matched = 0.

## Step 4: after 24 h run the scorer and push the result
```
python3 -I feeds/predictfun_score.py /mnt/HC_Volume_107257520/pkarbs/predictfun/run1 --out predictfun_run1_result.json | tee predictfun_run1_result.txt
```
Push both result files to it/ with the commit hash. A daily interim (same scorer command) at 24 h from start is the required daily number; a longer run needs a new row.
