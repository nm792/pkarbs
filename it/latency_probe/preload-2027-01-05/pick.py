"""Pre-loaded bucket pick for 5 Jan 2027 JOLTS (event 1495798) and ISM Manufacturing (event 1495787). Pure logic, no I/O. PK, 1 Jan 2027.
Rules text (Gamma, read 1 Jan 2027 05:29Z): JOLTS resolves in THOUSANDS, a value exactly on an edge goes to the HIGHER bracket.
ISM resolves at ONE decimal; 'between 51.0 and 51.9' is inclusive at both ends, so the 10 brackets leave no gap.
Do NOT use pickoff_core.parse_predicate/evaluate for these: it refuses a value that sits on a 'between' edge (returns None), which is wrong for both events."""
from decimal import Decimal

JOLTS = [("<7.4M", None, 7400), ("7.4M to 7.5M", 7400, 7500), ("7.5M to 7.6M", 7500, 7600), ("7.6M to 7.7M", 7600, 7700),
         ("7.7M to 7.8M", 7700, 7800), ("7.8M to 7.9M", 7800, 7900), ("7.9M to 8.0M", 7900, 8000), ("8.0M+", 8000, None)]   # [lo, hi) in thousands
ISM = [("<51.0", None, Decimal("51.0")), ("51.0 to 51.9", Decimal("51.0"), Decimal("52.0")), ("52.0 to 52.9", Decimal("52.0"), Decimal("53.0")),
       ("53.0 to 53.9", Decimal("53.0"), Decimal("54.0")), ("54.0 to 54.9", Decimal("54.0"), Decimal("55.0")), ("55.0 to 55.9", Decimal("55.0"), Decimal("56.0")),
       ("56.0 to 56.9", Decimal("56.0"), Decimal("57.0")), ("57.0 to 57.9", Decimal("57.0"), Decimal("58.0")), ("58.0 to 58.9", Decimal("58.0"), Decimal("59.0")),
       ("59.0+", Decimal("59.0"), None)]   # [lo, hi) at one decimal: 51.9 < 52.0 so half-open equals the inclusive wording


def winner(table, value):
    """value: int thousands (JOLTS) or Decimal with exactly one decimal (ISM). Returns the bucket label whose [lo, hi) holds it."""
    hits = [lab for lab, lo, hi in table if (lo is None or value >= lo) and (hi is None or value < hi)]
    assert len(hits) == 1, hits
    return hits[0]


def jolts_value(thousands):
    if not isinstance(thousands, int) or isinstance(thousands, bool) or not (1000 <= thousands <= 20000):
        return None            # a rounded headline ('7.7 million') is NOT a value: skip, never guess
    return thousands


def ism_value(text):
    d = Decimal(str(text))
    if d != d.quantize(Decimal("0.1")) or not (Decimal("20") <= d <= Decimal("80")):
        return None
    return d


def orders_for(table, win_label):
    """The fire table for one event: YES of the winning bucket, NO of every other bucket. Exactly len(table) orders."""
    return [(lab, "YES" if lab == win_label else "NO") for lab, _, _ in table]
