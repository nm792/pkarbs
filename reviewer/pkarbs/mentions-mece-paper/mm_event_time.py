"""EVENT-TIME GATE for mentions markets (no Nautilus import). Fixes I-57: the old 'during' window was [T-6h, T] with T = the market endDate
(23:59Z or midnight ET), NOT the event. Jensen GTC keynote was 1 Dec 2:00 PM ET = 19:00Z; the node bought YES from 23:00Z, after the keynote.
Rule: a mentions token may be bought only BEFORE the event starts. After the start the words are being said and the frozen base rate q is stale.
The start comes from the market's own rules text (Polymarket Gamma `description`), converted from US Eastern with the zoneinfo database.
Gamma's `startTime` is NOT used: it is an upload/listing time (e.g. 18:00Z for a 19:00Z keynote).
Fail closed: if the rules text has no parseable date, parse_schedule returns None and gate() says NO.
Kinds: 'event' (a speech/hearing/call on a date), 'period' (e.g. 'between November 1, 2026, 12:00 AM ET and November 30, 2026, 11:59 PM ET').
A date with no clock time ('on December 3, 2026') gives time_known=False and start = 00:00 ET that day (conservative: blocks the whole day).
Slots later than the start are dropped by slots_before_start(); buys are also blocked from the start until the market closes (no after-event buys)."""
import re
import datetime as dt
from zoneinfo import ZoneInfo

ET = ZoneInfo('America/New_York')
MONTHS = {m: i for i, m in enumerate(['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december'], 1)}
_M = '(?:' + '|'.join(m.capitalize() for m in MONTHS) + ')'
_TIME = r'(\d{1,2}):(\d{2})\s*([AP]M)\s*ET'
DATE_RE = re.compile(r'(%s)\s+(\d{1,2}),\s*(\d{4})(?:,?\s*(?:at\s+)?%s)?' % (_M, _TIME))
PERIOD_RE = re.compile(r'between\s+(%s\s+\d{1,2},\s*\d{4}),?\s*%s\s+and\s+(%s\s+\d{1,2},\s*\d{4}),?\s*%s' % (_M, _TIME, _M, _TIME))


class Schedule:
    def __init__(self, kind, start, end, time_known, source):
        self.kind, self.start, self.end, self.time_known, self.source = kind, start, end, time_known, source

    def __repr__(self):
        return 'Schedule(%s start=%s end=%s time_known=%s)' % (self.kind, dt.datetime.fromtimestamp(self.start, dt.timezone.utc).isoformat(), self.end and dt.datetime.fromtimestamp(self.end, dt.timezone.utc).isoformat(), self.time_known)


def _et(month, day, year, hh=0, mm=0, ap=None):
    if ap:
        hh = hh % 12 + (12 if ap.upper() == 'PM' else 0)
    return dt.datetime(year, MONTHS[month.lower()], day, hh, mm, tzinfo=ET).timestamp()


def _iso(s):
    return dt.datetime.fromisoformat(s.replace('Z', '+00:00')).timestamp() if s else None


def parse_schedule(description, end_date_iso=None):
    """-> Schedule or None. `description` = Gamma market/event description; `end_date_iso` = market endDate."""
    if not description:
        return None
    pm = PERIOD_RE.search(description)
    if pm:
        d1 = re.match(r'(\w+)\s+(\d+),\s*(\d{4})', pm.group(1)); d2 = re.match(r'(\w+)\s+(\d+),\s*(\d{4})', pm.group(5))
        s = _et(d1.group(1), int(d1.group(2)), int(d1.group(3)), int(pm.group(2)), int(pm.group(3)), pm.group(4))
        e = _et(d2.group(1), int(d2.group(2)), int(d2.group(3)), int(pm.group(6)), int(pm.group(7)), pm.group(8))
        return Schedule('period', s, e, True, pm.group(0))
    m = DATE_RE.search(description)
    if not m:
        return None
    mon, day, yr, hh, mi, ap = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4), m.group(5), m.group(6)
    if hh is None:
        return Schedule('event', _et(mon, day, yr), _iso(end_date_iso), False, m.group(0))
    return Schedule('event', _et(mon, day, yr, int(hh), int(mi), ap), _iso(end_date_iso), True, m.group(0))


def gate(sched, now, guard_s=0):
    """True = a BUY is allowed at unix time `now`: only strictly before start - guard_s. None schedule = blocked (fail closed)."""
    return sched is not None and now < sched.start - guard_s


def slots_before_start(slot_list, sched, guard_s=0):
    """Drop every decision slot (variant, t) that is not before the start. No schedule -> no slots."""
    return [(v, t) for v, t in slot_list if gate(sched, t, guard_s)]
