import cb_bt as C
def mk(R,rows): return dict(slug='x',series='s',R=R,tapes={'c':dict(t=rows,win=0,fee=0)})
def test_plant_fills_at_ask_after_latency():
    ev=[mk(1000,[[990,'BUY',0,50,.5],[1001,'BUY',0,500,.60],[1003,'BUY',0,500,.60]])]
    r=C.score(ev,2,200)[0]
    assert r['fills']==1 and abs(r['stake']-200)<1e-6 and r['pnl']>0   # first buy at/after R+2 is 1003 @0.60
def test_no_fill_when_only_price_above_cap_or_wrong_token():
    ev=[mk(1000,[[1005,'BUY',1,500,.5],[1005,'BUY',0,500,.99]])]
    assert C.score(ev,2,200)[0]['fills']==0
def test_can_lose_when_token_loses_not_possible_by_design_but_fee_reduces():
    ev=[mk(1000,[[1005,'BUY',0,1000,.96]])]
    r=C.score(ev,2,200)[0]; assert r['pnl05']<r['pnl']+1e-9 and r['pnl']<0.05*(200/.96)
