"""lb_ripa_i5.py — TEST-I5: Long Beach stop-race intensity vs resident population,
Hispanic split out (over-policing monitor folded into the stolen-base frame).

Population base: ACS 2023 B03002 (G2023 layout: 002=Not-Hisp block 002-011,
012=Hispanic block 012-021) for Long Beach city (1600000US0643000).
RIPA perceived-race mapping: Hispanic=012; White/Black/Asian/PI/NA/TwoPlus
= non-Hisp alone cells 003/004/006/007/005/009; Middle Eastern/South Asian proxy
= non-Hisp Some-other-race 008 (unstable proxy, n<250 in stops — flag).
Skew = share of 2024 stops / share of residents. Yield columns from lb_ripa_2024_agg.json.
Note: stops count people PRESENT in Long Beach (incl. commuters/visitors), so any
resident-based skew mixes enforcement intensity with daytime presence — the same
stolen-base caveat in reverse.
Run: E:/lpf_pipeline/.venv/Scripts/python.exe scripts/lb_ripa_i5.py
"""
import json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'stolen-base-lab/1.0', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())

def main():
    j = get('https://data.census.gov/api/access/data/table?id=ACSDT5Y2023.B03002&g=040XX00US06%241600000')
    dat = j['response']['data']; hdr = dat[0]
    row = next(r for r in dat[1:] if r[hdr.index('GEO_ID')] == '1600000US0643000')
    g = lambda c: int(row[hdr.index(c)])
    tot = g('B03002_001E')
    pop = {
        'Hispanic/Latine': g('B03002_012E'),
        'White': g('B03002_003E'),
        'Black/African American': g('B03002_004E'),
        'Asian': g('B03002_006E'),
        'Pacific Islander': g('B03002_007E'),
        'Native American': g('B03002_005E'),
        'Two or More Races': g('B03002_009E'),
        'Middle Eastern or South Asian': g('B03002_008E'),  # proxy: nh some-other-race
    }
    agg = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'lb_ripa_2024_agg.json')))
    agg = {k.replace('(x)', ''): v for k, v in agg.items()}
    stops = {k: v['n'] for k, v in agg.items() if k != 'ALL'}
    tot_s = sum(stops.values())
    out = []
    print('%-32s %8s %7s %7s %7s | %6s %6s %8s' % (
        'race', 'popshare', 'stopshr', 'skew', 'detain%', 'srch%', 'hit%', 'hitsrch%'))
    for k in sorted(pop, key=lambda k: -stops.get(k, 0)):
        ps = 100.0 * pop[k] / tot
        ss = 100.0 * stops.get(k, 0) / tot_s
        a = agg.get(k, {})
        n = a.get('n', 0)
        srch = a.get('searched', 0); contra = a.get('contraband', 0)
        sr = 100.0 * srch / n if n else 0
        hr = 100.0 * contra / n if n else 0
        # ERRATUM 2026-12-23: yield must be P(evidence | searched) = joint/searched.
        # Old code divided ALL evidence-positive stops by searched (inflating yield,
        # esp. White/Hispanic; the parity finding was an artifact).
        joint = a.get('search_evidence', 0)
        hs = 100.0 * joint / srch if srch else 0
        evns = a.get('evidence_no_search', 0)
        det = 100.0 * a.get('detained', 0) / n if n else 0
        out.append({'race': k, 'pop': pop[k], 'pop_share': ps, 'stops': n,
                    'stop_share': ss, 'skew': ss / ps if ps else None,
                    'search_rate': sr, 'hit_per_stop': hr, 'hit_per_search': hs,
                    'evidence_no_search': evns,
                    'detain_rate': det,
                    'arrest_per_stop': 100.0 * a.get('arrest', 0) / n if n else 0})
        print('%-32s %7.1f%% %6.1f%% %6.2fx %6.1f  | %6.1f %6.1f %8.1f' % (
            k, ps, ss, (ss / ps if ps else 0), det, sr, hr, hs))
    res = {'city': 'Long Beach', 'year': 2024, 'pop_total': tot, 'stops_total': tot_s,
           'rows': out,
           'note': 'stops count persons present, not residents; ME/SA pop proxy = non-Hisp some-other-race'}
    json.dump(res, open(os.path.join(ROOT, 'data', 'fbi', 'test_I5_results.json'), 'w'), indent=1)
    print('wrote data/fbi/test_I5_results.json')

if __name__ == '__main__':
    main()
