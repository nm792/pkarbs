"""Per-market taker hold for the Nautilus paper nodes (7 Dec 2026, P-HOLD-1, Nick 05:42:52Z: 'use whatever matches the reality of the platform').
SOURCED RULE (docs.polymarket.com/concepts/order-lifecycle 'Match or Rest'; live GET clob.polymarket.com/clob-markets/{condition_id}, read 7 Dec 2026):
  itode true  => 150 ms  (taker delay on selected crypto/finance up/down markets)
  sd > 0      => sd x 1000 ms  (sports/game delay, e.g. sd 1 => 1000 ms)
  neither     => 0 ms
plus the network latency, added by the caller. One value per MARKET (condition id), never one global number.
Pure rule + a cache. The cache is filled by preload() BEFORE the node starts (blocking HTTP is fine there); at submit time only the cache is read (no network on the event loop).
A market whose read failed gets the fallback and is logged 'fallback', so it is visible in holds.json and never silent."""
import json, gzip, urllib.request, threading

ITODE_MS = 150


def hold_ms(doc):
    """doc = clob-markets/{cond} JSON ('itode' bool, 'sd' int seconds). Returns the hold in ms."""
    if doc.get('itode') is True:
        return ITODE_MS
    sd = doc.get('sd')
    if isinstance(sd, (int, float)) and not isinstance(sd, bool) and sd > 0:
        return int(round(sd * 1000))
    return 0


def fetch_clob_market(cond):
    req = urllib.request.Request('https://clob.polymarket.com/clob-markets/' + cond, headers={'Accept-Encoding': 'gzip', 'User-Agent': 'pkarbs-hold'})
    raw = urllib.request.urlopen(req, timeout=20).read()
    try:
        raw = gzip.decompress(raw)
    except OSError:
        pass
    return json.loads(raw)


def cond_of(instrument_id):
    """'0xabc...-123.POLYMARKET' (or just '0xabc...') -> '0xabc...'"""
    return str(instrument_id).split('-')[0]


class HoldTable:
    def __init__(self, fallback_ms, fetch=fetch_clob_market):
        self.fallback_ms, self.fetch, self.rows, self.lock = fallback_ms, fetch, {}, threading.Lock()

    def preload(self, conds):
        for c in sorted(set(conds)):
            if c in self.rows:
                continue
            try:
                d = self.fetch(c)
                row = dict(hold_ms=hold_ms(d), itode=d.get('itode'), sd=d.get('sd'), source='clob-markets')
            except Exception as e:
                row = dict(hold_ms=self.fallback_ms, itode=None, sd=None, source='fallback', error=repr(e)[:120])
            with self.lock:
                self.rows[c] = row
        return self.rows

    def get(self, instrument_id):
        r = self.rows.get(cond_of(instrument_id))
        return (r['hold_ms'], r['source']) if r else (self.fallback_ms, 'fallback-unloaded')

    def dump(self, path):
        with self.lock:
            json.dump(self.rows, open(path, 'w'), indent=1)


def apply_hold(exchange, table, instrument_id, net_ns, models, LatencyModel):
    """Set the exchange's latency model for THIS order (Nautilus reads insert_latency at send time, synchronously, so one swap per submit is exact).
    models: dict cache hold_ms -> LatencyModel. Returns the hold (ms) used."""
    ms, _ = table.get(instrument_id)
    m = models.get(ms)
    if m is None:
        m = models[ms] = LatencyModel(base_latency_nanos=0, insert_latency_nanos=ms * 1_000_000 + net_ns, update_latency_nanos=net_ns, cancel_latency_nanos=net_ns)
    exchange.set_latency_model(m)
    return ms
