"""regime_plot_v2.py — figure 2, corrected 2026-12-23 (supersedes regime_plot.py,
which hardcodes the withdrawn ratio-slope regime split).

Left panel: per-category presence scaling under the quasi-Poisson count model
(parsed live from docs/review_fixes_2026-12-23.txt, TEST-G-FIX) with 95% CI bars.
Right panel: citywide crime-calls-per-service-call ratio by hour (flat).
Run with the lpf venv python (matplotlib):
  E:/lpf_pipeline/.venv/Scripts/python.exe scripts/regime_plot_v2.py
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rows = []
pat = re.compile(r'^\s+(\S.*?)\s+poisson s \+?(-?[\d.]+) \(se ([\d.]+)\)(\*?)\s')
for line in open(os.path.join(ROOT, 'docs', 'review_fixes_2026-12-23.txt'), encoding='utf-8'):
    m = pat.match(line)
    if m:
        name, s, se, star = m.group(1), float(m.group(2)), float(m.group(3)), m.group(4)
        rows.append((name, s, se, star == '*'))
rows.sort(key=lambda r: r[1])

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5), gridspec_kw={'width_ratios': [1.35, 1]})
ax = axes[0]
names = [r[0] for r in rows][::-1]
slopes = [r[1] for r in rows][::-1]
errs = [1.96*r[2] for r in rows][::-1]
cols = ['#c0392b' if not (0.75 <= r[1] <= 1.25) else '#2e86c1' for r in rows][::-1]
ax.barh(range(len(names)), slopes, xerr=errs, color=cols, height=0.72,
        error_kw=dict(lw=1, capsize=3, ecolor='#444'))
ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=8)
ax.axvline(1.0, ls='--', c='k', lw=1)
ax.text(1.03, 1.0, 'slope 1:\nscales one-for-one\nwith bodies present', fontsize=8.5)
ax.set_xlabel('presence-scaling slope, quasi-Poisson count model (95% CI bars)\n'
              '648 Austin census block groups, 2024 CAD — corrected 2026-12-23', fontsize=9)
ax.set_title('Nearly every category — including homicide —\nscales ~1 with presence', fontsize=11, weight='bold')
ax.set_xlim(0, 1.75)

ax2 = axes[1]
ratio = [0.224,0.232,0.245,0.238,0.229,0.201,0.168,0.178,0.169,0.185,0.193,0.190,0.173,0.179,0.175,0.185,0.167,0.170,0.179,0.182,0.197,0.206,0.221,0.225]
ax2.plot(range(24), ratio, marker='o', lw=2, c='#2e86c1')
ax2.axhline(0.193, ls='--', c='gray', lw=1)
ax2.fill_between(range(24), 0.16, 0.25, alpha=0.06)
ax2.set_xticks(range(0,24,3)); ax2.set_xticklabels(['%02d'%h for h in range(0,24,3)])
ax2.set_xlabel('hour of day (citywide, Austin 2024)')
ax2.set_ylabel('crime calls per non-crime service call')
ax2.set_title('Crime risk per encounter is nearly flat\nacross the day (0.17-0.25, 1.3x peak)', fontsize=11, weight='bold')

fig.suptitle('The stolen-base test, corrected: what "high-crime area" actually measures', fontsize=13, weight='bold', y=0.985)
fig.tight_layout(rect=[0,0,1,0.965])
for out in (os.path.join(ROOT, 'category_regimes.png'),
            r'E:/research/stolen-base-prototype/category_regimes.png'):
    fig.savefig(out, dpi=150); print(out)
