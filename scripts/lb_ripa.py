"""Fetch Long Beach RIPA stop microdata (2024) from ODS v2.1 and aggregate by race.

Over-policing monitor (TEST-I5): stop intensity per race vs population, plus the
fairness core — search rate, consent-search rate, contraband hit rate, and arrest
rate per stop. Low hit-rate + high stop-rate = surveillance in excess of yield.
Usage: python lb_ripa.py
"""
import json, time, urllib.parse, urllib.request, collections, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://data.longbeach.gov/api/explore/v2.1/catalog/datasets/police-stop-data-ripa-copy/records'
FIELDS = ('perceived_race_simplified,stop_type,was_searched,did_consent_for_person_search,'
          'did_consent_for_property_search,num_contrabands_or_evidences,stop_resulted_in_arrest,'
          'was_detained,stopduration,all_reason_for_stop,result_in_citation,result_in_warning,record_year')

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'stolen-base-lab/1.0'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())

def fetch(where):
    rows, off = [], 0
    while True:
        u = '%s?where=%s&select=%s&limit=100&offset=%d' % (
            BASE, urllib.parse.quote(where), urllib.parse.quote(FIELDS), off)
        j = get(u)
        rows.extend(j['results'])
        off += 100
        if off >= j['total_count']:
            break
        time.sleep(0.15)
    return rows

def main():
    rows = fetch("record_year=2024")
    print('fetched', len(rows))
    out = os.path.join(ROOT, 'data', 'fbi', 'lb_ripa_2024.json')
    json.dump(rows, open(out, 'w'))
    agg = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        k = r['perceived_race_simplified'] or 'unknown'
        a = agg[k]
        a['n'] += 1
        if r['was_searched'] == 'Yes': a['searched'] += 1
        if r['did_consent_for_person_search'] == 1: a['consent_person'] += 1
        if r['did_consent_for_property_search'] == 1: a['consent_prop'] += 1
        if int(r['num_contrabands_or_evidences'] or 0) > 0: a['contraband'] += 1
        if r['stop_resulted_in_arrest'] == 'Yes': a['arrest'] += 1
        if r['was_detained'] == 'Yes': a['detained'] += 1
        if r['stop_type'] == 'Pedestrian': a['ped'] += 1
        a['dur'] += (r['stopduration'] or 0)
        rs = r['all_reason_for_stop'] or 'unrecorded'
        a['reason:' + rs.split(',')[0].strip().lower()] += 1
    res = {k: dict(v) for k, v in agg.items()}
    json.dump(res, open(os.path.join(ROOT, 'data', 'fbi', 'lb_ripa_2024_agg.json'), 'w'), indent=1)
    hdr = '%-32s %6s %7s %7s %7s %7s %7s %7s %6s' % ('race','n','srch%','cons%','hit%','arr%','det%','ped%','dur')
    print(hdr)
    tot = collections.Counter()
    for v in res.values(): tot.update(v)
    for k in sorted(res, key=lambda k: -res[k]['n']):
        v = res[k]; n = v['n']
        print('%-32s %6d %7.1f %7.1f %7.1f %7.1f %7.1f %7.1f %6.1f' % (
            k, n, 100*v['searched']/n, 100*v['consent_person']/n, 100*v['contraband']/n,
            100*v['arrest']/n, 100*v['detained']/n, 100*v['ped']/n, v['dur']/n))
    n = tot['n']
    print('%-32s %6d %7.1f %7.1f %7.1f %7.1f %7.1f %7.1f %6.1f' % (
        'ALL', n, 100*tot['searched']/n, 100*tot['consent_person']/n, 100*tot['contraband']/n,
        100*tot['arrest']/n, 100*tot['detained']/n, 100*tot['ped']/n, tot['dur']/n))
    reasons = {k: v for k, v in tot.items() if k.startswith('reason:')}
    print('reasons(2024):', sorted(reasons.items(), key=lambda x: -x[1])[:8])

if __name__ == '__main__':
    main()
