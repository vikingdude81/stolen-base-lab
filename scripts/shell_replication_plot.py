"""Shell replication figure: within income/density shells, crime-vs-presence slope stays ~1.
Source data: data/austin_bg_shells.json (fix_review.py corrected version)."""
import json, math, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = json.load(open(os.path.join(R, 'data', 'austin_bg_shells.json')))
shells = {}
for r in rows:
    shells.setdefault(r[10], []).append(r)

def slope(rs):
    lx = [math.log(v[6] + 0.5) for v in rs]
    ly = [math.log(v[5] + 0.5) for v in rs]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / sum((a - mx) ** 2 for a in lx)

order = sorted(shells)
fig, ax = plt.subplots(figsize=(8.5, 5))
risk = []
for i, s in enumerate(order):
    rs = shells[s]
    crime = sum(v[3] for v in rs)
    cfs = sum(v[2] for v in rs)
    risk.append(crime / cfs if cfs else 0)
    ax.scatter([v[6] + 0.5 for v in rs], [v[5] + 0.5 for v in rs], s=14, alpha=0.55,
               label=f'{s} (n={len(rs)}, slope {slope(rs):.2f})')
    xs = [min(v[6] for v in rs) + 0.5, max(v[6] for v in rs) + 0.5]
    lx = [math.log(v[6] + 0.5) for v in rs]; ly = [math.log(v[5] + 0.5) for v in rs]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    b = slope(rs); a0 = my - b * mx
    ax.plot(xs, [math.exp(a0 + b * math.log(x)) for x in xs], lw=1.5)
ax.set_xscale('log'); ax.set_yscale('log')
ax.set_xlabel('non-crime service calls per 1,000 residents (presence proxy)')
ax.set_ylabel('crime calls per 1,000 residents')
ax.set_title('Austin 2024 within income/density shells: every shell keeps slope ~1\n'
             f'(risk per presence-hour barely differs: '
             + ' / '.join(f'{s.split()[0]} {r:.3f}' for s, r in zip(order, risk)) + ')', fontsize=10)
ax.legend(fontsize=8, loc='upper left')
ax.grid(alpha=0.25, ls=':')
fig.text(0.99, 0.01, 'Source: stolen-base-lab (github.com/vikingdude81/stolen-base-lab) - Alex Bone / @cryptus_radarus. Austin CAD + ACS 2023.',
         ha='right', fontsize=7, color='#555')
plt.tight_layout(rect=[0, 0.03, 1, 1])
out = os.path.join(R, 'figures', 'shell_replication.png')
fig.savefig(out, dpi=150); print(out)
