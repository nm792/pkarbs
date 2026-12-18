import uncapped as U
T=lambda rows:[list(r) for r in rows]
def lad(rows,L=2,R=1000): return U.ladder(T(rows),0,R,L)
def test_ladder_no_fill_cases():
    assert lad([[1001,'BUY',0,100,.5]])is None                    # before R+L
    assert lad([[1003,'BUY',1,100,.5]])is None                    # wrong token
    assert lad([[1003,'SELL',0,100,.5]])is None                   # not a buy
    assert lad([[1003,'BUY',0,100,.98]])is None                   # above 0.97
def test_cap_binds_and_ladder_prices_each_print():
    l=lad([[1003,'BUY',0,100,.50],[1004,'BUY',0,100,.60],[1040,'BUY',0,500,.55]])   # 1040 outside 30 s window
    assert [round(p,2) for p,s in l['rows']]==[.5,.6]
    st,pn,p5,sh=U.fill(l,None,'B',0)
    assert abs(st-110)<1e-9 and abs(pn-(100*.5+100*.4))<1e-9 and sh==200
    st,pn,p5,sh=U.fill(l,25,'B',0); assert abs(st-25)<1e-9 and abs(sh-50)<1e-9      # cap takes cheapest first
def test_slack_mode_excludes_high_ladder_and_prices_at_entry():
    l=lad([[1003,'BUY',0,100,.50],[1004,'BUY',0,100,.60]])
    st,pn,p5,sh=U.fill(l,None,'A',0); assert sh==100 and abs(pn-50)<1e-9
def test_fee_reduces_pnl_and_pnl05_at_high_price():
    l=lad([[1003,'BUY',0,1000,.96]]); st,pn,p5,sh=U.fill(l,None,'B',0.0); assert p5<pn and pn>0
    st,pn2,p52,sh=U.fill(l,None,'B',0.072); assert pn2<pn            # a real fee rate lowers it
def test_burst_flag_can_be_false():
    m=[dict(t=[[900+i,'BUY',0,1,.5] for i in range(20)])]; assert U.burst(m,1000) is False   # busy before, nothing after
    m=[dict(t=[[1000+i,'BUY',0,1,.5] for i in range(10)])]; assert U.burst(m,1000) is True
