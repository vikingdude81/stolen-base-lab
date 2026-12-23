#!/usr/bin/env python3
"""TEST I — Phase 4: FBI NIBRS microdata (2024).

Uses the full incident-level NIBRS state-year extracts downloaded from the
FBI Crime Data Explorer (key pattern: /LATEST/s3/signedurl?key=nibrs/incident/
{year}/{ST}-{year}.zip), plus national NIBRS pivot tables (Tables 3/7/11/16).

TEST I1  Race mixing of victim-offender pairs vs fixed-margin (independence)
         expectation — homophily of the encounter network, not propensity.
TEST I2  Victim residency decomposition (resident_status_code): share of a
         jurisdiction's violent victims who are NONresidents — direct
         measurement of inward-visitor contamination of the per-capita
         denominator.
TEST I3  Stranger-vs-known relationship structure per offense group.

Stdlib-only. Run from repo root:
    python scripts/run_nibrs.py
Data lives in data/fbi/{TX,IL}-2024/ (not committed; re-downloadable via
the CDE 'Crime Incident-Based Data by State' download page).
"""
import csv, json, os
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBI = os.path.join(ROOT, 'data', 'fbi')

# Offense mappings corrected per external review 2026-12-23 (FBI NIBRS manual):
# 09A murder/nonnegligent manslaughter; 09B negligent manslaughter EXCLUDED from
# primary homicide; 220 = Burglary/Breaking-or-Entering (was wrongly in
# agg_assault); 23C = Shoplifting (theft, NOT burglary); 11D criminal sexual
# contact added to SEX; 360 failure-to-register excluded from SEX.
HOMICIDE = {'09A'}
NEGL_MANSLAUGHTER = {'09B'}
AGG_ASSAULT = {'13A'}
SIMPLE_ASSAULT = {'13B'}
ROBBERY = {'120'}
SEX = {'11A', '11B', '11C', '11D'}
BURGLARY = {'220'}
LARCENY_SHOP = {'23C'}
CITY_AGENCY = {'TX': '19756', 'IL': '5684'}  # Austin PD, Chicago PD
CITY_NAME = {'TX': 'Austin PD', 'IL': 'Chicago PD'}
RACE = {'10': 'W', '20': 'B'}  # NIBRS 2024 two-digit codes
RESMAP = {'R': 'R', 'N': 'N', 'U': 'U', '': 'U'}
STRANGER_REL = {'24'}  # 24 = 'Victim Was Stranger'; 18 = relationship unknown

def offense_group(code):
    if code in HOMICIDE: return 'homicide'
    if code in AGG_ASSAULT: return 'agg_assault'
    if code in SIMPLE_ASSAULT: return 'simple_assault'
    if code in ROBBERY: return 'robbery'
    if code in SEX: return 'sex_offense'
    if code in BURGLARY: return 'burglary'
    if code in LARCENY_SHOP: return 'larceny_shoplifting'
    return None

def load_state(st):
    d = os.path.join(FBI, f'{st}-2024')
    offense_code = {}
    with open(os.path.join(d, 'NIBRS_OFFENSE.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            offense_code[r['offense_id']] = r['offense_code']
    with open(os.path.join(d, 'NIBRS_incident.csv'), newline='', encoding='utf-8') as f:
        inc_agency = {r['incident_id']: r['agency_id'] for r in csv.DictReader(f)}
    # victim_id -> (race, resident_status, agency_id)
    vict = {}
    with open(os.path.join(d, 'NIBRS_VICTIM.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            vict[r['victim_id']] = ((r['race_id'] or '0').strip(),
                                    (r['resident_status_code'] or 'U').strip(),
                                    inc_agency.get(r['incident_id'], ''))
    offd = {}
    with open(os.path.join(d, 'NIBRS_OFFENDER.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            offd[r['offender_id']] = (r['race_id'] or '0').strip()
    vgrp = defaultdict(set)
    with open(os.path.join(d, 'NIBRS_VICTIM_OFFENSE.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            g = offense_group(offense_code.get(r['offense_id'], ''))
            if g:
                vgrp[r['victim_id']].add(g)
    rel = defaultdict(list)
    with open(os.path.join(d, 'NIBRS_VICTIM_OFFENDER_REL.csv'), newline='', encoding='utf-8') as f:
        for r in csv.DictReader(f):
            rel[r['victim_id']].append((r['offender_id'], r['relationship_id']))
    return vict, offd, vgrp, rel

def scope_victims(vict, vgrp, agency):
    return {vid: g for vid, g in vgrp.items() if vict.get(vid, ('0', 'U', ''))[2] == agency}

def test_i2(vict, vgrp):
    """Resident decomposition. resident_status_code: 1 resident, 2 nonresident,
    3 outside US, 9 unknown."""
    acc = defaultdict(Counter)
    for vid, groups in vgrp.items():
        _, res, _ = vict.get(vid, ('0', 'U', ''))
        for g in groups:
            acc[g][RESMAP.get(res, 'U')] += 1
    out = {}
    for g, c in sorted(acc.items()):
        known = c['R'] + c['N'] + c['O']
        tot = sum(c.values())
        out[g] = {'total': tot, 'resident': c['R'], 'nonresident': c['N'],
                  'outside_us': c['O'], 'unknown': c['U'],
                  # complete-case pct (NOT a bound):
                  'pct_nonresident_of_known': round(100.0 * (c['N'] + c['O']) / max(1, known), 2),
                  # assumption-free bounds over ALL victims (unknowns at each extreme):
                  'lb_pct_nonres': round(100.0 * (c['N'] + c['O']) / max(1, tot), 2),
                  'ub_pct_nonres': round(100.0 * (c['N'] + c['O'] + c['U']) / max(1, tot), 2)}
    return out

def test_i1(vict, offd, vgrp, rel):
    """Pair-level race mixing vs fixed-margin (independence) expectation."""
    pairs = defaultdict(list)
    for vid, offs in rel.items():
        vr, _, _ = vict.get(vid, ('0', 'U', ''))
        if vr not in RACE:
            continue
        gs = vgrp.get(vid)
        if not gs:
            continue
        for oid, _rel in offs:
            orace = offd.get(oid, '0')
            if orace not in RACE:
                continue
            for g in gs:
                if g in ('homicide', 'agg_assault', 'simple_assault', 'robbery'):
                    pairs[g].append((RACE[vr], RACE[orace]))
    out = {}
    for g, pl in sorted(pairs.items()):
        n = len(pl)
        if n < 50:
            continue
        obs = Counter(pl)
        vW = sum(1 for a, b in pl if a == 'W'); vB = n - vW
        oW = sum(1 for a, b in pl if b == 'W'); oB = n - oW
        exp = {('W', 'W'): vW * oW / n, ('W', 'B'): vW * oB / n,
               ('B', 'W'): vB * oW / n, ('B', 'B'): vB * oB / n}
        out[g] = {'n_pairs': n,
                  'observed': {a + b: obs.get((a, b), 0) for a in 'WB' for b in 'WB'},
                  'expected_indep': {a + b: round(exp[(a, b)], 1) for a in 'WB' for b in 'WB'},
                  'oe_ratio': {a + b: round(obs.get((a, b), 0) / exp[(a, b)], 2)
                               for a in 'WB' for b in 'WB'}}
    return out

def test_i3(vict, vgrp, rel):
    """Stranger vs known, per offense group (victim's highest-severity group)."""
    acc = defaultdict(Counter)
    for vid, offs in rel.items():
        gs = vgrp.get(vid)
        if not gs:
            continue
        g = ('homicide' if 'homicide' in gs else 'agg_assault' if 'agg_assault' in gs else
             'robbery' if 'robbery' in gs else 'simple_assault' if 'simple_assault' in gs else None)
        if g is None:
            continue
        for oid, relid in offs:
            acc[g]['stranger' if relid in STRANGER_REL else
                   ('unknown_rel' if relid == '18' else 'known')] += 1
    out = {}
    for g, c in sorted(acc.items()):
        tot = sum(c.values())
        known = tot - c['stranger'] - c['unknown_rel']
        out[g] = {'pairs': tot, 'stranger_pct': round(100.0 * c['stranger'] / tot, 1),
                  'known_pct_of_known_rel': round(100.0 * known / max(1, tot - c['unknown_rel']), 1),
                  'known_pct_all': round(100.0 * known / tot, 1),
                  'unknown_pct_all': round(100.0 * c['unknown_rel'] / tot, 1)}
    return out

def main():
    res = {}
    for st in ('TX', 'IL'):
        vict, offd, vgrp, rel = load_state(st)
        city = CITY_AGENCY[st]
        vgrp_c = scope_victims(vict, vgrp, city)
        rel_c = {vid: o for vid, o in rel.items() if vid in vgrp_c}
        res[st] = {
            'city': CITY_NAME[st],
            'I2_statewide': test_i2(vict, vgrp),
            'I1_statewide': test_i1(vict, offd, vgrp, rel),
            'I3_statewide': test_i3(vict, vgrp, rel),
            'I2_city': test_i2(vict, vgrp_c),
            'I1_city': test_i1(vict, offd, vgrp_c, rel_c),
            'I3_city': test_i3(vict, vgrp_c, rel_c),
        }
        print(f'== {st} ({CITY_NAME[st]}) ==')
        print(json.dumps(res[st], indent=1))
    with open(os.path.join(FBI, 'test_I_results.json'), 'w') as f:
        json.dump(res, f, indent=1)

if __name__ == '__main__':
    main()
