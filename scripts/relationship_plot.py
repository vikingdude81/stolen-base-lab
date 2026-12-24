"""relationship_plot.py — figure 3: racial & relationship structure of crime (NIBRS 2024).

Panel A: involvement shares vs local population shares (Austin, Chicago).
Panel B: cross-race victim-offender pair O/E vs random mixing (1.0 line).
Panel C: known vs stranger relationship structure (TX statewide).
Run: E:/lpf_pipeline/.venv/Scripts/python.exe scripts/relationship_plot.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
i4 = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I4_results.json')))
i13 = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I_results.json')))

fig, axes = plt.subplots(1, 3, figsize=(16, 6.2))

# ---- A: involvement vs population shares
ax = axes[0]
groups = [('Austin homicide', 'Austin_homicide'), ('Austin robbery', 'Austin_robbery'),
          ('Chicago homicide', 'Chicago_homicide'), ('Chicago robbery', 'Chicago_robbery')]
x = 0; tickpos = []; ticklab = []
for gname, key in groups:
    r = i4[key]
    offB = r['off_share']['B'] * 100
    victB = r['vict_share']['B'] * 100
    ax.bar(x+0, r['pop_B_share']*100, 0.55, color='#9aa5b1', label='Black pop. share' if x==0 else None)
    ax.bar(x+0.6, victB, 0.55, color='#2e86c1', label='Black victims' if x==0 else None)
    ax.bar(x+1.2, offB, 0.55, color='#c0392b', label='Black offenders (known)' if x==0 else None)
    n = r['off_n_known_unique']
    skew = r['off_share']['B']/r['pop_B_share']
    ax.text(x+1.2, offB+1.5, f'x{skew:.1f}', ha='center', fontsize=9, weight='bold')
    tickpos.append(x+0.6); ticklab.append(gname); x += 2.2
ax.set_xticks(tickpos); ax.set_xticklabels(ticklab, fontsize=9)
ax.set_ylabel('% Black (of known-race cases)')
ax.set_title('A. Involvement vs the local population\nskew ratio = offender share / population share (over Black share)', fontsize=10, weight='bold')
ax.legend(fontsize=8, loc='upper left')

# ---- B: cross-race O/E
ax = axes[1]
labels = ['Austin\nhomicide', 'Austin\nagg. assault', 'Austin\nrobbery',
          'Chicago\nhomicide', 'Chicago\nagg. assault', 'Chicago\nrobbery']
keys = ['Austin_homicide','Austin_agg_assault','Austin_robbery','Chicago_homicide','Chicago_agg_assault','Chicago_robbery']
oe = [i4[k]['O_E_cross_WB'] for k in keys]
cols = ['#2e86c1' if v <= 1 else '#c0392b' for v in oe]
ax.bar(range(6), oe, color=cols)
ax.axhline(1.0, ls='--', c='k', lw=1.2)
ax.text(5.3, 1.15, 'random mixing', fontsize=8.5, ha='right')
for i, v in enumerate(oe):
    ax.text(i, v+0.08, f'{v:.2f}', ha='center', fontsize=9)
ax.set_xticks(range(6)); ax.set_xticklabels(labels, fontsize=8.5)
ax.set_ylabel('observed / expected\ncross-race victim-offender pairs')
ax.set_title('B. Who meets whom across race lines\n<1 = expressive violence stays in-network; >1 = predatory crime crosses', fontsize=10, weight='bold')

# ---- C: relationship structure (TX statewide I3)
ax = axes[2]
i3 = i13['TX']['I3_statewide']
order = ['simple_assault', 'homicide', 'agg_assault', 'robbery']
names = ['Simple assault', 'Homicide', 'Agg. assault', 'Robbery']
known = [i3[k]['known_pct_all'] for k in order]
strang = [i3[k]['stranger_pct'] for k in order]
unknown = [i3[k]['unknown_pct_all'] for k in order]
ax.barh(range(4), known, color='#2e86c1', height=0.6, label='known relationship (acquaintance/family)')
ax.barh(range(4), strang, left=known, color='#c0392b', height=0.6, label='stranger / casual')
ax.barh(range(4), unknown, left=[a+b for a, b in zip(known, strang)], color='#b9bfc7', height=0.6, label='relationship unknown')
for i, v in enumerate(known):
    ax.text(v/2, i, f'{v:.0f}%', va='center', ha='center', color='w', fontsize=9, weight='bold')
    ax.text(v+strang[i]/2, i, f'{strang[i]:.0f}%', va='center', ha='center', color='w', fontsize=9, weight='bold')
ax.set_yticks(range(4)); ax.set_yticklabels(names, fontsize=9); ax.invert_yaxis()
ax.set_xlabel('% of all victim-offender pairs (TX statewide, NIBRS 2024; gray = relationship not recorded)')
ax.set_title('C. Relationship structure\nhomicide skews known-network; robbery is stranger-space', fontsize=10, weight='bold')
ax.legend(fontsize=8, loc='lower right')

fig.suptitle('The relationship structure of crime — FBI NIBRS 2024 microdata (TX & IL)', fontsize=13, weight='bold', y=0.99)
fig.text(0.99, 0.01, 'Source: stolen-base-lab (github.com/vikingdude81/stolen-base-lab) - Alex Bone / @cryptus_radarus. FBI CDE NIBRS 2024 + ACS 2023.',
         ha='right', fontsize=7, color='#555')
fig.tight_layout(rect=[0,0.02,1,0.955])
out = os.path.join(ROOT, 'figures', 'relationship_structure.png')
fig.savefig(out, dpi=150); print(out)
