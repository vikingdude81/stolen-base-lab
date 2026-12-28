"""Pair @Marcel4Congress rarity take (2026-12-28 X post) against committed lane data.

Checks, from data/fbi/TX-2024 NIBRS microdata + latest ACS B03002:
  1. homicide share of recorded offenses (his "1% of all crimes")
  2. unique Black-race violent-crime suspect records per Black-alone resident (his "<1% commits violence")
See docs/takes/2026-12-30-marcel4congress-rarity.md.
"""
import csv, json, os, sys, urllib.request

BASE = os.path.join(os.path.dirname(__file__), '..', 'data', 'fbi', 'TX-2024')
VIO = lambda c: c == '09A' or c.startswith('11') or c.startswith('12') or c == '13A'

def main():
    vio_inc, tot_off, hom = set(), 0, 0
    with open(os.path.join(BASE, 'NIBRS_OFFENSE.csv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            tot_off += 1
            if r['offense_code'] == '09A':
                hom += 1
            if VIO(r['offense_code']):
                vio_inc.add(r['incident_id'])

    off_all, off_b, off_w = set(), set(), set()
    with open(os.path.join(BASE, 'NIBRS_OFFENDER.csv'), encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            if r['incident_id'] in vio_inc:
                off_all.add(r['offender_id'])
                if r['race_id'] == '20':
                    off_b.add(r['offender_id'])
                elif r['race_id'] == '10':
                    off_w.add(r['offender_id'])

    u = ('https://api.censusreporter.org/1.0/data/show/latest'
         '?table_ids=B03002&geo_ids=04000US48')
    req = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'})
    d = json.loads(urllib.request.urlopen(req, timeout=60).read().decode())
    est = d['data']['04000US48:B03002']['estimate']
    black_pop = est['B03002004'] + est['B03002014']  # non-Hisp Black alone + Hisp Black alone

    known = len(off_b) + len(off_w)
    print('homicide share of recorded NIBRS offenses: %.2f%% (%d/%d)'
          % (100 * hom / tot_off, hom, tot_off))
    print('violent incidents %d | unique offenders %d | black %d | white %d'
          % (len(vio_inc), len(off_all), len(off_b), len(off_w)))
    print('TX Black-alone pop (latest ACS B03002): %d' % black_pop)
    print('Black suspect-records per Black resident/yr: %.2f%%'
          ' (race-mix-adjusted upper: %.2f%%)'
          % (100 * len(off_b) / black_pop,
             100 * len(off_all) * (len(off_b) / known) / black_pop))

if __name__ == '__main__':
    main()
