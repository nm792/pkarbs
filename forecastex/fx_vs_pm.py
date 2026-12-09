"""ForecastEx (via IBKR snapshot) vs Polymarket cross-venue scorer.

Pure functions, no network. Inputs are plain dicts so the same code scores a
live snapshot and a replayed one.

Locked-arb test (each leg priced from its OWN ask, never from the other side):
  A: buy FX YES(>X) at ask  + buy PM basket of buckets <= X at asks
  B: buy FX NO(>X)  at ask  + buy PM basket of buckets  > X at asks
Both pay exactly $1 at resolution if the strike means "above X" and PM buckets
are mutually exclusive and exhaustive. profit/contract = 1 - cost - fees.
The arb is only a *measurement* of price gaps; project rule: no hold-to-
resolution is traded, so a positive number is a lead, not a trade.
"""
from dataclasses import dataclass

FX_FEE = 0.01          # per contract per side (2024 CFTC filing; verify)
CAP_TRADE = 200.0      # $ per trade (project rule)
CAP_DAY = 2000.0


@dataclass
class Quote:
    bid: float | None = None
    bid_size: float = 0.0
    ask: float | None = None
    ask_size: float = 0.0
    volume: float = 0.0


def parse_ibkr(snap: dict) -> Quote:
    """One entry of get_price_snapshot's batch result."""
    ba = (snap or {}).get("bid-ask", {}) or {}
    vol = ((snap or {}).get("volume") or {}).get("volume", 0.0) or 0.0
    return Quote(ba.get("bid"), ba.get("bid_size", 0.0) or 0.0,
                 ba.get("ask"), ba.get("ask_size", 0.0) or 0.0, vol)


def pm_fee(p: float, rate: float) -> float:
    """Taker fee per share, rate*p*(1-p). rate is a parameter: the 0.05 in
    project memory is the esports figure; econ-market rate must be read from
    the market's own fee fields before any number is quoted."""
    return rate * p * (1 - p)


def _basket(asks):
    """(cost, min size) of buying one YES in each PM bucket; None if any bucket has no ask."""
    if any(a is None or a[0] is None for a in asks):
        return None
    return sum(a[0] for a in asks), min(a[1] for a in asks)


def threshold_arb(fx_yes: Quote, fx_no: Quote, pm_le: list, pm_gt: list,
                  pm_rate: float = 0.0, fx_fee: float = FX_FEE):
    """pm_le / pm_gt: lists of (ask, ask_size) YES asks for PM buckets <=X and >X.
    Returns list of dict, one per direction, with net profit per contract and
    size (contracts) capped by displayed size and $200."""
    out = []
    for name, fx_leg, basket_asks in (("A_fxYES+pm<=X", fx_yes, pm_le),
                                      ("B_fxNO+pm>X", fx_no, pm_gt)):
        b = _basket(basket_asks)
        if fx_leg.ask is None or b is None:
            out.append({"dir": name, "net": None, "size": 0, "why": "missing ask"})
            continue
        pm_cost, pm_size = b
        fees = fx_fee + sum(pm_fee(a[0], pm_rate) for a in basket_asks)
        net = 1.0 - fx_leg.ask - pm_cost - fees
        cost = fx_leg.ask + pm_cost
        size = min(fx_leg.ask_size, pm_size, CAP_TRADE / cost if cost else 0)
        out.append({"dir": name, "net": round(net, 6), "size": size,
                    "gross": round(1.0 - fx_leg.ask - pm_cost, 6),
                    "usd": round(net * size, 4) if net > 0 else 0.0})
    return out


def pm_above_from_buckets(prob_by_label: dict, strike: float) -> float:
    """Sum PM bucket probabilities strictly above `strike` (labels are numbers
    for 'X' buckets; top bucket 'X or higher' passed as number too)."""
    return sum(p for k, p in prob_by_label.items() if k > strike + 1e-9)


def one_to_one_arb(fx_yes: Quote, fx_no: Quote, pm_yes, pm_no, pm_rate=0.0,
                   fx_fee=FX_FEE):
    """Same-outcome pair (e.g. Fed 'Hike 25'). pm_yes/pm_no: (ask,size)."""
    return threshold_arb(fx_yes, fx_no, [pm_no], [pm_yes], pm_rate, fx_fee)
