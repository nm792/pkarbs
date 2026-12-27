import t1t2 as T
def ev(rows,win=0): return dict(kind='us',type='us_jobs',slug='x',R=1000,valid=True,mk=[dict(t=rows,win=win,fee=0)])
def test_pre_filter_blocks_priced_in():
    e=ev([[990,'BUY',0,10,.95],[1005,'BUY',0,500,.96]])
    assert T.t1_event(e,2,.80)[2]==0
def test_enters_when_stale():
    e=ev([[990,'BUY',0,10,.40],[1005,'BUY',0,500,.60]])
    pn,st,n=T.t1_event(e,2,.80); assert n==1 and abs(st-200)<1e-6 and pn>0
def test_no_pre_print_no_trade():
    assert T.t1_event(ev([[1005,'BUY',0,500,.6]]),2,.8)[2]==0
def test_boot_lower_below_mean():
    rows=[dict(R=86400*i,pnl=p) for i,p in enumerate([100,-50,20,30,-10,80])]
    lo,hi=T.boot(rows,2000); assert lo<sum(r['pnl'] for r in rows)/6<hi
