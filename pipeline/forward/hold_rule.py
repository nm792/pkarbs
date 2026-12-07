"""P-HOLD-1: the taker hold is a property of each market, read from clob-markets, never a global default.
Source: https://docs.polymarket.com/concepts/order-lifecycle (Match or Rest). Rule (INBOX P-HOLD-1, 7 Dec 2026):
  itode true  -> 150 ms (taker delay on selected crypto/finance up/down markets)
  sd > 0      -> sd * 1000 ms (sports/game delay, seconds)
  neither     -> 0 ms
A market with BOTH flags is not in the docs; we raise rather than guess. Network latency (29 ms) is added by the node, not here.
"""
import json, urllib.request
ITODE_MS = 150


def hold_ms(rec):
    """rec = one GET /clob-markets/{condition_id} record (keys itode, sd)."""
    if rec is None or not isinstance(rec, dict):
        raise ValueError("no clob-markets record: refuse to guess a hold")
    itode = bool(rec.get("itode")); sd = rec.get("sd") or 0
    if sd < 0: raise ValueError("negative sd %r" % sd)
    if itode and sd > 0: raise ValueError("both itode and sd set: rule undefined")
    return ITODE_MS if itode else int(round(sd * 1000))


def fetch(cond, timeout=20):
    req = urllib.request.Request("https://clob.polymarket.com/clob-markets/%s" % cond, headers={"User-Agent": "late-paper"})
    return json.loads(urllib.request.urlopen(req, timeout=timeout).read())


def annotate(evs, fetch_fn=fetch):
    """add e['hold_ms'] from each event's own condition; a failed read raises (no silent fallback to a global value)."""
    cache = {}
    for e in evs:
        c = e["cond"]
        if c not in cache: cache[c] = hold_ms(fetch_fn(c))
        e["hold_ms"] = cache[c]
    return evs


def group(evs):
    """{hold_ms: [events]}. One Nautilus node has ONE exchange latency, so run one node per key (--hold-ms KEY --only-hold KEY)."""
    out = {}
    for e in evs: out.setdefault(e["hold_ms"], []).append(e)
    return out


def only(evs, hold):
    """events whose platform hold equals `hold`; the node must pass hold as its --hold-ms."""
    return [e for e in evs if e["hold_ms"] == hold]
