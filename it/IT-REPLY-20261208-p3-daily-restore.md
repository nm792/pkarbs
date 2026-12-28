
## 2026-12-09T01:28:48Z P904 A: pk-late-p3-daily.sh back to a22e3afddf (reviewer 0325Z item 1a; p904_pk.py, no model)

### A1 counts now and in .bak-p279 (rc 0)
```
pk-late-p3-daily.sh d87=1 a22=0
pk-late-p3-daily.sh.bak-p279 d87=0 a22=1
Wed 2026-12-09 02:00:00 UTC          31min Tue 2026-12-08 02:00:00 UTC          23h ago pk-late-p3-daily.timer                 pk-late-p3-daily.service
```
### A2 restore (rc 0)
```
SYNTAX_OK
d87=0 a22=1
enabled
```
VERDICT A RESTORED: daily now on a22e3afddf (d87=0), timer kept; previous copy .bak-p904

## 2026-12-09T01:43:09Z P904 A: pk-late-p3-daily.sh back to a22e3afddf (reviewer 0325Z item 1a; p904_pk.py, no model)

### A1 counts now and in .bak-p279 (rc 0)
```
pk-late-p3-daily.sh d87=0 a22=1
pk-late-p3-daily.sh.bak-p279 d87=0 a22=1
Wed 2026-12-09 02:00:00 UTC          16min Tue 2026-12-08 02:00:00 UTC          23h ago pk-late-p3-daily.timer                 pk-late-p3-daily.service
```
VERDICT A ALREADY_OK: script already on a22e3afddf; nothing changed
