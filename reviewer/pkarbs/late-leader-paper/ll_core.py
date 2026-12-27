"""Decision rule of the LATE-RESOLVING paper node, exactly as pre-registered in REPLY-2026-11-24-wti15m-nautilus-spec.md section 3 (0cf2f7d98b).
At t = end - lead (arms fixed in the spec): leader = the token with the higher own best bid among tokens with a two-sided own book; skip if
leader bid >= 0.90 or no token has a two-sided book. If the leader's own best ask <= 0.85 and <= leader bid + 0.04: buy min($200, 50% of own ask
depth within ask + 0.02) shares, at least 5; $2,000/day cap; hold to resolution. Nautilus decides the fill."""
import math
ARMS_15M = (('B', 600), ('A', 300), ('C', 120))            # spec s.3: arm A -5 min, B -10 min, C -2 min
ARMS_DAILY = (('D3h', 10800), ('D1h', 3600), ('D30m', 1800))  # spec s.7: T-3h, T-1h primary, T-30m
MAX_LEADER_BID, MAX_ASK, MAX_SPREAD, DEPTH_WIN = 0.90, 0.85, 0.04, 0.02
USD_TRADE, DAYCAP, MIN_SH, LATE_S = 200.0, 2000.0, 5, 30


def leader(books):
    """books: {token: (best_bid, best_ask, [(ask_px, ask_sz), ...])}. -> token or None (two-sided tokens only)."""
    two = [(b[0], t) for t, b in books.items() if b[0] is not None and b[1] is not None]
    return max(two)[1] if two else None


def decide(books):
    """-> (token, shares, limit, reason). shares 0 means skip, with the reason."""
    t = leader(books)
    if t is None:
        return None, 0, None, 'no two-sided book'
    bid, ask, levels = books[t]
    if bid >= MAX_LEADER_BID:
        return t, 0, None, 'leader bid >= 0.90'
    if ask > MAX_ASK + 1e-9 or ask > bid + MAX_SPREAD + 1e-9:
        return t, 0, None, 'ask too high or spread too wide'
    limit = round(ask + DEPTH_WIN, 3)
    depth = sum(z for p, z in levels if p <= limit + 1e-9)
    sh = math.floor(min(USD_TRADE / ask, 0.5 * depth))
    if sh < MIN_SH:
        return t, 0, None, 'depth under 5 shares'
    return t, sh, limit, 'buy'


def due(end_s, arms, now, done):
    """arms whose decision time has come: (go, missed). Missed = more than LATE_S after the decision time (node started late)."""
    go, miss = [], []
    for name, lead in arms:
        if name in done:
            continue
        t = end_s - lead
        if now >= t:
            (go if now <= t + LATE_S else miss).append(name)
    return go, miss
