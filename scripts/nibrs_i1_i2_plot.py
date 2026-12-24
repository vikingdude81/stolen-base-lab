"""TEST I1 (victim x offender O/E) and I2 (victim residency bounds) figures.
Source data: data/fbi/test_I_results.json (run_nibrs.py, erratum-corrected mappings)."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(R, 'data', 'fbi', 'test_I_results.json')))
PAIRS = ['WW', 'WB', 'BW', 'BB']
COLS = {'WW': '#4472c4', 'WB': '#8fbc8f', 'BW': '#daa520', 'BB': '#b22222'}

# ---- I1: O/E of victim-offender race pairs vs fixed-margin independence ----
cells = [('TX state', 'TX', 'I1_statewide'), ('Austin PD', 'TX', 'I1_city'),
         ('IL state', 'IL', 'I1_statewide'), ('Chicago PD', 'IL', 'I1_city')]
grps = ['homicide', 'robbery', 'agg_assault', 'simple_assault']
fig, axes = plt.subplots(1, 4, figsize=(17, 4.6), sharey=True)
for ax, (lab, st, lvl) in zip(axes, cells):
    w = 0.2
    for i, g in enumerate(grps):
        cell = d[st][lvl].get(g)
        if not cell:
            continue
        for j, p in enumerate(PAIRS):
            v = cell['oe_ratio'].get(p)
            if v is not None:
                ax.bar(i + (j - 1.5) * w, v, w * 0.92, color=COLS[p],
                       label=p if ax is axes[0] else None)
    ax.axhline(1.0, color='k', lw=0.8, ls='--')
    ax.set_xticks(range(len(grps)))
    ax.set_xticklabels([g.replace('_', '\n') for g in grps], fontsize=8)
    ax.set_title(f"{d[st]['city'] if 'city' in lab else ''}{lab}".strip(), fontsize=10)
    ax.grid(alpha=0.2, axis='y')
axes[0].set_ylabel('O/E vs fixed-margin independence')
axes[0].legend(fontsize=8, ncol=2, title='victim-offender')
fig.suptitle('TEST I1 — victim x offender race pairs (W/B), NIBRS 2024: within-group pairs exceed expectation, cross-group fall far below '
             '(encounter-network adjacency, not motive claim)', fontsize=10)
fig.text(0.99, 0.01, 'Source: stolen-base-lab (github.com/vikingdude81/stolen-base-lab) - Alex Bone / @cryptus_radarus. FBI CDE NIBRS 2024 microdata.',
         ha='right', fontsize=7, color='#555')
plt.tight_layout(rect=[0, 0.03, 1, 0.93])
out = os.path.join(R, 'figures', 'nibrs_pair_oe.png')
fig.savefig(out, dpi=150); print(out)

# ---- I2: nonresident victim share with assumption-free bounds ----
rows = []
for st in ('TX', 'IL'):
    for lvl, lab in (('I2_statewide', d[st]['city'] + ' state'), ('I2_city', d[st]['city'] + ' city PD')):
        for g in ('homicide', 'robbery'):
            c = d[st][lvl].get(g)
            if c:
                rows.append((f"{lab} {g.replace('_',' ')}", c['pct_nonresident_of_known'],
                             c['lb_pct_nonres'], c['ub_pct_nonres'], c['total']))
rows = rows[::-1]
fig, ax = plt.subplots(figsize=(9.5, 5.2))
ypos = np.arange(len(rows))
for i, (lab, pct, lb, ub, n) in enumerate(rows):
    ax.plot([lb, ub], [i, i], color='#888', lw=2)
    ax.plot([lb, lb], [i - .18, i + .18], color='#888', lw=2)
    ax.plot([ub, ub], [i - .18, i + .18], color='#888', lw=2)
    ax.scatter(pct, i, color='tab:red', zorder=3, s=45)
    ax.text(ub + 1, i, f'n={n}  blank={100-0:.0f}'.replace('  blank=100', ''), fontsize=7, color='#555', va='center')
ax.axvline(0, color='k', lw=0.6)
ax.set_yticks(ypos)
ax.set_yticklabels([r[0] for r in rows], fontsize=9)
ax.set_xlabel('% of victims nonresident of reporting jurisdiction')
ax.set_title('TEST I2 — denominator leak, recorded-coded: red dot = % of victims with KNOWN residency;\n'
             'gray bar = assumption-free bounds (all blanks counted resident .. all blanks counted nonresident). '
             'Residency field is optional; blank 37-75%.', fontsize=10)
ax.grid(alpha=0.25, axis='x')
fig.text(0.99, 0.01, 'Source: stolen-base-lab (github.com/vikingdude81/stolen-base-lab) - Alex Bone / @cryptus_radarus. FBI CDE NIBRS 2024 microdata.',
         ha='right', fontsize=7, color='#555')
plt.tight_layout(rect=[0, 0.03, 1, 0.90])
out = os.path.join(R, 'figures', 'nibrs_residency_bounds.png')
fig.savefig(out, dpi=150); print(out)
