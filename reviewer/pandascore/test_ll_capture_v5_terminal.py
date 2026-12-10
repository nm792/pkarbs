#!/usr/bin/env python3
"""Tests for the cancelled-match fix (ll_capture_v5.py + ps_preflight_v2.py). Offline, no token, temp dir only.
usage: python3 -I test_ll_capture_v5_terminal.py   (run from reviewer/pandascore)"""
import sys, types, os, asyncio, time, gzip, json, importlib.util, tempfile, builtins, io
here = os.path.dirname(os.path.abspath(__file__)); fails = []
def chk(n, ok, x=""):
    print(("PASS " if ok else "FAIL ") + n + " " + str(x))
    if not ok: fails.append(n)
_open = builtins.open
builtins.open = lambda p, *a, **k: io.StringIO("PANDASCORE_TOKEN=dummy\n") if str(p) in ("/etc/pkarbs/pandascore.env", "/root/API_KEYS/pandascore/.env") else _open(p, *a, **k)
_mk = os.makedirs; os.makedirs = lambda p, exist_ok=False: None if str(p).startswith("/mnt/HC_Volume") else _mk(p, exist_ok=exist_ok)
class Closed(Exception):
    def __init__(self, code): self.rcvd = types.SimpleNamespace(code=code)
calls = {"connect": 0, "code": 4004}
def connect(*a, **k): calls["connect"] += 1; raise Closed(calls["code"])
ws = types.ModuleType("websockets"); ws.connect = connect; sys.modules["websockets"] = ws
spec = importlib.util.spec_from_file_location("cap", os.path.join(here, "ll_capture_v5.py")); cap = importlib.util.module_from_spec(spec); spec.loader.exec_module(cap)
builtins.open = _open; os.makedirs = _mk
td = tempfile.mkdtemp(); cap.OUT = td; cap.EV = os.path.join(td, "events.jsonl.gz"); cap.free_ok = lambda: True
def evs(): return [json.loads(l) for l in gzip.open(cap.EV, "rt")] if os.path.exists(cap.EV) else []
def item(i, status): return {"match": {"id": i, "status": status, "videogame": {"slug": "cs-go"}, "opponents": []}, "endpoint": {"url": "wss://x", "opens_at": "2020-01-01T00:00:00Z"}}
# 1 discovery drops cancelled / canceled / postponed, keeps running + not_started + missing status
cap.http_get = lambda *a, **k: [item(1, "running"), item(2, "canceled"), item(3, "cancelled"), item(4, "postponed"), item(5, "not_started"), item(6, None)]
f = cap.discovery()
chk("discovery keeps running/not_started/no-status", sorted(f) == ["1", "5", "6"], sorted(f))
chk("discovery drops canceled, cancelled, postponed", not ({"2", "3", "4"} & set(f)))
chk("terminal_match event per dropped match, once", sorted(e["match_id"] for e in evs() if e["kind"] == "terminal_match") == ["2", "3", "4"], [e["match_id"] for e in evs() if e["kind"] == "terminal_match"])
cap.discovery(); chk("second discovery does not log them again", len([e for e in evs() if e["kind"] == "terminal_match"]) == 3)
# 2 4004 on connect: one attempt, terminal, no retry in-task
async def t4004():
    await cap.socket_for("9", {"url": "wss://x", "opens_at": "2020-01-01T00:00:00Z", "label": "a vs b", "slug": "cs-go"})
asyncio.run(asyncio.wait_for(t4004(), 5))
chk("4004: exactly one connect attempt (no backoff loop)", calls["connect"] == 1, calls["connect"])
chk("4004: match marked terminal", "9" in cap.state["terminal"])
chk("4004: terminal_match event with reason", any(e["kind"] == "terminal_match" and e["match_id"] == "9" and "4004" in e["reason"] for e in evs()))
chk("4004: old 'recheck_discovery' retry event is gone", not any(e["kind"] == "recheck_discovery" for e in evs()))
# 3 still listed by discovery after 4004 -> never respawned
cap.http_get = lambda *a, **k: [item(9, "running"), item(1, "running")]
f = cap.discovery(); chk("match that returned 4004 is excluded from later discovery even if still listed", sorted(f) == ["1"], sorted(f))
# 4 control: other codes do NOT become terminal (test can fail)
calls.update(connect=0, code=4001)
asyncio.run(asyncio.wait_for(cap.socket_for("10", {"url": "wss://x", "opens_at": "2020-01-01T00:00:00Z", "label": "x", "slug": "cs-go"}), 5))
chk("4001: stop_for_match as before, NOT terminal", "10" not in cap.state["terminal"] and any(e["kind"] == "stop_for_match" and e["match_id"] == "10" for e in evs()))
# 5 preflight v2
spec = importlib.util.spec_from_file_location("pf", os.path.join(here, "ps_preflight_v2.py")); pf = importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)
now = time.time(); feeds = [item(1, "running"), item(2, "canceled"), item(3, "running")]
chk("preflight: cancelled status not expected", sorted(pf.expected(feeds, now)) == ["1", "3"], sorted(pf.expected(feeds, now)))
chk("preflight: id with terminal_match event not expected", sorted(pf.expected(feeds, now, {"3"})) == ["1"], sorted(pf.expected(feeds, now, {"3"})))
chk("preflight: only-cancelled listing gives E=0 (WAIT, not a false FAIL)", pf.expected([item(2, "canceled")], now) == {})
p = os.path.join(td, "e.gz")
with gzip.open(p, "wt") as g:
    for e in ({"kind": "start"}, {"kind": "terminal_match", "match_id": "7"}, {"kind": "start"}, {"kind": "terminal_match", "match_id": "8"}): g.write(json.dumps(e) + "\n")
chk("terminal_ids reads only events since the last start", pf.terminal_ids(p) == {"8"}, pf.terminal_ids(p))
chk("terminal_ids unreadable log -> empty set", pf.terminal_ids(os.path.join(td, "nope.gz")) == set())
print("FAILS:", len(fails), fails); sys.exit(1 if fails else 0)
