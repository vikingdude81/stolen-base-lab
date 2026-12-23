"""shares_plot.py — population share vs crime-involvement share, ALL NIBRS races.

One panel per city x offense. x = residential population share (ACS 2023, B02001,
single-race base matching NIBRS codes), y = victim / offender share of known-race
cases. Diagonal = parity (share = population). Points with n<10 drawn hollow.
Run: E:/lpf_pipeline/.venv/Scripts/python.exe scripts/shares_plot.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
i4 = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I4_results.json')))
RACES = ['W', 'B', 'A', 'I', 'H']
LBL = {'W': 'W', 'B': 'B', 'A': 'A', 'I': 'IA', 'H': 'HP'}

fig, axes = plt.subplots(4, 3, figsize=(14, 17))
for row, (ckey, city) in enumerate([('Austin', 'Austin'), ('Chicago', 'Chicago'),
                                    ('LA', 'Los Angeles'), ('LB', 'Long Beach')]):
    for col, grp in enumerate(['homicide', 'robbery', 'agg_assault']):
        r = i4[f'{ckey}_{grp}']
        ax = axes[row][col]
        mx = max([100*r['pop_share'][k] for k in RACES] +
                 [100*r['vict_share'][k] for k in RACES] +
                 [100*(r['off_share'][k] or 0) for k in RACES]) * 1.25
        ax.plot([0, mx], [0, mx], ls='--', c='k', lw=1)
        for k in RACES:
            p = 100*r['pop_share'][k]
            for share_key, n_key, color, dy in (('vict_share', 'vict_n', '#2e86c1', 0),
                                                ('off_share', 'off_n', '#c0392b', 0)):
                s = r[share_key][k]
                if s is None: continue
                n = r[n_key][k]
                ax.scatter(p, 100*s, s=70, color=color, marker='o' if n >= 10 else 'o',
                           facecolors='none' if n < 10 else color, edgecolors=color, zorder=3)
                if (p > 0.5 or 100*s > 0.5) and n >= 10:
                    ax.annotate(LBL[k], (p, 100*s), textcoords='offset points',
                                xytext=(5, 4 if dy == 0 else -10), fontsize=8.5, color=color, weight='bold')
        ax.set_xlim(0, mx); ax.set_ylim(0, mx)
        ax.set_xlabel('population share %')
        if col == 0: ax.set_ylabel('involvement share %')
        ax.set_title(f'{city} — {grp}', fontsize=10, weight='bold')
fig.suptitle('Population share vs crime-involvement share, all NIBRS races (2024; known-race cases; '
             'solid n≥10, hollow n<10)\nblue = victims, red = offenders (known), dashed = parity with residential population',
             fontsize=12, weight='bold')
fig.tight_layout(rect=[0, 0, 1, 0.93])
out = os.path.join(ROOT, 'figures', 'shares_vs_population.png')
fig.savefig(out, dpi=150); print(out)
