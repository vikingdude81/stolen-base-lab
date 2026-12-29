#!/usr/bin/env python3
"""Crime x race composition map with exact chance baselines (stolen-base-lab).

For each state x offense category: Black share of victim records and of
offender records (known race, White/Black only), the skew vs the Black
population share, and the EXACT two-sided binomial p-value under the null
that every record's race is drawn independently from the population
composition. That binomial is the analytic limit of permuting race labels
across records from the population base, so 'chance with permutation' is
answered exactly, not by sampling.

Stdlib + scipy.stats.binomtest. Cached census in data/census/.
"""
import csv, json, os, sys
from scipy.stats import binomtest

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FBI = os.path.join(BASE, 'data', 'fbi')

STATES = {'TX': ('48', 'TX'), 'IL': ('17', 'IL')}

CATS = [
    ('homicide',        lambda c: c == '09A'),
    ('sex_offense',     lambda c: c.startswith('10')),
    ('violent_destr',   lambda c: c.startswith('11')),
    ('robbery',         lambda c: c.startswith('12')),
    ('agg_assault',     lambda c: c == '13A'),
    ('simple_assault',  lambda c: c == '13B'),
    ('burglary',        lambda c: c == '23A'),
    ('larceny_theft',   lambda c: c.startswith('23') and c not in ('23A',)),
    ('motor_theft',     lambda c: c.startswith('24')),
    ('weapons',         lambda c: c.startswith('26')),
    ('narcotics',       lambda c: c.startswith('35')),
    ('prostitution',    lambda c: c.startswith('32')),
    ('DUI',             lambda c: c.startswith('36') and c != '360'),
]


def pop_share(st):
    j = json.load(open(os.path.join(BASE, 'data', 'census', f'{st}_B03002_latest.json'), encoding='utf-8'))
    est = list(j['data'].values())[0]['B03002']['estimate']
    w = est['B03002003'] + est['B03002013']
    b = est['B03002004'] + est['B03002014']
    return b / (b + w)


def load(st):
    d = os.path.join(FBI, f'{st}-2024')
    inc_cats = {}
    for r in csv.DictReader(open(os.path.join(d, 'NIBRS_OFFENSE.csv'), encoding='utf-8-sig')):
        c = r['offense_code']
        for name, f in CATS:
            if f(c):
                inc_cats.setdefault(r['incident_id'], set()).add(name)
    vic = {}
    for r in csv.DictReader(open(os.path.join(d, 'NIBRS_VICTIM.csv'), encoding='utf-8-sig')):
        if r['race_id'] in ('10', '20'):
            vic.setdefault(r['incident_id'], []).append(1 if r['race_id'] == '20' else 0)
    off = {}
    for r in csv.DictReader(open(os.path.join(d, 'NIBRS_OFFENDER.csv'), encoding='utf-8-sig')):
        if r['race_id'] in ('10', '20'):
            off.setdefault(r['incident_id'], []).append(1 if r['race_id'] == '20' else 0)
    return inc_cats, vic, off


def main():
    out = {}
    for st in STATES:
        p0 = pop_share(st)
        inc_cats, vic, off = load(st)
        # category -> victim labels, offender labels
        vlab = {n: [] for n, _ in CATS}
        olab = {n: [] for n, _ in CATS}
        for inc, cats in inc_cats.items():
            v = vic.get(inc, []); o = off.get(inc, [])
            for n in cats:
                vlab[n].extend(v); olab[n].extend(o)
        rows = {}
        print(f'\n== {st} == population Black share {p0:.4f}')
        print(f"{'category':16s} | {'VICT n / B% / skew / p':34s} | OFF n / B% / skew / p")
        for name, _ in CATS:
            row = {}
            cells = []
            for kind, labs in (('vict', vlab[name]), ('off', olab[name])):
                n = len(labs); b = sum(labs)
                if n == 0:
                    row[kind] = None; cells.append(' ' * 30); continue
                share = b / n
                skew = share / p0
                p = binomtest(b, n, p0).pvalue
                pfmt = ('%.2g' % p) if p > 0 else '<1e-300'
                row[kind] = {'n': n, 'b': b, 'share': round(share, 4), 'skew': round(skew, 2), 'p': pfmt}
                cells.append(f'n={n:7d} B {100*share:5.1f}% skew {skew:5.2f} p {pfmt:<9s}')
            print(f'{name:16s} | {cells[0]:34s} | {cells[1]}')
            rows[name] = row
        out[st] = {'pop_share_black': round(p0, 4), 'categories': rows}
    jp = os.path.join(FBI, 'crime_race_map_results.json')
    json.dump(out, open(jp, 'w', encoding='utf-8'), indent=2)
    print('\nwrote', jp)


if __name__ == '__main__':
    main()
