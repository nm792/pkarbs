import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from fx_vs_pm import *

def Q(bid=None, ask=None, bs=1000, as_=1000):
    return Quote(bid, bs, ask, as_)

def test_planted_edge_is_found():
    # FX YES ask .40, PM complementary bucket YES ask .50 -> gross .10
    r = one_to_one_arb(Q(ask=.40), Q(ask=.70), pm_yes=(.35, 500), pm_no=(.50, 500))
    a = r[0]
    assert abs(a["gross"] - 0.10) < 1e-9
    assert abs(a["net"] - 0.09) < 1e-9          # minus $0.01 FX fee, PM rate 0
    assert a["size"] <= 500 and a["usd"] > 0

def test_no_edge_when_prices_agree():
    r = one_to_one_arb(Q(ask=.98), Q(ask=.04), pm_yes=(.978, 100), pm_no=(.023, 100))
    assert all((x["net"] is None) or x["net"] < 0 for x in r)

def test_missing_ask_cannot_pass():
    r = one_to_one_arb(Q(bid=.96), Q(ask=.04), pm_yes=(.978, 100), pm_no=(.023, 100))
    assert r[0]["net"] is None                  # FX YES has no offer -> no arb

def test_size_cap_200_dollars_and_display():
    r = one_to_one_arb(Q(ask=.30, as_=100000), Q(ask=.9), (.9, 1e6), (.30, 1e6))
    assert r[0]["size"] <= 200 / 0.60 + 1e-9

def test_pm_fee_lowers_net():
    a = one_to_one_arb(Q(ask=.40), Q(ask=.7), (.35, 9), (.50, 9), pm_rate=0.05)[0]
    b = one_to_one_arb(Q(ask=.40), Q(ask=.7), (.35, 9), (.50, 9), pm_rate=0.0)[0]
    assert a["net"] < b["net"]

def test_basket_threshold_sum():
    pm = {2.7: .0455, 2.8: .305, 2.9: .43, 3.0: .185, 3.1: .015, 3.2: .0045}
    assert abs(pm_above_from_buckets(pm, 2.8) - 0.6345) < 1e-9

def test_parse_ibkr_empty():
    q = parse_ibkr({"volume": {"volume": 0.0}, "last": {}, "bid-ask": {}})
    assert q.ask is None and q.bid is None
