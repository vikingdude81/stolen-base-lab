"""cross_city_plot.py — skew-ratio dashboard across 4 cities.

skew = (share of known-race victims / offenders) / (single-race residential share).
1.0 = exact parity with residential population. Top row: victims. Bottom row: offenders.
Only W/B/A drawn (I/H sample sizes too small in most cells). Bars greyed where n<10.
Run: E:/lpf_pipeline/.venv/Scripts/python.exe scripts/cross_city_plot.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
i4 = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I4_results.json')))
CITIES = [('Austin', 'Austin'), ('Chicago', 'Chicago'), ('LA', 'Los Angeles'), ('LB', 'Long Beach')]
RACES = ['W', 'B', 'A']
RLBL = {'W': 'White', 'B': 'Black', 'A': 'Asian'}
CITY_COLORS = ['#2e86c1', '#c0392b', '#27ae60', '#8e44ad']

fig, axes = plt.subplots(2, 3, figsize=(15, 8.5))
xw = 0.19
for col, grp in enumerate(['homicide', 'robbery', 'agg_assault']):
    for row, (skey, nkey, who) in enumerate([('vict_skew', 'vict_n', 'VICTIMS'),
                                             ('off_skew', 'off_n', 'OFFENDERS (known)')]):
        ax = axes[row][col]
        for ci, (ckey, cname) in enumerate(CITIES):
            r = i4[f'{ckey}_{grp}']
            xs = [ri + (ci - 1.5) * xw for ri in range(len(RACES))]
            vals, alphas = [], []
            for k, ri in zip(RACES, range(len(RACES))):
                v = r[skey].get(k)
                vals.append(v if v is not None else 0)
                alphas.append(1.0 if (r[nkey].get(k) or 0) >= 10 else 0.3)
            ax.bar(xs, vals, width=xw*0.92, color=CITY_COLORS[ci], alpha=None)
            for x, v, a in zip(xs, vals, alphas):
                ax.bar([x], [v], width=xw*0.92, color=CITY_COLORS[ci], alpha=a,
                       hatch='' if a == 1.0 else '//')
                if v > 0:
                    ax.annotate(('%.1f' % v) if v >= 0.1 else ('%.2f' % v), (x, v),
                                ha='center', va='bottom', fontsize=7.5,
                                color=CITY_COLORS[ci], weight='bold')
        ax.axhline(1.0, ls='--', c='k', lw=1.2)
        ax.set_xticks(range(len(RACES)))
        ax.set_xticklabels([RLBL[k] for k in RACES])
        ax.set_title(f'{who} — {grp}', fontsize=10.5, weight='bold')
        ax.set_ylim(0, 4.2)
        if col == 0:
            ax.set_ylabel('involvement share ÷ population share')
fig.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in CITY_COLORS],
           labels=[c for _, c in CITIES], loc='lower center', ncol=4, fontsize=10, frameon=False)
fig.suptitle('Race skew vs residential population share, four cities (FBI NIBRS 2024, known-race cases)\n'
             'dashed line = parity (x1.0); faded/hatched bars = n<10; "White" includes most Hispanic/Latino victims '
             '(no NIBRS code)', fontsize=11.5, weight='bold')
fig.tight_layout(rect=[0, 0.05, 1, 0.90])
out = os.path.join(ROOT, 'figures', 'cross_city_skew.png')
fig.savefig(out, dpi=150); print(out)
