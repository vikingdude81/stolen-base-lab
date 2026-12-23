import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

cats = [("Prostitution",0.00),("Homicide",0.06),("Bomb/Explosives",0.07),("Arson",0.10),
("Weapons Violations",0.19),("Fraud/Forgery",0.30),("Viol. PO/Bond",0.31),("Child Abuse/Neglect",0.31),
("Intimidation",0.61),("DUI/DWI",0.69),("Agg. Assault",0.75),("Robbery",0.76),("Drugs",0.81),
("Burglary",0.83),("Shoot/Stab",0.89),("Property Damage",0.89),("Auto Theft",0.91),("Sex Crimes",0.93),
("Simple Assault",1.01),("Theft",1.01)]

fig, axes = plt.subplots(1, 2, figsize=(13, 7.5), gridspec_kw={'width_ratios':[1.35,1]})
ax = axes[0]
names = [c[0] for c in cats][::-1]; slopes = [c[1] for c in cats][::-1]
cols = ['#c0392b' if s < 0.5 else '#2e86c1' for s in slopes]
ax.barh(range(len(names)), slopes, color=cols, height=0.72)
ax.set_yticks(range(len(names))); ax.set_yticklabels(names, fontsize=9)
ax.axvline(1.0, ls='--', c='k', lw=1); ax.axvline(0.0, ls=':', c='k', lw=1)
ax.text(1.02, 0.2, 'slope 1:\nscales with\nbodies present', fontsize=8.5)
ax.text(0.02, 16.3, 'slope 0:\nscales with\nresidents only', fontsize=8.5)
ax.set_xlabel('log-log slope of category count on stolen-base (presence) count,\n648 Austin census block groups, 2024 CAD')
ax.set_title('Every crime category decomposes\nby exposure regime', fontsize=11, weight='bold')
ax.set_xlim(-0.05, 1.15)

ax2 = axes[1]
ratio = [0.224,0.232,0.245,0.238,0.229,0.201,0.168,0.178,0.169,0.185,0.193,0.190,0.173,0.179,0.175,0.185,0.167,0.170,0.179,0.182,0.197,0.206,0.221,0.225]
ax2.plot(range(24), ratio, marker='o', lw=2, c='#2e86c1')
ax2.axhline(0.193, ls='--', c='gray', lw=1)
ax2.fill_between(range(24), 0.16, 0.25, alpha=0.06)
ax2.set_xticks(range(0,24,3)); ax2.set_xticklabels(['%02d'%h for h in range(0,24,3)])
ax2.set_xlabel('hour of day (citywide, Austin 2024)')
ax2.set_ylabel('crime calls per non-crime service call')
ax2.set_title('Crime risk per encounter is nearly flat\nacross the day (0.17-0.25, 1.3x peak)', fontsize=11, weight='bold')

fig.suptitle('The stolen-base test: what "high-crime area" actually measures', fontsize=13, weight='bold', y=0.985)
fig.tight_layout(rect=[0,0,1,0.965])
out = r'E:/research/stolen-base-prototype/category_regimes.png'
fig.savefig(out, dpi=150)
print(out)
