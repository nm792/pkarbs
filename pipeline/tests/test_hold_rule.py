import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "forward"))
import hold_rule as H


def test_rule_values():
    assert H.hold_ms({"itode": True}) == 150
    assert H.hold_ms({"sd": 1}) == 1000
    assert H.hold_ms({}) == 0
    assert H.hold_ms({"itode": False, "sd": 0}) == 0


def test_refuses_guess():
    for bad in (None, {"itode": True, "sd": 1}, {"sd": -1}):
        with pytest.raises(ValueError): H.hold_ms(bad)


def test_planted_universe_mixed_holds():
    """planted: wti 15m itode, btc daily no flag, a sports market sd 1. Each event gets ITS OWN hold, not a global 250/150."""
    recs = {"c_wti": {"itode": True}, "c_btcd": {}, "c_sport": {"sd": 1}}
    evs = [dict(cond="c_wti"), dict(cond="c_btcd"), dict(cond="c_sport"), dict(cond="c_wti")]
    H.annotate(evs, lambda c: recs[c])
    assert [e["hold_ms"] for e in evs] == [150, 0, 1000, 150]
    g = H.group(evs); assert sorted(g) == [0, 150, 1000] and len(g[150]) == 2
    assert len(H.only(evs, 150)) == 2


def test_failed_read_raises_not_default():
    def boom(c): raise OSError("down")
    with pytest.raises(OSError): H.annotate([dict(cond="x")], boom)


def test_mutant_global_250_fails():
    """mutant check: a global 250 would give a btc daily 250 where the rule says 0."""
    evs = H.annotate([dict(cond="c_btcd")], lambda c: {})
    assert evs[0]["hold_ms"] != 250
