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
from run_nibrs import load_state, CITY_AGENCY

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBI = os.path.join(ROOT, 'data', 'fbi')
# (key, state, city display, ACS state FIPS, place GEOID suffix, NIBRS agency_id)
CITIES = [
    ('Austin', 'TX', 'Austin', '48', '4805000', '19756'),
    ('Chicago', 'IL', 'Chicago', '17', '1714000', '5684'),
    ('LA', 'CA', 'Los Angeles', '06', '0644000', '1206'),
    ('LB', 'CA', 'Long Beach', '06', '0643000', '1205'),
]
# NIBRS 2024 two-digit race codes (98 = not reported, 99 = unknown)
RACE4 = {'10': 'W', '20': 'B', '30': 'I', '40': 'A', '50': 'H'}
RACES = 'WBAIH'
RACE_NAMES = {'W': 'White', 'B': 'Black', 'I': 'Am.Indian/AN', 'A': 'Asian', 'H': 'NatHaw/PI'}
# ACS B02001 columns for single-race shares
ACS_COL = {'W': 'B02001_002E', 'B': 'B02001_003E', 'I': 'B02001_004E',
           'A': 'B02001_005E', 'H': 'B02001_006E'}

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read())

def pop_composition(st_fips, place_id):
    j = get('https://data.census.gov/api/access/data/table?id=ACSDT5Y2023.B02001&g=040XX00US%s%%241600000' % st_fips)
    dat = j['response']['data']; hdr = dat[0]
    gi = hdr.index('GEO_ID')
    row = next(r for r in dat[1:] if r[gi] == '1600000US' + place_id)
    cnt = {k: int(row[hdr.index(col)]) for k, col in ACS_COL.items()}
    tot = sum(cnt.values())   # renormalize to single-race base (NIBRS has no multi-race code)
    return {'single_total': tot, 'counts': cnt,
            'share': {k: cnt[k]/tot for k in RACES}}

def main():
    out = {}
    state_cache = {}
    for key, st, name, st_fips, place_id, ag in CITIES:
        pop = pop_composition(st_fips, place_id)
        if st not in state_cache:
            state_cache[st] = load_state(st)
        vict, offd, vgrp, rel = state_cache[st]
        for grp in ('homicide', 'robbery', 'agg_assault'):
            vrace, orace, pairs = Counter(), Counter(), Counter()
            v_unknown = o_unknown = v_tot = o_tot = 0
            off_unique = {}  # ERRATUM fix 2026-12-23: unique offender endpoints,
            # not one count per victim-link (multi-victim offenders were
            # double-weighted), and NOT conditioned on victim-race availability.
            for vid, gs in vgrp.items():
                if grp not in gs: continue
                vr, _, agency = vict[vid]
                if agency != ag: continue
                v_tot += 1
                if vr in RACE4: vrace[RACE4[vr]] += 1
                else: v_unknown += 1
                for oid, _ in rel.get(vid, []):
                    o = offd.get(oid, '0')
                    if o in RACE4:
                        off_unique.setdefault(oid, RACE4[o])
                    if o in RACE4 and vr in RACE4:
                        orace[RACE4[o]] += 1
                        pairs[RACE4[vr] + RACE4[o]] += 1
                    elif o in RACE4 or vr in RACE4:
                        o_unknown += 1
            vk = sum(vrace[r] for r in RACES); ok = sum(orace[r] for r in RACES)
            if vk == 0: continue
            ouc = Counter(off_unique.values()); ouk = sum(ouc.values())
            r = {'city': name, 'group': grp,
                 'pop_share': {k: round(pop['share'][k], 4) for k in RACES},
                 'vict_n_known': vk, 'vict_n_unknown': v_unknown,
                 'vict_share': {k: round(vrace[k]/vk, 4) for k in RACES},
                 'vict_skew': {k: round((vrace[k]/vk)/pop['share'][k], 2) for k in RACES if vrace[k] >= 10},
                 'vict_n': {k: vrace[k] for k in RACES},
                 'off_link_n_known': ok, 'off_n_partial_unknown': o_unknown,
                 # link-endpoint marginal (victim-linked; multi-victim duplication):
                 'off_link_share': {k: round(orace[k]/ok, 4) if ok else None for k in RACES},
                 'off_share': {k: round(ouc[k]/ouk, 4) if ouk else None for k in RACES},
                 'off_n': {k: ouc[k] for k in RACES},
                 'off_n_known_unique': ouk,
                 'off_skew': {k: round((ouc[k]/ouk)/pop['share'][k], 2) if ouk and ouc[k] >= 10 else None for k in RACES}}
            # backward-compat W/B keys
            r['pop_W_share'] = r['pop_share']['W']; r['pop_B_share'] = r['pop_share']['B']
            r['vict_W_share'] = r['vict_share']['W']; r['vict_B_share'] = r['vict_share']['B']
            r['off_W_share'] = r['off_share']['W']; r['off_B_share'] = r['off_share']['B']
            pk = sum(pairs.values())
            obs_cross = sum(c for k, c in pairs.items() if k[0] != k[1])/pk if pk else 0.0
            exp_cross = sum(pop['share'][a]*pop['share'][b] for a in RACES for b in RACES if a != b)
            if pk:
                r['pairs_n'] = pk
                r['pairs_cross'] = obs_cross
                r['exp_cross_pop'] = exp_cross
                r['O_E_cross'] = round(obs_cross/exp_cross, 3)
                r['O_E_WW'] = round((pairs['WW']/pk)/(pop['share']['W']**2), 3)
                r['O_E_BB'] = round((pairs['BB']/pk)/(pop['share']['B']**2), 3)
                r['O_E_full'] = {ab: round((pairs[ab]/pk)/(pop['share'][ab[0]]*pop['share'][ab[1]]), 2)
                                 for ab in pairs if pairs[ab] >= 5}
                # W/B-only pairs vs expectation CONDITIONAL on the pair being W or B
                # (unrestricted-population expectation inflates O/E on a restricted
                # denominator — external review 2026-12-23).
                wb_n = pairs['WW']+pairs['WB']+pairs['BW']+pairs['BB']
                if wb_n:
                    sW, sB = pop['share']['W'], pop['share']['B']
                    exp_wb = 2*sW*sB/(sW+sB)**2
                    obs_wb = (pairs['WB']+pairs['BW'])/wb_n
                    r['wb_pairs_n'] = wb_n
                    r['obs_cross_wb'] = round(obs_wb, 3)
                    r['exp_cross_wb_cond'] = round(exp_wb, 3)
                    r['O_E_cross_WB'] = round(obs_wb/exp_wb, 3)
            out_key = '%s_%s' % (key, grp)
            out[out_key] = r
            print('== %s %s (vict n=%d unk=%d | off n=%d)' % (name, grp, vk, v_unknown, ok))
            for k in RACES:
                print('   %-14s pop %6.2f%%  vict %6.2f%% (n=%-5d x%s)  off %6.2f%% (n=%-5d x%s)' % (
                    RACE_NAMES[k], 100*pop['share'][k], 100*r['vict_share'][k], vrace[k],
                    ('%.1f' % r['vict_skew'][k]) if k in r['vict_skew'] else 'n<10',
                    100*(r['off_share'][k] or 0), orace[k],
                    ('%.1f' % r['off_skew'][k]) if r['off_skew'][k] is not None else 'n<10'))
    with open(os.path.join(FBI, 'test_I4_results.json'), 'w') as f:
        json.dump(out, f, indent=1)
    print('wrote data/fbi/test_I4_results.json')

if __name__ == '__main__':
    main()
