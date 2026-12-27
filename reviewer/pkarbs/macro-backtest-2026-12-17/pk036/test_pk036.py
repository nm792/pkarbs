"""PK-036 tests: each can fail. Run: python3 -m pytest test_pk036.py  (or python3 test_pk036.py)."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) 
import uncapped as U, pk036 as P
R=1_000_000
def mk(trades,win=1,fee=0.0): return dict(cid='c',t=trades,win=win,fee=fee)
def ev(markets,kind='CORP',R=R): return dict(kind=kind,series='x',slug='s',R=R,markets=markets,valid=U.burst(markets,R),basis='',ekind='kpi',n_mk=1)
def test_burst_true_after_release():
    m=[mk([[R-100,'BUY',1,10,.5]]+[[R+2+i,'BUY',1,10,.5] for i in range(6)])]
    assert U.burst(m,R) is True
def test_burst_false_when_activity_is_before_release():
    m=[mk([[R-30-i,'BUY',1,10,.5] for i in range(8)]+[[R+5,'BUY',1,10,.5]])]
    assert U.burst(m,R) is False and P.pre_burst([mk([[R-400-i,'BUY',1,1,.5] for i in range(1)]+[[R-100-i,'BUY',1,1,.5] for i in range(8)])],R) is True
def test_entry_uses_only_trades_at_or_after_R_plus_L_and_price_cap():
    t=[[R+1,'BUY',1,50,.40],[R+5,'BUY',1,100,.99],[R+6,'BUY',1,20,.45]]
    lad=U.ladder(t,1,R,2)
    assert lad['price']==0.45 and lad['t']==R+6   # R+1 is too early (L=2), 0.99 is above 0.97 cap
def test_pnl_matches_hand_calc_and_wrong_token_gives_no_fill():
    t=[[R+3,'BUY',1,100,.40]]
    rows=U.score([ev([mk(t,win=1)])],2,None,'A')
    assert abs(rows[0]['pnl']-100*(1-.40))<1e-9 and rows[0]['fills']==1
    rows2=U.score([ev([mk(t,win=0)])],2,None,'A')
    assert rows2[0]['fills']==0 and rows2[0]['pnl']==0
def test_fee_reduces_pnl():
    t=[[R+3,'BUY',1,100,.40]]
    r=U.score([ev([mk(t,fee=0.05)])],2,None,'A')[0]
    assert abs(r['pnl']-100*(1-.40-0.05*.4*.6))<1e-9
def test_cap_binds():
    t=[[R+3,'BUY',1,1000,.40]]
    assert abs(U.score([ev([mk(t)])],2,200,'A')[0]['stake']-200)<1e-6
    assert U.score([ev([mk(t)])],2,None,'A')[0]['stake']>399
def test_region_labels():
    assert P.region(dict(kind='CB',series='Bank of Korea',basis='NOMINAL x',ekind='')).startswith('CB nominal')
    assert P.region(dict(kind='CB',series='ECB',basis='AGENCY clock',ekind='')).startswith('CB official')
    assert P.region(dict(kind='CORP',series='x',basis='',ekind='beat_eps'))=='CORP EPS beat'
if __name__=="__main__":
    n=0
    for k,v in list(globals().items()):
        if k.startswith('test_'): v(); n+=1
    print(n,'tests pass')
