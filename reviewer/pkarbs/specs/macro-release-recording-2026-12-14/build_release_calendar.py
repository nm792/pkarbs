#!/usr/bin/env python3
"""Build the scheduled-release list from the two Polymarket pages' Gamma tags: macro-indicators (id 102000) and kpis (id 104548).
Usage: build_release_calendar.py OUT_DIR [--since 2026-11-25]   (network: gamma-api.polymarket.com, read-only)
Writes releases.json (one row per event, with every market's conditionId, token ids and the exact-time flag) and releases.md.
R is EXACT only when endDate has a time of day that is not a placeholder; otherwise R is None and 'r_note' says so (never guessed here)."""
import sys, json, os, urllib.request, gzip, argparse
PLACEHOLDER = {"00:00", "04:59", "05:59", "12:00", "23:59", "03:59", "11:59"}
TAGS = {"macro-indicators": "macro", "kpis": "kpi"}
def r_exact(end):
    if not end: return None, 'no endDate'
    hhmm = end[11:16]
    if hhmm in PLACEHOLDER: return None, 'endDate %s is a placeholder time; real release time must be checked against the source calendar' % hhmm
    return end[:19] + 'Z', 'endDate time of day taken as exact (UNVERIFIED vs source calendar)'
def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'pkarbs-calendar', 'Accept-Encoding': 'gzip'})
    b = urllib.request.urlopen(req, timeout=90).read()
    try: b = gzip.decompress(b)
    except OSError: pass
    return json.loads(b)
def fetch(since):
    ev = {}
    for tag, fam in TAGS.items():
        for q in ('closed=false', 'closed=true&end_date_min=' + since):
            for e in get('https://gamma-api.polymarket.com/events?tag_slug=%s&limit=500&%s' % (tag, q)):
                ev.setdefault(e['id'], (e, set()))[1].add(fam)
    return ev
def row(e, fams):
    R, note = r_exact(e.get('endDate'))
    mk = []
    for m in e.get('markets', []):
        try: toks = json.loads(m['clobTokenIds'])
        except Exception: toks = []
        mk.append(dict(cond=m.get('conditionId'), q=m.get('question'), tokens=toks, closed=m.get('closed')))
    return dict(event_id=e['id'], slug=e['slug'], title=e.get('title'), family='+'.join(sorted(fams)), series=e.get('seriesSlug'), end_date=e.get('endDate'),
                R=R, r_note=note, closed=e.get('closed'), n_markets=len(mk), markets=mk)
def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--since', default='2026-11-25'); a = ap.parse_args(argv)
    rows = sorted((row(e, f) for e, f in fetch(a.since).values()), key=lambda r: r['end_date'] or '')
    os.makedirs(a.out, exist_ok=True)
    json.dump(rows, open(os.path.join(a.out, 'releases.json'), 'w'))
    print(len(rows), 'events;', sum(r['R'] is not None for r in rows), 'with exact-looking R')
if __name__ == '__main__': main(sys.argv[1:])
