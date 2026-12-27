"""Pure decision logic for the mentions + MECE PAPER node (no Nautilus import). Rules are the FROZEN ones already registered:
MENTIONS (it/mentions_pm_ws_paper.py header, P121/P147): fair YES = per-word causal base rate q at listing (mentions_pm_daily_scorer.q_for), NO fair = 1-q.
  A token is underpriced when its OWN best ask <= fair - 0.10 and >= 0.05. At each decision time (listing+0..60 min every 5 min, T-24h, T-6h, T-1h, T-15m,
  every 5 min over [T-6h, T]; a decision later than 90 s is MISSED) take the own asks at or below the limit (fair - 0.10) for up to $200 per (decision, token).
  $2,000 per UTC day cap across all events. Variant 'during A take' is the one P147's evidence tool scored +$2,345 on 40 decisions (not Nautilus).
MECE (STRATEGY.md row 4): neg-risk event with >= 3 legs; buy every leg's NO at its OWN best ask when sum(NO asks) + fees < legs - 1.
  Equal shares on every leg = min top-of-book size across legs, total cost <= $200; one fire per set per 60 s.
Fills, fees and P&L come from Nautilus (PolymarketFeeModel, 250 ms insert latency), never from here."""
import math
import re

CAP = 200.0
DAYCAP = 2000.0
EDGE = 0.10
FLOOR = 0.05
LATE_S = 90
MECE_CAP = 200.0
MECE_COOLDOWN_S = 60


def slots(t0, T):
    """Identical to it/mentions_pm_ws_paper.slots (frozen decision times)."""
    out = [('listing', t0 + 300 * i) for i in range(13)] + [('T-24h', T - 86400), ('T-6h', T - 6 * 3600), ('T-1h', T - 3600), ('T-15m', T - 900)] + \
          [('during', T - 6 * 3600 + 300 * i) for i in range(72)]
    return [(v, t) for v, t in out if t >= t0]


def due(slot_list, now, done):
    """-> (to_decide, missed): slots whose time has passed and are not done; later than LATE_S = missed."""
    go, miss = [], []
    for s in slot_list:
        if s in done or s[1] > now:
            continue
        (go if now - s[1] <= LATE_S else miss).append(s)
    return go, miss


WINDOW_RE = re.compile(r'(^|-)(in|during|this)-(january|february|march|april|may|june|july|august|september|october|november|december|week|month)(-|$)')


def is_window_event(slug):
    """True for markets that ask about a calendar WINDOW ('...-in-november', '...-this-week'), where the chance of a first mention is spread
    over the whole window. Event markets (a speech, a keynote, a game) return False and keep the frozen fair."""
    return bool(WINDOW_RE.search(slug or ''))


def time_left_fair(q, t0, T, now):
    """DRAFT FIX (not live; needs Nick's yes): fair YES for a WINDOW market with time left. q is the frozen per-window base rate.
    With a constant hazard over [t0, T], P(first mention in the time left | none yet) = 1 - (1 - q) ** ((T - now) / (T - t0)).
    No new parameter: t0 and T come from the event. At listing it equals q; at T it is 0."""
    W = T - t0
    if W <= 0 or not (0.0 <= q <= 1.0):
        return q
    f = min(1.0, max(0.0, (T - now) / W))
    return 1.0 - (1.0 - q) ** f


def mention_order(fair, best_ask, cap=CAP):
    """-> (limit, shares) or None. Marketable IOC limit at fair-EDGE walks every own ask at or below it; shares sized so cost <= cap at the limit."""
    if best_ask is None:
        return None
    limit = round(fair - EDGE, 3)
    if best_ask < FLOOR or best_ask > limit or limit < FLOOR:
        return None
    sh = math.floor(cap / limit)
    return (limit, sh) if sh >= 5 else None


def mece_fire(legs, cap=MECE_CAP):
    """legs: [(no_ask, no_ask_size, fee_rate)] for every leg of ONE set. -> (shares, cost_per_set, edge_per_set) or None.
    Profitable when sum(ask + fee) < n - 1 (exactly n-1 NO tokens pay 1). Fee per share = rate * p * (1 - p)."""
    n = len(legs)
    if n < 3 or any(a is None or s is None or s <= 0 for a, s, _ in legs):
        return None
    cost = sum(a + r * a * (1 - a) for a, _, r in legs)
    edge = (n - 1) - cost
    if edge <= 1e-9:
        return None
    sh = math.floor(min(min(s for _, s, _ in legs), cap / sum(a for a, _, _ in legs)))
    return (sh, cost, edge) if sh >= 5 else None


def mece_fire_walk(legs, cap=MECE_CAP, min_sh=5):
    """D2 variant (Nick card 7 Dec 05:35:25Z; paper beside the parent, off by default). legs: [([(ask_px, ask_sz), ...] ascending, fee_rate)]
    for every leg of ONE set. Walks deeper own NO asks: picks the equal share count sh (at a level breakpoint, or the $ cap) that maximises
    the set edge sh*(n-1) - sum over legs of the cost of sh shares (each level at its own price, fee rate*p*(1-p) per share).
    -> (shares, [limit per leg], cost_per_set, edge_per_set) or None. Limit per leg = the deepest price that leg needs for sh shares."""
    n = len(legs)
    if n < 3 or any(not lv for lv, _ in legs):
        return None

    def leg_cost(lv, r, sh):
        c, left, lim = 0.0, sh, None
        for p, z in lv:
            if left <= 1e-9:
                break
            q = min(z, left); c += q * (p + r * p * (1 - p)); left -= q; lim = p
        return (None, None) if left > 1e-9 else (c, lim)

    def at(sh):
        tot, lims = 0.0, []
        for lv, r in legs:
            c, lim = leg_cost(lv, r, sh)
            if c is None:
                return None
            tot += c; lims.append(lim)
        return tot, lims

    depth = min(sum(z for _, z in lv) for lv, _ in legs)
    cands = sorted({math.floor(x) for lv, _ in legs for x in __import__('itertools').accumulate(z for _, z in lv) if x <= depth} | {math.floor(depth)})
    best = None
    for sh in cands:
        if sh < min_sh:
            continue
        r = at(sh)
        if r is None:
            continue
        tot, lims = r
        dollars = sum(sum(min(z, max(0.0, sh - sum(zz for _, zz in lv[:k]))) * p for k, (p, z) in enumerate(lv)) for lv, _ in legs)
        if dollars > cap + 1e-9:          # shrink to the $ cap at this depth
            sh2 = math.floor(sh * cap / dollars)
            if sh2 < min_sh:
                continue
            r = at(sh2); sh = sh2; tot, lims = r
        edge = sh * (n - 1) - tot
        if edge > 1e-9 and (best is None or edge > best[3] * best[0] + 1e-12):
            best = (sh, lims, tot / sh, edge / sh)
    return best
