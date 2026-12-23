"""test_i4.py — TEST I4: fold LOCAL POPULATION composition into the NIBRS race analysis.

TEST I1 conditioned on the crime-data marginals (fixed-margin O/E). I4 asks the
stronger question: vs the city's RESIDENTIAL population (ACS 2023 B02001),
  (a) which races are over/under-represented among homicide/robbery victims and
      offenders of the city police agency, and
  (b) what share of victim-offender W/B pairs is cross-race compared with random
      city-population encounters (expected cross = 2*sW*sB).

Run from repo root: python scripts/test_i4.py
Writes data/fbi/test_I4_results.json.
"""
import json, os, sys, csv, urllib.request
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run_nibrs import load_state, CITY_AGENCY, RACE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBI = os.path.join(ROOT, 'data', 'fbi')
CITY_GEO = {'TX': ('Austin', '48', '4805000'), 'IL': ('Chicago', '17', '1714000')}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())

def pop_composition(st_fips, place_id):
    j = get('https://data.census.gov/api/access/data/table?id=ACSDT5Y2023.B02001&g=040XX00US%s%%241600000' % st_fips)
    dat = j['response']['data']; hdr = dat[0]
    gi = hdr.index('GEO_ID')
    row = next(r for r in dat[1:] if r[gi] == '1600000US' + place_id)
    tot = int(row[hdr.index('B02001_001E')])
    w = int(row[hdr.index('B02001_002E')])   # white alone or in combination
    b = int(row[hdr.index('B02001_003E')])   # black alone or in combination
    return {'total': tot, 'W': w, 'B': b, 'sW': w/tot, 'sB': b/tot}

def main():
    out = {}
    for st in ('TX', 'IL'):
        name, st_fips, place_id = CITY_GEO[st]
        pop = pop_composition(st_fips, place_id)
        vict, offd, vgrp, rel = load_state(st)
        ag = CITY_AGENCY[st]
        for grp in ('homicide', 'robbery', 'agg_assault'):
            vrace, orace, pairs = Counter(), Counter(), Counter()
            for vid, gs in vgrp.items():
                if grp not in gs: continue
                vr, _, agency = vict[vid]
                if agency != ag: continue
                if vr in RACE: vrace[RACE[vr]] += 1
                for oid, _ in rel.get(vid, []):
                    o = offd.get(oid, '0')
                    if o in RACE and vr in RACE:
                        orace[RACE[o]] += 1
                        pairs[RACE[vr] + RACE[o]] += 1
            vk = vrace['W'] + vrace['B']; ok = orace['W'] + orace['B']
            if vk == 0: continue
            r = {'city': name, 'group': grp,
                 'pop_W_share': round(pop['sW'], 4), 'pop_B_share': round(pop['sB'], 4),
                 'vict_n_known': vk, 'vict_W_share': round(vrace['W']/vk, 4), 'vict_B_share': round(vrace['B']/vk, 4),
                 'off_n_known': ok, 'off_W_share': round(orace['W']/ok, 4) if ok else None,
                 'off_B_share': round(orace['B']/ok, 4) if ok else None}
            pk = sum(pairs.values())
            obs_cross = (pairs['WB']+pairs['BW'])/pk if pk else 0.0
            exp_cross = 2*pop['sW']*pop['sB']
            if pk:
                r.update(pairs_n=pk,
                         pairs_WW=pairs['WW'], pairs_BB=pairs['BB'],
                         pairs_cross=obs_cross,
                         exp_cross_pop=exp_cross,
                         O_E_cross=round(obs_cross/exp_cross, 3),
                         O_E_WW=round((pairs['WW']/pk)/(pop['sW']**2), 3),
                         O_E_BB=round((pairs['BB']/pk)/(pop['sB']**2), 3))
            key = '%s_%s' % (st, grp)
            out[key] = r
            print('%-10s %-11s pop W %.3f B %.3f | victims W %.3f (x%.2f) B %.3f (x%.2f) | offenders W %.3f B %.3f | pairs n=%d cross %.3f vs pop-expected %.3f (O/E %.2f)' %
                  (name, grp, pop['sW'], pop['sB'],
                   r['vict_W_share'], r['vict_W_share']/pop['sW'],
                   r['vict_B_share'], r['vict_B_share']/pop['sB'],
                   (r['off_W_share'] or 0), (r['off_B_share'] or 0),
                   pk, obs_cross if pk else 0, exp_cross if pk else 0, r.get('O_E_cross', 0)))
    with open(os.path.join(FBI, 'test_I4_results.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('wrote data/fbi/test_I4_results.json')

if __name__ == '__main__':
    main()
