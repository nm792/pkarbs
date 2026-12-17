import macro_bt as M,inspect
fails=0
def chk(n,c):
    global fails
    print("ok  " if c else "FAIL",n); fails+= (not c)
R=1000.0
tape=[[900,"BUY",1,50,0.60],[1001,"BUY",1,10,0.55],[1003,"BUY",1,100,0.80],[1004,"BUY",1,100,0.82],[1005,"SELL",1,100,0.9],[1006,"BUY",0,100,0.2]]
e=M.entry(tape,1,R,2)
chk("first BUY of the token at/after R+L, not the earlier pre-print or the too-early row",e and e["price"]==0.80 and e["delay"]==3)
chk("size is depth within +2c (100+100 at <=0.82), capped by usd/p",abs(e["size"]-200)<1e-9 and e["avail"]==200)
chk("entry takes the token the print makes true (public at R) and no resolution or later-price argument",list(inspect.signature(M.entry).parameters)[:4]==['tape','tok','R','L'] and not any(k in inspect.signature(M.entry).parameters for k in ('y','outcome','final','win')))
chk("price above 0.97 not taken",M.entry([[1010,"BUY",1,10,0.99]],1,R,2) is None)
chk("other token ignored",M.entry([[1010,"BUY",0,10,0.5]],1,R,2) is None)
chk("rule_time CPI winter 13:30Z",M.rule_time("may-inflation-us-monthly","2026-12-10T13:30:00Z")==__import__('datetime').datetime(2026,12,10,13,30,tzinfo=__import__('datetime').timezone.utc).timestamp())
chk("rule_time excludes uk",M.rule_time("sept-nov-unemployment-rate-uk","2026-01-20T00:00:00Z") is None)
print("FAILS",fails)
