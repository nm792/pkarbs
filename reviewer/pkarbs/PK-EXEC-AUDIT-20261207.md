# PK execution and latency audit: P3, late WTI, MECE (7 Dec 2026 ~06:10Z)

Asked by Nick 05:29-05:31Z: "use every possible technique to reduce latency and ensure we get the fill at the price and volume the model requires ... the same goes for every other strategy and cell". Template: /mnt/project-files/reviewer/golive/A2-L1-EXEC-AUDIT-20261207.md.
Code read: pkarbs reviewer c57d2c56df late-leader-paper/ll_strategy.py, ll_core.py, ll_live.py; mentions-mece-paper/mm_strategy.py, mm_core.py, mm_live.py. Venue/adapter read: nautilus_trader 1.231.0 adapters/polymarket/execution.py and py-clob-client-v2 1.2.2 client.py (the client Nautilus 1.231 requires). Measured inputs: J1 latency probe 29 Nov (clob keep-alive RTT p50 48.5 ms, fresh connection 61.7 ms, EIP-712 sign 4.2 ms).
All three cells are paper takers. Each order is a marketable limit BUY, IOC (Polymarket FAK). Late cells: one decision per arm at end minus lead, limit = own best ask + 0.02, size = min($ cap / ask, 50% of own-ask depth up to the limit). MECE: buys every leg's NO at its own best ask, with equal shares = the smallest top-of-book size, sent as one Nautilus order list.

## Already used (no change)
| item | how |
|---|---|
| WebSocket L2 books, own token only | subscribe_order_book_deltas, book_type L2_MBP (SETTLED A.1) |
| Taker IOC (FAK) in one shot | all orders IOC |
| Depth-aware limit (late cells) | limit ask + 0.02 and size capped at 50% of the depth inside it (ll_core.decide) |
| Event-driven decisions (MECE) | decides on every own-book delta, 60 s cooldown per set |
| Batch submit (MECE) | submit_order_list; the adapter posts it through post_orders (execution.py 1381-1570) |
| Instruments preloaded | the universe is loaded at start (P3 ~1,950 tokens, 300 s connect timeout) |
| Fees | PolymarketFeeModel |
| Paper latency, P3 | 150 ms taker hold + 29 ms network (M60, M63), $500 sandbox cash, settlement inside Nautilus (P261 parity, Nick card 5 Dec) |

## Not relevant
Heartbeats, cancel/replace, post-only, GTD, maker rebates: no PK order rests on the book. Order emulation and contingent orders: not used.
Pre-signing orders before the decision: the price and size are inside the signed order, and a late cell knows its price only at the decision. Nautilus has no hook for this, and the gain is about 4 ms against a 150 ms venue hold. X3 takes the useful part, for MECE.
Network path: the venue's taker hold (150 ms) is the largest delay; J1's one-way delay is 29 ms. A host closer to the CLOB needs a new server (Nick 3 Dec 14:15Z: no new server spending) and a measurement of where the CLOB sits. Not proposed.

## Changes that leave decisions unchanged (execution only)
| # | cells | gap (evidence) | effect |
|---|---|---|---|
| X1 | all | Order metadata is not pre-loaded. Nautilus passes only neg_risk to create_order (execution.py 1505, 1758, 1823). On the first order for a token, py-clob-client-v2 makes a GET for tick size, plus a GET for neg_risk when the market is not neg-risk (the late cells), plus a one-off version GET. P3 and late WTI trade each token about once, so almost every live order would pay this. Fix: at start, call get_clob_market_info once per market, which fills tick size, neg_risk and fee for both tokens. | saves ~50-100 ms per live order (1-2 round trips at 48.5 ms) |
| X2 | all | The connection is not kept warm. The client uses one HTTP/2 connection (httpx), which goes cold when idle. Fix: GET /ok every 15 s. | ~13 ms (61.7 vs 48.5 ms p50) |
| X3 | MECE | Batch orders are signed one at a time (await to_thread per order, execution.py 1508): about 4.2 ms x legs before the post, or 46 ms for 11 legs. On a first fire without X1, each leg also waits for its own tick-size GET, about 0.5 s for 10 legs. Fix: sign the legs at the same time. | ~4 ms x (legs - 1) |
| X4 | MECE | Batch limit. MAXLEGS is 20 (mm_live.py:17), the adapter does not split batches, and Polymarket takes 1-15 orders per batch (docs read 29 Nov). A 16-20 leg set would be rejected live. Fires so far: 3 legs x61, 4 x1, 5 x4, 7 x1, 11 x4. Fix: split into batches of up to 15, sent at the same time. | prevents rejected sets |
| X5 | late | An arm is marked done before the order is sent (ll_strategy.on_tick), so a venue reject (e.g. HTTP 425 after a matching-engine restart) loses the arm. Fix: resend the same order once on a reject, never on a zero fill. | recovers rejected arms |
| X6 | MECE, late WTI | Paper is not at P3 parity. MECE calls build_factories() with defaults: 250 ms hold, 0 ms network, $100,000 sandbox, no settlement inside Nautilus. Late WTI on J1 still runs pkarbs 1609b8e908 without the parity flags (P278 read 02:54Z). P261k, already approved 5 Dec, is pending. Fix: give MECE the same flags as P3. | paper fills closer to live; decisions unchanged |

## Changes that alter decisions (run first as paper variants beside the parent)
| # | cells | gap | effect |
|---|---|---|---|
| D1 | P3, late WTI | Decisions use a 1 s timer (LateConfig timer_s 1), so they land 0-1 s after the arm time. Fix: clock.set_time_alert at exactly end minus lead. | earlier decision; the book snapshot moves by up to 1 s, so some trades change |
| D2 | MECE | Each leg is bought only at its best ask, sized to the smallest top size. If any leg's top level goes during the hold, the set breaks and the leftovers are sold at the bid. Fix: walk deeper levels while sum(NO asks) + fees < legs - 1. | more complete sets; changes size and limits |
| D3 | late | FOK (all or none) instead of FAK would give the full size or nothing. | not recommended: it turns partial fills into misses |

## Fact to note (not for me to decide)
SETTLED A.3 (17 Nov) says the taker hold on non-weather markets is 250 ms. Nick's card M60 (29 Nov 15:56Z) says 150 ms is the standard and 250 ms the sensitivity line. P3 runs 150 ms and MECE runs 250 ms.

## Proposed order
1. Build X1-X5 in the live execution path (an adapter subclass, no change to any strategy rule), with planted tests: a cold-cache first order, a 20-leg set, a 425 reject. Sandbox only. No cell trades live: PK stays paper (TRADING-AUTHORISATION 7 Dec).
2. X6: restart MECE with the P3 parity flags, after the P275 --no-inplay restart.
3. D1 and D2: paper variants beside the parents (new parameters, so G-NEWCELL does not cover them). They need Prime memory, which was at 398 MB at 03:13Z.
Confidence 8/10. To reach 9 I need a live-path test that times a cold vs a warm first order on J1, which is read-only (no order is sent).
