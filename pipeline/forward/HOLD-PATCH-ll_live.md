# Patch for reviewer/pkarbs/late-leader-paper/ll_live.py (Reviewer applies; this thread does not edit Reviewer files)
Module: pipeline/forward/hold_rule.py (copy beside ll_live.py as hold_rule.py). Test: pipeline/tests/test_hold_rule.py (5 pass).
1. `import hold_rule as HR` at the top.
2. After `evs = universe(...)` (ll_live.py ~line 105):
       HR.annotate(evs)                                   # per-event clob-markets read; raises if a read fails
       print(json.dumps(dict(hold_groups={k: len(v) for k, v in HR.group(evs).items()})), flush=True)
       if a.only_hold is not None: evs = HR.only(evs, a.only_hold); a.hold_ms = a.only_hold
       elif len(HR.group(evs)) > 1: sys.exit('mixed holds %s: run one node per hold with --only-hold' % sorted(HR.group(evs)))
3. New arg: `ap.add_argument('--only-hold', type=int, default=None)`; keep `--hold-ms` default but it is overridden by --only-hold.
Why one node per hold: build_factories(insert_latency_ns=...) sets ONE exchange latency per node.
Run plan from P-HOLD-2: --only-hold 150 (wti, all 15m, 28 itode series); --only-hold 0 (btc/eth/xrp/bnb/hype daily, spx daily).
whitehouse-daily-tweets: unread, annotate() reads it at load.
