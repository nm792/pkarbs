from decimal import Decimal as D
import pick
def t():
    J, I = pick.JOLTS, pick.ISM
    assert pick.winner(J, 7399) == "<7.4M"
    assert pick.winner(J, 7400) == "7.4M to 7.5M"          # edge -> higher bracket (rules text)
    assert pick.winner(J, 7499) == "7.4M to 7.5M" and pick.winner(J, 7500) == "7.5M to 7.6M"
    assert pick.winner(J, 7999) == "7.9M to 8.0M" and pick.winner(J, 8000) == "8.0M+"
    assert pick.winner(I, D("50.9")) == "<51.0" and pick.winner(I, D("51.0")) == "51.0 to 51.9"
    assert pick.winner(I, D("51.9")) == "51.0 to 51.9" and pick.winner(I, D("52.0")) == "52.0 to 52.9"
    assert pick.winner(I, D("58.9")) == "58.0 to 58.9" and pick.winner(I, D("59.0")) == "59.0+"
    for v in range(7000, 8500): pick.winner(J, v)           # no gap, no overlap
    for v in range(400, 700): pick.winner(I, D(v) / 10)
    assert pick.jolts_value(7.7) is None and pick.jolts_value(7669) == 7669
    assert pick.ism_value("52.73") is None and pick.ism_value("52.7") == D("52.7")
    o = pick.orders_for(J, "7.4M to 7.5M"); assert len(o) == 8 and sum(s == "YES" for _, s in o) == 1
    print("4 groups, all pass")
t()
