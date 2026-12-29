#!/usr/bin/env python3
"""Figure: victim->offender skew inflation per crime category (TX, IL).

Dumbbell: open circle = victim-record skew (Black share / population share),
filled circle = offender-record skew; connecting bar = ANOVA-clustered gap.
Homicide highlighted — the category that survives every control.
Permutation-verified rows marked with a dagger.
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CM = json.load(open(os.path.join(BASE, 'data', 'fbi', 'crime_race_map_results.json'), encoding='utf-8'))
AN = json.load(open(os.path.join(BASE, 'data', 'fbi', 'anova_crime_race_results.json'), encoding='utf-8'))
PM = json.load(open(os.path.join(BASE, 'data', 'fbi', 'permutation_skew_results.json'), encoding='utf-8'))

LABEL = {
    'homicide': 'Homicide', 'robbery': 'Robbery', 'burglary': 'Burglary',
    'larceny_theft': 'Larceny/theft', 'weapons': 'Weapons', 'motor_theft': 'Motor theft',
    'narcotics': 'Narcotics', 'agg_assault': 'Agg. assault', 'simple_assault': 'Simple assault',
    'sex_offense': 'Sex offense', 'violent_destr': 'Violent destr.', 'DUI': 'DUI',
}
NAME2KEY = {v.lower().replace('. ', '').replace(' ', '_').replace('/', '_'): k for k, v in LABEL.items()}
PERM_ROWS = {'homicide', 'robbery', 'agg_assault'}


def draw(ax, st):
    gaps = AN[st]['twoway_gap']
    cats = sorted(gaps, key=lambda c: gaps[c]['gap_pp'])
    y = range(len(cats))
    ax.axvline(1.0, color='#888', lw=0.8, ls=':')
    for i, c in enumerate(cats):
        v = CM[st]['categories'][c]
        vs, os_ = v['vict']['skew'], v['off']['skew']
        g = gaps[c]
        hot = c == 'homicide'
        bar = '#c9a227' if hot else '#4a6a8a'
        ax.plot([vs, os_], [i, i], color=bar, lw=6 if hot else 4, solid_capstyle='round',
                alpha=0.9, zorder=2)
        ax.scatter([vs], [i], s=70 if hot else 45, facecolors='white', edgecolors=bar,
                   linewidths=1.6, zorder=3)
        ax.scatter([os_], [i], s=80 if hot else 55, color=bar, zorder=3)
        tag = f"{g['gap_pp']:+.1f}pp"
        if g['p'] < 1e-3:
            tag += ' p<.001'
        elif g['p'] < 0.05:
            tag += f" p={g['p']:.3f}"
        else:
            tag += f" p={g['p']:.2f} NS"
        if c in PERM_ROWS:
            tag += ' \u2020'
        ax.annotate(tag, (max(vs, os_), i), xytext=(7, 0),
                    textcoords='offset points', va='center', fontsize=8,
                    color='#7a5c00' if hot else '#333',
                    fontweight='bold' if hot else 'normal')
    ax.set_yticks(list(y))
    ax.set_yticklabels([LABEL.get(c, c) + (' \u25c0\u25b6' if c == 'homicide' else '') for c in cats], fontsize=9)
    Fint = AN[st]['twoway_C(cat):C(role)']['F']
    ax.set_title(f'{st}: record composition skew vs {st} Black population share\n'
                 f'category\u00d7role ANOVA interaction F = {Fint:,.0f} (incident-clustered SEs)',
                 fontsize=10)
    ax.set_xlabel('skew = Black share of records \u00f7 Black share of population (\u00d7)')
    ax.set_xlim(0, max(6.2, max(CM[st]['categories'][c]['off']['skew'] for c in cats) + 1.4))
    ax.grid(axis='x', alpha=0.25)
    ax.tick_params(labelsize=8)


fig, axes = plt.subplots(1, 2, figsize=(13.5, 6.4))
draw(axes[0], 'TX')
draw(axes[1], 'IL')
fig.suptitle('What survives every control: victim\u2192offender inflation is contact-dependent; homicide is concordant',
             fontsize=12, y=0.985)
fig.text(0.5, 0.012,
         'open = victim records, filled = offender records | \u2020 = permutation role-swap verified (IL homicide perm p=0.094 \u2014 concordance cannot be rejected; '
         'TX homicide perm p=0.0002) | FBI NIBRS 2024 microdata, incident-clustered SEs | stolen-base-lab WRITEUP_rarity \u00a73b',
         ha='center', fontsize=7.5, color='#555')
out = os.path.join(BASE, 'output', 'figs', 'fig_gap_ladder.png')
os.makedirs(os.path.dirname(out), exist_ok=True)
fig.savefig(out, dpi=150, bbox_inches='tight', facecolor='white')
print('wrote', out)
