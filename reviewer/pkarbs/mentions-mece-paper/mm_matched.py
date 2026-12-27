"""MATCHED-ONLY MECE buy (DRAFT, paper only, off by default; Nick yes 14 Dec 05:25Z to draft). Pure logic, no Nautilus import.
Idea: a fire should be a COMPLETE set. Parent rule (mm_core.mece_fire) sizes to the best-ask size of the thinnest leg and sends IOC orders, so any leg that
loses even one share to the 250 ms hold/book move fills short, the other legs are left with excess shares, and the flatten sells that excess at the bid
(the loss in the IT export: balanced fires won, excess-leg fires lost). Matched-only changes three things:
  1. size = floor(min over legs of top-ask size / margin) so a small book move cannot starve a leg (margin 2.0 default is a GUESS, to be set by mm_fill_rate.py);
  2. every leg is FOK (Polymarket docs: FOK 'fills the entire order immediately or does not fill any of it', https://docs.polymarket.com/trading/place-orders),
     so a leg is either exactly sh or exactly 0, never a stray partial;
  3. a leg that is 0 or short is handled by the existing flatten (sell the excess of the other legs at the bid): complete sets = min fill, nothing else is kept."""
import math
import mm_core as M

MARGIN = 2.0


def matched_fire(legs, cap=M.MECE_CAP, margin=MARGIN, min_sh=5):
    """legs: [(no_ask, no_ask_size, fee_rate)] for every leg. -> (shares, cost_per_set, edge_per_set) or None.
    Same edge test as M.mece_fire (sum(ask+fee) < n-1); shares = floor(min(min size / margin, cap / sum asks))."""
    n = len(legs)
    if n < 3 or margin < 1.0 or any(a is None or s is None or s <= 0 for a, s, _ in legs):
        return None
    cost = sum(a + r * a * (1 - a) for a, _, r in legs)
    edge = (n - 1) - cost
    if edge <= 1e-9:
        return None
    sh = math.floor(min(min(s for _, s, _ in legs) / margin, cap / sum(a for a, _, _ in legs)))
    return (sh, cost, edge) if sh >= min_sh else None


def classify(filled, sh):
    """filled: shares filled per leg for ONE fire; sh: ordered shares per leg. -> 'balanced' (every leg == sh), 'zero' (nothing filled), else 'short'."""
    if all(abs(f - sh) < 1e-9 for f in filled):
        return 'balanced'
    if all(f <= 1e-9 for f in filled):
        return 'zero'
    return 'short'


def excess(filled):
    """Shares per leg beyond the complete sets (min fill): what the flatten sells back."""
    m = min(filled)
    return [f - m for f in filled]


def leg_fill(order_type, sh, depth_at_limit):
    """Shares a leg fills against the displayed depth at or below its limit when the order arrives. FOK = all or nothing, IOC = partial."""
    if order_type == 'FOK':
        return float(sh) if depth_at_limit + 1e-9 >= sh else 0.0
    return float(min(sh, max(0.0, depth_at_limit)))
