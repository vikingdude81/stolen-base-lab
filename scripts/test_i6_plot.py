#!/usr/bin/env python3
"""Figure for TEST-I6: actual vs counterfactual contact-crime numbers."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, 'data', 'fbi', 'test_I6_results.json'), encoding='utf-8'))
rows = {r['race']: r for r in d['main5']}

groups = ['Black', 'White', 'Hispanic/Latine', 'Asian']
metrics = [('stops', 'Stops'), ('arrests', 'Stop-arrests'), ('seized', 'Contraband seizures')]
fig, axes = plt.subplots(1, 3, figsize=(12.5, 4.2))
import numpy as np
x = np.arange(len(groups))
W = 0.26
colors = ['#37474f', '#c62828', '#1565c0']
for ax, (m, title) in zip(axes, metrics):
    actual = [rows[g][m] for g in groups]
    cfa = [rows[g]['cfA_' + m] for g in groups]
    cfb = [rows[g]['cfB_' + m] for g in groups]
    ax.bar(x - W, actual, W, color=colors[0], label='actual 2024')
    ax.bar(x, cfa, W, color=colors[1], label='CF-A: all at White stop rate')
    ax.bar(x + W, cfb, W, color=colors[2], label='CF-B: White at Black rate')
    ax.set_xticks(x); ax.set_xticklabels(groups)
    ax.set_title(title, fontsize=11)
    ax.legend(fontsize=7.5)
fig.suptitle('Long Beach 2024 RIPA stops — counterfactual contact volume '
             '(conditional-on-stop behavior held fixed)', fontsize=11.5)
fig.tight_layout()
out = os.path.join(ROOT, 'figures', 'counterfactual_lb_i6.png')
fig.savefig(out, dpi=140)
print(out)
