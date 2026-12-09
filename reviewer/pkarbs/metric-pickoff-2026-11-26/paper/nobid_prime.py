"""No-bid fill fix for every Nautilus 1.231 paper sandbox and replay (Nick 9 Dec 13:49Z: "the paper simulator records no fill when a book
has no bids at all, but a real order would fill there"; 13:50Z: buys are measured against ASK depth).

FAULT (nautilus_trader 1.231.0, backtest/engine.pyx):
  OrderMatchingEngine.determine_limit_fills_with_simulation (line 6758) and determine_market_fills_with_simulation (line 6306) both do
      if best_bid is None or best_ask is None: return []      # "No market available"
  whenever a FillModel is set, and SimulatedExchange/OrderMatchingEngine require one (fill_model not None, lines 2831/3992; set_fill_model
  rejects None, line 4170). best_bid is the matching core's bid, which iterate() sets only while the L2 book holds a bid (line 5876) and
  never clears. So a BUY that crosses real asks gets NO fill until the book has shown at least one bid since the node (or replay) began.
  An IOC buy is then canceled with zero fill; a resting maker buy that the ask crosses never fills. A real CLOB fills a buy against asks
  whether or not any bid exists.

The same check blocks a SELL against real bids while the book has never shown an ask (mirror case); the fix covers both sides.

FIX (no engine rebuild): before the first data for an instrument reaches the simulated exchange, if its book holds no bid, push two deltas
  into the EXCHANGE only: ADD a bid of one size increment at one price increment, then DELETE it. The ADD's iterate() initialises the core
  bid; the DELETE removes the level, so the book again holds only real liquidity. The core bid is then initialised for good, and buys
  fill against real ask depth (determine_limit_price_and_volume / determine_market_price_and_volume, the same code that runs when a bid
  exists). The strategy never sees these deltas (they go to the exchange, not the data engine), so decisions are unchanged.
  The mirror prime (ask at 1 - tick, then deleted) runs when the book holds no ask.
  Guards: never primes a side when a real level exists on it (nothing to fix, and no real level can be touched) or while an open order could trade with the
  sentinel during the ADD (a SELL at or below the bid sentinel, a BUY at or above the ask sentinel). Each prime is counted in PRIMED for health.
"""
from __future__ import annotations

PRIMED: dict = {}          # instrument_id str -> ts_ns of the bid prime, or -1 when a real bid was there first (health/audit)
PRIMED_ASK: dict = {}      # same for the mirror case: a SELL against bids when the book never showed an ask (engine.pyx needs both sides)
SKIPPED: dict = {}         # instrument_id str -> reason


def _deltas(instrument, ts_ns, side='BUY'):
    from nautilus_trader.model.data import BookOrder, OrderBookDelta
    from nautilus_trader.model.enums import BookAction, OrderSide
    tick = float(instrument.price_increment)
    sd = OrderSide.BUY if side == 'BUY' else OrderSide.SELL
    px = instrument.make_price(tick if side == 'BUY' else 1.0 - tick)
    sz = instrument.make_qty(float(instrument.size_increment))
    oid = 0x5E17                                  # L2_MBP keys levels by price; the id is informational
    add = OrderBookDelta(instrument.id, BookAction.ADD, BookOrder(sd, px, sz, oid), 0, 0, ts_ns, ts_ns)
    dele = OrderBookDelta(instrument.id, BookAction.DELETE, BookOrder(sd, px, sz, oid), 0, 0, ts_ns, ts_ns)
    return add, dele


def prime_replay_stream(data, instruments):
    """BacktestEngine replays: return data with ADD+DELETE sentinel pairs (bid at one tick, ask at 1 - tick) inserted just BEFORE each
    instrument's first book delta (the book is empty then, so no real level can be touched and no order can rest yet). data ts-sorted."""
    from nautilus_trader.model.data import OrderBookDelta, OrderBookDeltas
    by_id = {i.id: i for i in instruments}
    seen, out = set(), []
    for x in data:
        if isinstance(x, (OrderBookDelta, OrderBookDeltas)) and x.instrument_id not in seen and x.instrument_id in by_id:
            seen.add(x.instrument_id)
            out.extend(_deltas(by_id[x.instrument_id], x.ts_init, 'BUY')); out.extend(_deltas(by_id[x.instrument_id], x.ts_init, 'SELL'))
            PRIMED[str(x.instrument_id)] = x.ts_init; PRIMED_ASK[str(x.instrument_id)] = x.ts_init
        out.append(x)
    return out


def _prime_side(exchange, cache, inst, eng, side, ts_ns, done):
    from nautilus_trader.model.enums import OrderSide
    key = str(inst.id)
    if key in done:
        return True
    book = eng.get_book()
    real = book.best_bid_price() if side == 'BUY' else book.best_ask_price()
    if real is not None:                          # a real level exists: iterate() has set (or will set) the core price from it
        done[key] = -1
        return True
    tick = float(inst.price_increment)
    for o in cache.orders_open(instrument_id=inst.id):   # an open order that could trade with the sentinel during the ADD: skip
        if not o.has_price:
            continue
        if side == 'BUY' and o.side == OrderSide.SELL and float(o.price) <= tick + 1e-12:
            SKIPPED[key] = 'open_sell_at_or_below_bid_sentinel'; return False
        if side == 'SELL' and o.side == OrderSide.BUY and float(o.price) >= 1.0 - tick - 1e-12:
            SKIPPED[key] = 'open_buy_at_or_above_ask_sentinel'; return False
    add, dele = _deltas(inst, ts_ns, side)
    exchange.process_order_book_delta(add)
    exchange.process_order_book_delta(dele)
    done[key] = ts_ns
    return True


def prime_live(exchange, cache, instrument_id, ts_ns):
    """Live SandboxExecutionClient: call from on_data BEFORE super().on_data(data) for each market-data object of an instrument.
    Returns True once both core sides are known to be initialised (primed now, or a real level seen first)."""
    key = str(instrument_id)
    if key in PRIMED and key in PRIMED_ASK:
        return True
    inst = cache.instrument(instrument_id)
    if inst is None:
        return False
    eng = exchange.get_matching_engine(instrument_id)
    if eng is None:
        exchange.add_instrument(inst)
        eng = exchange.get_matching_engine(instrument_id)
    a = _prime_side(exchange, cache, inst, eng, 'BUY', ts_ns, PRIMED)
    b = _prime_side(exchange, cache, inst, eng, 'SELL', ts_ns, PRIMED_ASK)
    if a and b:
        SKIPPED.pop(key, None)
    return a and b


def instrument_ids_of(data):
    """the instrument id a market-data object carries, for the delta types the sandbox passes to the exchange; else None."""
    from nautilus_trader.model.data import OrderBookDelta, OrderBookDeltas, OrderBookDepth10, QuoteTick, TradeTick
    if isinstance(data, (OrderBookDelta, OrderBookDeltas, OrderBookDepth10, QuoteTick, TradeTick)):
        return data.instrument_id
    return None


def wrap_client(client, engine_info=None):
    """Live nodes that wrap SandboxExecutionClient.on_data on the instance (MFW maker_live, PK pickoff/late/MECE): install the prime as the
    OUTERMOST wrapper, after node.build() and every other on_data wrapper, before node.run(). Uses client.exchange at call time, so it also
    covers an exchange rebuilt after build (MFW realistic_sandbox). engine_info: optional dict that gets nobid_fix/nobid_primed for health."""
    orig = client.on_data
    if engine_info is not None:
        engine_info['nobid_fix'] = True; engine_info['nobid_primed'] = 0
    def on_data(d, orig=orig):
        iid = instrument_ids_of(d)
        if iid is not None and not (str(iid) in PRIMED and str(iid) in PRIMED_ASK):
            prime_live(client.exchange, client._cache, iid, d.ts_init)
            if engine_info is not None:
                engine_info['nobid_primed'] = sum(1 for v in PRIMED.values() if v != -1) + sum(1 for v in PRIMED_ASK.values() if v != -1)
        orig(d)
    client.on_data = on_data
    return on_data
