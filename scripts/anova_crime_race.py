#!/usr/bin/env python3
"""ANOVA across the crime x race map (stolen-base-lab).

Questions:
  (1) Does the racial composition of the record differ ACROSS offense
      categories? One-way ANOVA on the Black indicator (1=Black, 0=White)
      within known-race records, per state, victim and offender sides
      separately. Classical F + Welch ANOVA + Kruskal-Wallis + eta^2.
  (2) Does the victim/offender composition GAP depend on the category?
      Two-way model Black ~ category * role fitted by OLS with
      INCIDENT-clustered robust SEs (record-level observations are
      clustered within incidents; the clustering is what the naive
      ANOVA F would understate). The category x role interaction term is
      the formal version of 'contact-crime skews inflate, homicide
      does not'.

Unit-of-analysis honesty: the clustered OLS and the role-swap
permutation test (permutation_skew_test.py) are the load-bearing
inference; the record-level one-way F's are descriptive effect-size
statements (eta^2), not independent-sample tests.

Sampling cap for the two-way: 40,000 incidents per state (seeded).
"""
import os, sys, json, random
import numpy as np
from scipy.stats import f_oneway, kruskal, mannwhitneyu

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crime_race_map import CATS, pop_share, load  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, 'data', 'fbi', 'anova_crime_race_results.json')

try:
    from scipy.stats import welch_anova
    HAVE_WELCH = True
except ImportError:
    HAVE_WELCH = False


def one_way(groups, labels):
    """groups: list of arrays of 0/1 per category."""
    keep = [(l, g) for l, g in zip(labels, groups) if len(g) >= 30]
    arrays = [g for _, g in keep]
    res = {}
    f, p = f_oneway(*arrays)
    allv = np.concatenate(arrays)
    gm = allv.mean()
    ssb = sum(len(g) * (g.mean() - gm) ** 2 for g in arrays)
    ssw = sum(((g - g.mean()) ** 2).sum() for g in arrays)
    res['f'] = float(f); res['p'] = float(p)
    res['eta2'] = float(ssb / (ssb + ssw))
    res['categories'] = [l for l, _ in keep]
    if HAVE_WELCH:
        try:
            fw, pw = welch_anova(*arrays)
            res['welch_f'] = float(fw); res['welch_p'] = float(pw)
        except Exception:
            pass
    hk, pk = kruskal(*arrays)
    res['kruskal_h'] = float(hk); res['kruskal_p'] = float(pk)
    return res


def main():
    rng = random.Random(20261231)
    out = {}
    for st in ('TX', 'IL'):
        p0 = pop_share(st)
        inc_cats, vic, off = load(st)
        print(f'\n== {st} == pop Black share {p0:.4f}')
        res = {}

        # one-way per side
        for side, table in (('victim', vic), ('offender', off)):
            groups, labels = [], []
            for name, f in CATS:
                labs = []
                for inc, cats in inc_cats.items():
                    if name in cats:
                        labs.extend(table.get(inc, []))
                if labs:
                    groups.append(np.array(labs, dtype=float)); labels.append(name)
            r = one_way(groups, labels)
            res[f'oneway_{side}'] = r
            print(f"[one-way ANOVA, {side}] F={r['f']:.1f} p={r['p']:.3g} "
                  f"eta^2={r['eta2']:.4f}" + (f" welch_p={r.get('welch_p', float('nan')):.3g}" if 'welch_p' in r else '') +
                  f" kruskal_p={r['kruskal_p']:.3g}  ({len(r['categories'])} categories)")

        # two-way clustered OLS on sampled incidents
        incs = list(inc_cats.items())
        rng.shuffle(incs)
        incs = incs[:150000]
        cat, role, y, inc_id = [], [], [], []
        for k, (inc, cats) in enumerate(incs):
            for name in cats:
                for side, table in (('victim', vic.get(inc, [])), ('offender', off.get(inc, []))):
                    for lab in table:
                        cat.append(name); role.append(side); y.append(float(lab)); inc_id.append(k)
        if len(y) > 5000:
            import pandas as pd
            import statsmodels.formula.api as smf
            df = pd.DataFrame({'y': y, 'cat': cat, 'role': role, 'inc': inc_id})
            m = smf.ols('y ~ C(cat) * C(role)', data=df).fit(
                cov_type='cluster', cov_kwds={'groups': df['inc']})
            wt = m.wald_test_terms(skip_single=False)
            tab = wt.table
            print('[two-way clustered OLS] term tests (cluster-robust):')
            for term in ('C(cat)', 'C(role)', 'C(cat):C(role)'):
                idx = [i for i in tab.index if str(i).strip() == term]
                if idx:
                    row = tab.loc[idx[0]]
                    print(f"  {term:20s} F={float(row['statistic']):.2f} p={float(row['pvalue']):.3g}")
                    res['twoway_' + term] = {'F': float(row['statistic']), 'p': float(row['pvalue'])}
            # which categories show the biggest offender-minus-victim gap, with cluster-robust CIs
            res['twoway_gap'] = {}
            for name, _ in CATS:
                sub = df[(df['cat'] == name)]
                if sub['role'].nunique() < 2 or len(sub) < 200:
                    continue
                mm = smf.ols('y ~ C(role)', data=sub).fit(cov_type='cluster', cov_kwds={'groups': sub['inc']})
                # alphabetical treatment coding makes 'offender' the reference: coef is victim-minus-offender
                key = [k for k in mm.params.index if 'T.victim' in k]
                if key:
                    ci = mm.conf_int().loc[key[0]]
                    res['twoway_gap'][name] = {'gap_pp': round(-100 * float(mm.params[key[0]]), 1),
                                               'ci_pp': [round(-100 * float(ci[1]), 1), round(-100 * float(ci[0]), 1)],
                                               'p': float(mm.pvalues[key[0]])}
            for name, g in sorted(res['twoway_gap'].items(), key=lambda kv: -kv[1]['gap_pp']):
                star = '*' if g['p'] < 0.05 else ' '
                print(f"  gap off-vict {name:16s} {g['gap_pp']:+5.1f}pp CI{g['ci_pp']} p={g['p']:.3g} {star}")
        out[st] = res
    json.dump(out, open(OUT, 'w', encoding='utf-8'), indent=2)
    print('\nwrote', OUT)


if __name__ == '__main__':
    main()
