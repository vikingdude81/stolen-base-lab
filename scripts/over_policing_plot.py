"""over_policing_plot.py — figure for TEST-I5 (Long Beach RIPA stop monitor).

Panel 1: stop-share vs resident-population-share, skew annotated.
Panel 2: search-rate vs hit-rate-per-search (yield parity test).
Uses E:/lpf_pipeline/.venv python.
"""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I5_results.json')))
rows = [r for r in res['rows'] if r['stops'] >= 100 and r['race'] != 'Middle Eastern or South Asian']  # ME/SA pop proxy unstable

COL = {'Hispanic/Latine': '#8c564b', 'Black/African American': '#1f77b4',
       'White': '#999999', 'Asian': '#2ca02c', 'Two or More Races': '#d62728',
       'Middle Eastern or South Asian': '#ff7f0e'}

fig, ax = plt.subplots(1, 2, figsize=(13, 5.5))

# panel 1: paired bars
labels = [r['race'].replace('/African American', '').replace('Two or More Races', 'Two+') for r in rows]
x = range(len(rows))
ax[0].bar([i - 0.2 for i in x], [r['pop_share'] for r in rows], width=0.38,
          color=[COL.get(r['race'], '#bbbbbb') for r in rows], alpha=0.45, label='resident pop share (ACS 2023)')
ax[0].bar([i + 0.2 for i in x], [r['stop_share'] for r in rows], width=0.38,
          color=[COL.get(r['race'], '#bbbbbb') for r in rows], label='2024 stop share (RIPA)')
for i, r in enumerate(rows):
    ax[0].text(i, max(r['pop_share'], r['stop_share']) + 1.2, '%.2fx' % r['skew'],
               ha='center', fontsize=10, fontweight='bold')
ax[0].set_xticks(list(x)); ax[0].set_xticklabels(labels, fontsize=9)
ax[0].set_ylabel('% of total'); ax[0].legend(fontsize=8)
ax[0].set_title('Long Beach 2024: stops vs resident population\n(skew = stop share / pop share)')
ax[0].set_ylim(0, 50)

# panel 2: search rate vs hit per search
for r in rows:
    ax[1].scatter(r['search_rate'], r['hit_per_search'],
                  s=r['stops'] / 8, color=COL.get(r['race'], '#888888'), alpha=0.8,
                  edgecolor='k', linewidth=0.5)
    ax[1].annotate('%s (n=%d)' % (r['race'].replace('/African American', ''), r['stops']),
                   (r['search_rate'], r['hit_per_search']), fontsize=8,
                   xytext=(4, 4), textcoords='offset points')
ax[1].axhline(sum(r2['hit_per_search'] * r2['stops'] for r2 in rows) / sum(r2['stops'] for r2 in rows),
              ls='--', color='k', lw=0.8)
ax[1].set_xlabel('search rate (% of stops searched)')
ax[1].set_ylabel('hit rate per search (% recovered contraband)')
ax[1].set_title('Over-policing yield test: searches vs hit rate\n(bubble = stop count; dashed = weighted mean)')
fig.suptitle('Over-policing monitor — Long Beach RIPA 2024 (8,286 stops)', fontsize=12, y=1.02)
fig.tight_layout()
out = os.path.join(ROOT, 'figures', 'over_policing_lb.png')
fig.savefig(out, dpi=130, bbox_inches='tight')
print('wrote', out)
