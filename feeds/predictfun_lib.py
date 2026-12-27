"""predict.fun read-only helpers (no orders, no keys in code). Docs: https://dev.predict.fun
Book prices are in YES terms. NO ask = 1 - best YES bid; NO bid = 1 - best YES ask (own-token view derived
from the one predict book, per docs concepts/order-book). Polymarket books are fetched per token separately."""
import json, re

TAKER_BASE = 0.02          # docs: taker fee = 2% x min(p,1-p) x shares (feeRateBps overrides if present)
PM_TAKER = 0.05            # project memory: PM taker fee 0.05*p*(1-p) on sports/esports; parameter, not verified per market

def taker_fee(price, shares, bps=None):
    rate = (bps / 10000.0) if bps else TAKER_BASE
    return rate * min(price, 1 - price) * shares

def pm_fee(price, shares, rate=PM_TAKER):
    return rate * price * (1 - price) * shares

def parse_levels(levels):
    out = []
    for lv in levels or []:
        try:
            out.append((float(lv[0]), float(lv[1])))
        except (TypeError, ValueError, IndexError):
            continue
    return out

def walk(asks, usd):
    """Walk ask levels [(price, shares)] ascending, spending up to usd. Return (shares, cost, avg, filled_all)."""
    asks = sorted(asks)
    left, sh, cost = usd, 0.0, 0.0
    for p, s in asks:
        if p <= 0:
            continue
        take = min(s, left / p)
        sh += take; cost += take * p; left -= take * p
        if left <= 1e-9:
            break
    return sh, cost, (cost / sh if sh else None), left <= 1e-6

def predict_views(book):
    """book: dict with asks/bids (YES terms). Returns own-token top of book for YES and NO."""
    asks = sorted(parse_levels(book.get("asks")))
    bids = sorted(parse_levels(book.get("bids")), reverse=True)
    yes_ask = asks[0] if asks else None
    yes_bid = bids[0] if bids else None
    no_ask = (round(1 - bids[0][0], 6), bids[0][1]) if bids else None
    no_bid = (round(1 - asks[0][0], 6), asks[0][1]) if asks else None
    no_asks = [(round(1 - p, 6), s) for p, s in bids]   # NO asks = YES bids mirrored
    return dict(yes_ask=yes_ask, yes_bid=yes_bid, no_ask=no_ask, no_bid=no_bid, yes_asks=asks, no_asks=no_asks)

def mid(bid, ask):
    if bid is None or ask is None:
        return None
    return (bid[0] + ask[0]) / 2

EXCLUDE_VARIANTS = {"CRYPTO_UP_DOWN", "UP_DOWN", "TWEET_COUNT"}
EXCLUDE_WORDS = re.compile(r"weather|temperature|crypto|btc|eth |bnb|bitcoin|ethereum", re.I)

def keep_market(m):
    """Project rules: no weather, crypto price markets belong to another project. Keep only markets that
    declare a Polymarket mirror (polymarketConditionIds) so own-token PM books can be read."""
    if m.get("marketVariant") in EXCLUDE_VARIANTS:
        return False
    if EXCLUDE_WORDS.search(" ".join(str(m.get(k) or "") for k in ("title", "question", "categorySlug", "seriesSlug"))):
        return False
    return bool(m.get("polymarketConditionIds"))

def slim_market(m):
    sb = m.get("speedBump") or {}
    return {k: m.get(k) for k in ("id", "title", "question", "categorySlug", "marketVariant", "tradingStatus", "feeRateBps",
            "makerFeeBps", "feeExponent", "decimalPrecision", "conditionId", "polymarketConditionIds", "kalshiMarketTicker")} | {
        "speedBump": {"delayMs": sb.get("delayMs"), "liveDelayMs": sb.get("liveDelayMs"), "liveFrom": sb.get("liveFrom")},
        "outcomes": [{"name": o.get("name"), "indexSet": o.get("indexSet")} for o in (m.get("outcomes") or [])],
        "stats": m.get("stats")}

def extract_books(payload):
    """GET /v1/markets/orderbooks?ids=.. -> {market_id: book}. Accepts data as list of books or dict keyed by id."""
    d = payload.get("data") if isinstance(payload, dict) else None
    out = {}
    if isinstance(d, list):
        for b in d:
            if isinstance(b, dict) and "marketId" in b:
                out[int(b["marketId"])] = b
    elif isinstance(d, dict):
        if "marketId" in d:
            out[int(d["marketId"])] = d
        else:
            for k, b in d.items():
                if isinstance(b, dict):
                    out[int(b.get("marketId", k))] = b
    return out

def lock_gap(yes_ask_a, no_ask_b, fee_a, fee_b):
    """Cross-venue lock: buy YES on A and NO on B, one share each, pays 1 at settlement.
    Info only (settles to resolution, so project rule 'no hold-to-resolution' means it is not a candidate)."""
    return 1 - yes_ask_a - no_ask_b - fee_a - fee_b
