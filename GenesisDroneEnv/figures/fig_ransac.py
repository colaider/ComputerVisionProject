"""Simplified RANSAC outlier rejection, one IEEE column wide (3.5 in)."""
import sys

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, Rectangle

plt.rcParams.update({'font.family': 'Times New Roman', 'mathtext.fontset': 'stix', 'font.size': 7})

W, H = 3.5, 3.02
IN, IN_E = '#2e7d32', '#2e7d32'
OUT = '#c62828'
BLUE, BLUE_E = '#e8f0fb', '#2f5d9b'

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis('off')

# ---- top: one camera image with the flow of every tracked feature
X0, Y0, IW, IH = 0.05, 1.07, 3.40, 1.88
ax.add_patch(Rectangle((X0, Y0), IW, IH, fc='#fbfbf8', ec='#555555', lw=0.7))
ax.text(X0 + 0.06, Y0 + IH - 0.09, 'left camera image, flow of each feature',
        ha='left', va='center', fontsize=6.3, style='italic', color='#333333')

# moving object and the drone's own shadow
obj = (2.75, 2.32)
shadow = (1.55, 1.49)
ax.add_patch(Ellipse(obj, 0.62, 0.42, fc='#e9e9e9', ec='#888888', lw=0.6))
ax.text(obj[0], obj[1] + 0.30, 'moving object', ha='center', va='center', fontsize=6.2)
ax.add_patch(Ellipse(shadow, 0.66, 0.30, fc='#d6d6d6', ec='#888888', lw=0.6))
ax.text(shadow[0], shadow[1] - 0.24, 'drone shadow', ha='center', va='center', fontsize=6.2)

rng = np.random.default_rng(4)


def flow_arrow(p, d, color):
    ax.plot(*p, 'o', ms=1.6, color=color)
    if np.hypot(*d) > 1e-3:
        ax.annotate('', xy=(p[0] + d[0], p[1] + d[1]), xytext=p,
                    arrowprops=dict(arrowstyle='-|>', lw=0.6, color=color,
                                    mutation_scale=4.5, shrinkA=0, shrinkB=0))


# ground: one common motion (shift + small rotation), small noise
c = np.array([X0 + IW / 2, Y0 + IH / 2])
shift = np.array([-0.17, -0.08])
th = np.deg2rad(1.5)
R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
pts = []
while len(pts) < 34:
    p = np.array([rng.uniform(X0 + 0.25, X0 + IW - 0.12), rng.uniform(Y0 + 0.15, Y0 + IH - 0.25)])
    if (((p - obj) / [0.40, 0.30]) ** 2).sum() < 1 or (((p - shadow) / [0.42, 0.24]) ** 2).sum() < 1:
        continue
    labels = [(obj[0], obj[1] + 0.30, 0.42, 0.10), (shadow[0], shadow[1] - 0.24, 0.38, 0.10)]
    if any(abs(p[0] - lx) < hw + 0.12 and abs(p[1] - ly) < hh + 0.06 for lx, ly, hw, hh in labels):
        continue
    if any(np.hypot(*(p - q)) < 0.22 for q in pts):
        continue
    pts.append(p)
for p in pts:
    q = R @ (p - c) + c + shift + rng.normal(0, 0.008, 2)
    flow_arrow(p, q - p, IN)

# moving object: its own motion, different from the ground
for p in [(2.58, 2.29), (2.80, 2.39), (2.92, 2.25), (2.70, 2.20)]:
    flow_arrow(np.array(p), np.array([0.19, 0.05]), OUT)

# shadow: moves with the drone, so it stays still in the image
for p in [(1.38, 1.49), (1.58, 1.53), (1.75, 1.45)]:
    flow_arrow(np.array(p), np.array([0.0, 0.0]), OUT)

# noisy tracks
for p, d in [((0.62, 2.42), (0.10, 0.12)), ((2.25, 1.62), (-0.02, 0.16))]:
    flow_arrow(np.array(p), np.array(d), OUT)

# legend
ly = Y0 - 0.13
ax.annotate('', xy=(0.33, ly), xytext=(0.13, ly),
            arrowprops=dict(arrowstyle='-|>', lw=0.7, color=IN, mutation_scale=5, shrinkA=0, shrinkB=0))
ax.text(0.38, ly, 'inlier (ground), kept', ha='left', va='center', fontsize=6.4)
ax.annotate('', xy=(1.83, ly), xytext=(1.63, ly),
            arrowprops=dict(arrowstyle='-|>', lw=0.7, color=OUT, mutation_scale=5, shrinkA=0, shrinkB=0))
ax.text(1.88, ly, 'outlier, rejected', ha='left', va='center', fontsize=6.4)

# ---- bottom: the RANSAC loop
BW, BH, BY = 1.04, 0.50, 0.05
xs = [0.05, 1.23, 2.41]
steps = [('1. Random sample', ['pick 2 random', 'feature pairs']),
         ('2. Fit model', ['shift, rotation', 'and scale']),
         ('3. Count inliers', ['features that fit', r'within 2 px'])]
for x, (t, lines) in zip(xs, steps):
    ax.add_patch(FancyBboxPatch((x, BY), BW, BH, boxstyle='round,pad=0,rounding_size=0.04',
                                fc=BLUE, ec=BLUE_E, lw=0.7))
    ax.text(x + BW / 2, BY + BH - 0.12, t, ha='center', va='center', fontsize=7.0, weight='bold')
    for i, s in enumerate(lines):
        ax.text(x + BW / 2, BY + BH - 0.26 - 0.11 * i, s, ha='center', va='center', fontsize=6.3)
for a, b in zip(xs, xs[1:]):
    ax.annotate('', xy=(b, BY + BH / 2), xytext=(a + BW, BY + BH / 2),
                arrowprops=dict(arrowstyle='-|>', lw=0.7, color='black', mutation_scale=6, shrinkA=0, shrinkB=0))
# repeat arrow back to step 1
top = BY + BH
ax.plot([xs[2] + BW / 2, xs[2] + BW / 2, xs[0] + BW / 2], [top, top + 0.17, top + 0.17], color='black', lw=0.7)
ax.annotate('', xy=(xs[0] + BW / 2, top), xytext=(xs[0] + BW / 2, top + 0.17),
            arrowprops=dict(arrowstyle='-|>', lw=0.7, color='black', mutation_scale=6, shrinkA=0, shrinkB=0))
ax.text(W / 2, top + 0.24, 'repeat, keep the model with the most inliers',
        ha='center', va='center', fontsize=6.4, style='italic')

for ext in ('png', 'svg', 'pdf'):
    fig.savefig(sys.argv[1] + '.' + ext, dpi=600 if ext == 'png' else None)
