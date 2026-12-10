"""Architecture of the stereo visual odometry, one IEEE column wide (3.5 in)."""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({'font.family': 'Times New Roman', 'mathtext.fontset': 'stix', 'font.size': 7})

W = 3.5
VX, VW = 0.25, 2.17            # vision column (room on the left for the group labels)
LX, LW = 2.58, 0.88            # side column for the IMU and barometer
GAP = 0.13                     # between boxes in a group
GROUP_GAP = 0.24               # between groups
PAD = 0.06                     # group frame padding
BLUE, BLUE_E = '#e8f0fb', '#2f5d9b'
ORANGE, ORANGE_E = '#fdf0e3', '#b5651d'
GREEN, GREEN_E = '#e7f4ea', '#2e7d32'
GREY, GREY_E = '#f2f2f2', '#555555'

boxes = {}


def box(key, x, y, w, h, title, lines, fill, edge, ax):
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle='round,pad=0,rounding_size=0.04',
                                fc=fill, ec=edge, lw=0.7))
    n = len(lines)
    top = y - h / 2 + (n * 0.105) / 2
    ax.text(x + w / 2, top, title, ha='center', va='center', fontsize=7.4, weight='bold')
    for i, t in enumerate(lines):
        ax.text(x + w / 2, top - 0.115 * (i + 1), t, ha='center', va='center', fontsize=6.6)
    boxes[key] = (x, y, w, h)


def arrow(ax, x0, y0, x1, y1, color='black', label=None, lpos=None):
    ax.annotate('', xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle='-|>', lw=0.7, color=color, mutation_scale=6,
                                shrinkA=0, shrinkB=0))
    if label:
        ax.text(lpos[0], lpos[1], label, ha='center', va='bottom', fontsize=6.3, color=color)


# (key, group, title, detail lines, fill, edge)
stages = [
    ('cam', None, 'Stereo camera', ['left and right images, facing down'], GREY, GREY_E),
    ('rep', 'Feature tracking', '1. Feature replenishment', ['keeps tracked points, adds GFTT corners'], BLUE, BLUE_E),
    ('lk', 'Feature tracking', '2. Temporal tracking', ['Lucas–Kanade optical flow between frames'], BLUE, BLUE_E),
    ('rej', 'Depth estimation', '3. Outlier rejection', ['RANSAC + Delaunay neighbour filter'], BLUE, BLUE_E),
    ('st', 'Depth estimation', '4. Stereo depth', ['NCC matching, LK refinement,',
                                                   'left–right cross-check, Z = fB / d'], BLUE, BLUE_E),
    ('vel', 'Position estimation', '5. Velocity estimation', ['metric flow minus gyro rotation,',
                                                              r'least squares $\rightarrow$ $v_x,\, v_y,\, \dot\psi$'], BLUE, BLUE_E),
    ('rot', 'Position estimation', '6. Body → world frame', ['rotation by the IMU attitude'], BLUE, BLUE_E),
    ('kf', 'Position estimation', '7. Fusion Kalman filter', ['predict: IMU acceleration',
                                                              r'update: camera $v_x, v_y, \dot\psi$  |  barometer $v_z$, z'], GREEN, GREEN_E),
    ('out', None, 'Output', [r'position $x, y, z, \psi$ and velocity'], GREEN, GREEN_E),
]

heights = {1: 0.33, 2: 0.44}
gaps = [GROUP_GAP if a[1] != b[1] else GAP for a, b in zip(stages, stages[1:])]
H = sum(heights[len(s[3])] for s in stages) + sum(gaps) + 0.11
fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis('off')

y = H - 0.04
for i, (key, group, title, lines, fill, edge) in enumerate(stages):
    h = heights[len(lines)]
    box(key, VX, y, VW, h, title, lines, fill, edge, ax)
    y -= h + (gaps[i] if i < len(gaps) else 0)

keys = [s[0] for s in stages]
cx = VX + VW / 2
for a, b in zip(keys, keys[1:]):
    _, ya, _, ha = boxes[a]
    _, yb, _, _ = boxes[b]
    arrow(ax, cx, ya - ha, cx, yb)

# dashed frame and a vertical label around each group
groups = []
for s in stages:
    if s[1] and s[1] not in groups:
        groups.append(s[1])
for g in groups:
    members = [s[0] for s in stages if s[1] == g]
    top = boxes[members[0]][1] + PAD
    bottom = boxes[members[-1]][1] - boxes[members[-1]][3] - PAD
    x0 = 0.04
    ax.add_patch(FancyBboxPatch((x0, bottom), VX + VW + PAD - x0, top - bottom,
                                boxstyle='round,pad=0,rounding_size=0.05',
                                fc='none', ec='#444444', lw=0.6, ls=(0, (3, 2))))
    ax.text((x0 + VX) / 2, (top + bottom) / 2, g, rotation=90, ha='center', va='center',
            fontsize=7.2, weight='bold', color='#333333')

# IMU on top of the side column, its signals go left into stages 5, 6 and 7
imu_h = 0.44
imu_top = boxes['rep'][1]
box('imu', LX, imu_top, LW, imu_h, 'IMU', ['gyro, accel,', 'attitude'], ORANGE, ORANGE_E, ax)
bus = LX + LW / 2
edge_x = VX + VW + PAD           # arrows stop at the group frame's edge... then continue to the box
_, yv, _, hv = boxes['vel']
_, yo, _, ho = boxes['rot']
_, yk, _, hk = boxes['kf']
ax.plot([bus, bus], [imu_top - imu_h, yk - hk * 0.33], color=ORANGE_E, lw=0.7)
arrow(ax, bus, yv - hv / 2, VX + VW, yv - hv / 2, ORANGE_E, r'gyro $\omega$', (bus - 0.17, yv - hv / 2 + 0.02))
arrow(ax, bus, yo - ho / 2, VX + VW, yo - ho / 2, ORANGE_E, 'attitude', (bus - 0.17, yo - ho / 2 + 0.02))
arrow(ax, bus, yk - hk * 0.33, VX + VW, yk - hk * 0.33, ORANGE_E, 'accel', (bus - 0.17, yk - hk * 0.33 + 0.02))

# barometer at the bottom of the side column, into the lower half of the Kalman filter
baro_top = boxes['out'][1]
box('baro', LX, baro_top, LW, 0.33, 'Barometer', [r'altitude, $v_z$'], ORANGE, ORANGE_E, ax)
ax.plot([bus, bus], [baro_top, yk - hk * 0.72], color=ORANGE_E, lw=0.7)
arrow(ax, bus, yk - hk * 0.72, VX + VW, yk - hk * 0.72, ORANGE_E)

for ext in ('png', 'svg', 'pdf'):
    fig.savefig(sys.argv[1] + '.' + ext, dpi=600 if ext == 'png' else None)
print('H =', round(H, 2), 'in')
