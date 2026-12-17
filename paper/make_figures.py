# Copyright 2026 Michal Planicka
# SPDX-License-Identifier: Apache-2.0
# make_figures.py -- figures 1 and 2 of the paper, from the OPEN fit side only (the out-of-fold estimates in the
# rows file that `apnoea/estimator/run_fit.py real` writes). That file holds a line for each recording and is not in
# this repository. The script stops unless the pooled bias and limits that it computes equal table F1 of the paper.
# Needs matplotlib.
# No record name is read into a figure; the audio polygraphy set is not plotted. Output: two PNG files.
# Usage: python3 -I -B make_figures.py <rows.tsv> <out dir>
import csv, math, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

rows_path, out = sys.argv[1], sys.argv[2]
SETS = [('psga', 'PSG-Audio', '#2a78d6'), ('isl', 'iSLEEPS', '#eb6834'), ('ucd', 'UCD', '#1baf7a')]
ARMS = [('A0', 'Shipped estimate (A0)'), ('A2a', 'Refitted 3 % dip count (A2a)')]
EXPECT = {'A0': (405, -33.74, -76.99, 9.50), 'A2a': (405, -12.55, -41.52, 16.42)}   # table F1, pooled
INK, INK2, MUTED, GRID, AXIS, SURF = '#0b0b0b', '#52514e', '#898781', '#e1e0d9', '#c3c2b7', '#fcfcfb'

def num(v):
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None

data = {a: {s: [] for s, _, _ in SETS} for a, _ in ARMS}
with open(rows_path, encoding='utf-8', newline='') as f:
    for r in csv.DictReader(f, delimiter='\t'):
        if r['set'] not in data['A0']:
            continue
        ref = num(r['ref'])
        for a, _ in ARMS:
            e = num(r['est_' + a])
            if ref is not None and e is not None:
                data[a][r['set']].append((ref, e))

stats = {}
ok = True
for a, _ in ARMS:
    d = [e - x for s in data[a] for x, e in data[a][s]]
    n = len(d); m = sum(d) / n
    sd = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1))
    stats[a] = (n, m, m - 1.96 * sd, m + 1.96 * sd)
    got = (n, round(m, 2), round(m - 1.96 * sd, 2), round(m + 1.96 * sd, 2))
    same = got[0] == EXPECT[a][0] and all(abs(g - w) < 0.011 for g, w in zip(got[1:], EXPECT[a][1:]))
    ok = ok and same
    print(a, 'n bias limits', got, 'table F1', EXPECT[a], 'agree' if same else 'DIFFER')
if not ok:
    sys.exit('the rows do not give the figures of table F1: no figure written')

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 9, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8,
                     'axes.labelcolor': INK2, 'xtick.color': MUTED, 'ytick.color': MUTED, 'xtick.labelcolor': INK2,
                     'ytick.labelcolor': INK2, 'figure.facecolor': SURF, 'axes.facecolor': SURF,
                     'savefig.facecolor': SURF})

def base(ax, title):
    ax.set_title(title, loc='left', color=INK, fontsize=10, fontweight='bold', pad=8)
    ax.grid(True, color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    for s in ('top', 'right'):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=0)

def dots(ax, pts, colour, label):
    return ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=20, color=colour, alpha=0.8, edgecolors=SURF,
                      linewidths=0.5, label=label, zorder=3)

def legend(fig, handles):
    lg = fig.legend(handles=handles, loc='lower center', ncol=3, frameon=False, fontsize=9, handletextpad=0.3,
                    columnspacing=1.8, bbox_to_anchor=(0.5, 0.0))
    for t in lg.get_texts():
        t.set_color(INK2)

# figure 1: estimate against the reference
top = 5 * math.ceil(max(max(x, e) for a in data for s in data[a] for x, e in data[a][s]) / 5 + 0.2)
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.9), sharex=True, sharey=True)
for ax, (a, title) in zip(axes, ARMS):
    base(ax, title)
    ax.plot([0, top], [0, top], color=MUTED, linewidth=1.0, zorder=2)
    ax.annotate('equal', xy=(top * 0.93, top * 0.93), xytext=(-4, 6), textcoords='offset points', color=INK2,
                fontsize=8, ha='right', rotation=45, rotation_mode='anchor')
    h = [dots(ax, data[a][s], c, '%s (%d)' % (name, len(data[a][s]))) for s, name, c in SETS]
    ax.set_xlim(0, top); ax.set_ylim(0, top); ax.set_aspect('equal')
    ax.set_xlabel('Reference index, events per hour')
axes[0].set_ylabel('Estimate, events per hour')
legend(fig, h)
fig.subplots_adjust(left=0.07, right=0.985, top=0.93, bottom=0.17, wspace=0.08)
fig.savefig(os.path.join(out, 'lapat-fig1-scatter.png'), dpi=200)
plt.close(fig)

# figure 2: difference against the mean of the two
bl = {a: {s: [((x + e) / 2, e - x) for x, e in data[a][s]] for s in data[a]} for a in data}
xs = [p[0] for a in bl for s in bl[a] for p in bl[a][s]]; ys = [p[1] for a in bl for s in bl[a] for p in bl[a][s]]
xmax = 5 * math.ceil(max(xs) / 5 + 0.2)
ylo, yhi = 10 * math.floor(min(ys) / 10 - 0.2), 10 * math.ceil(max(ys) / 10 + 0.2)
fig, axes = plt.subplots(1, 2, figsize=(9.0, 4.6), sharex=True, sharey=True)
for ax, (a, title) in zip(axes, ARMS):
    base(ax, title)
    n, m, lo, hi = stats[a]
    ax.axhline(0, color=AXIS, linewidth=1.0, zorder=2)
    h = [dots(ax, bl[a][s], c, '%s (%d)' % (name, len(bl[a][s]))) for s, name, c in SETS]
    for v, word, style in ((m, 'bias', '-'), (lo, 'lower limit', (0, (4, 3))), (hi, 'upper limit', (0, (4, 3)))):
        ax.axhline(v, color=INK, linewidth=1.0, linestyle=style, zorder=4)
        ax.annotate('%s %.2f' % (word, v), xy=(xmax, v), xytext=(-3, 3), textcoords='offset points', ha='right',
                    va='bottom', color=INK, fontsize=8, zorder=5,
                    bbox=dict(boxstyle='square,pad=0.15', facecolor=SURF, edgecolor='none', alpha=0.85))
    ax.set_xlim(0, xmax); ax.set_ylim(ylo, yhi)
    ax.set_xlabel('Mean of estimate and reference, events per hour')
axes[0].set_ylabel('Estimate minus reference, events per hour')
legend(fig, h)
fig.subplots_adjust(left=0.075, right=0.985, top=0.93, bottom=0.185, wspace=0.06)
fig.savefig(os.path.join(out, 'lapat-fig2-difference.png'), dpi=200)
plt.close(fig)
print('axes: fig1 0..%g; fig2 x 0..%g, y %g..%g' % (top, xmax, ylo, yhi))
print('counts', {a: {s: len(data[a][s]) for s in data[a]} for a in data})
print('written')
