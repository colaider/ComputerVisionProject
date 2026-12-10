"""Simplified program (class) architecture of the drone software, one IEEE A4 column wide."""
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

plt.rcParams.update({'font.family': 'Times New Roman', 'mathtext.fontset': 'stix', 'font.size': 7})

W, H = 3.38, 3.62
BLUE, BLUE_E = '#e8f0fb', '#2f5d9b'
ORANGE, ORANGE_E = '#fdf0e3', '#b5651d'
GREEN, GREEN_E = '#e7f4ea', '#2e7d32'
GREY, GREY_E = '#f2f2f2', '#555555'
FRAME_E = '#444444'
DATA = '#7a1f5c'

fig = plt.figure(figsize=(W, H))
ax = fig.add_axes([0, 0, 1, 1])
ax.set_xlim(0, W)
ax.set_ylim(0, H)
ax.axis('off')


def Y(y):                      # y is measured from the top
    return H - y


def cls(x0, top, x1, bottom, title, role=None, fill=BLUE, edge=BLUE_E, size=7.0):
    ax.add_patch(FancyBboxPatch((x0, Y(bottom)), x1 - x0, bottom - top,
                                boxstyle='round,pad=0,rounding_size=0.035', fc=fill, ec=edge, lw=0.7))
    cx, cy = (x0 + x1) / 2, (top + bottom) / 2
    if role:
        ax.text(cx, Y(cy - 0.055), title, ha='center', va='center', fontsize=size, weight='bold')
        ax.text(cx, Y(cy + 0.065), role, ha='center', va='center', fontsize=5.9)
    else:
        ax.text(cx, Y(cy), title, ha='center', va='center', fontsize=size, weight='bold')


def frame(x0, top, x1, bottom, label, fill='none', where='top-left'):
    ax.add_patch(FancyBboxPatch((x0, Y(bottom)), x1 - x0, bottom - top,
                                boxstyle='round,pad=0,rounding_size=0.05',
                                fc=fill, ec=FRAME_E, lw=0.6, ls=(0, (3, 2))))
    vert, horiz = where.split('-')
    ly = top + 0.075 if vert == 'top' else bottom - 0.075
    lx, ha = (x0 + 0.05, 'left') if horiz == 'left' else (x1 - 0.05, 'right')
    ax.text(lx, Y(ly), label, ha=ha, va='center', fontsize=6.2, style='italic', color='#333333')


def arrow(x0, y0, x1, y1):
    ax.annotate('', xy=(x1, Y(y1)), xytext=(x0, Y(y0)),
                arrowprops=dict(arrowstyle='-|>', lw=0.7, color='black',
                                mutation_scale=6, shrinkA=0, shrinkB=0))


def label(x, y, text, ha='left'):
    ax.text(x, Y(y), text, ha=ha, va='center', fontsize=5.8, color=DATA)


# the drone: cameras, IMU, barometer and flight controller
cls(0.05, 0.03, 3.33, 0.33, 'Drone', 'stereo camera, IMU, barometer, flight controller', fill=GREY, edge=GREY_E)

# everything below runs in the main loop
frame(0.05, 0.59, 3.35, 3.04, 'ControlLoop (main loop)', where='bottom-right')
cls(0.12, 0.74, 1.53, 1.06, 'CameraStreamReceiver', 'left and right images')
cls(1.85, 0.74, 3.22, 1.06, 'ReaderSender', 'sensor data in, commands out')

arrow(0.825, 0.33, 0.825, 0.74)
label(0.87, 0.50, 'stereo images')
arrow(2.20, 0.33, 2.20, 0.74)
label(2.15, 0.50, 'IMU, barometer', ha='right')
arrow(2.60, 0.74, 2.60, 0.33)
label(2.65, 0.50, 'attitude command')

# Sensors and what it owns
frame(0.10, 1.20, 3.24, 2.24, 'Sensors', fill='#fafcff')
ax.add_patch(FancyBboxPatch((0.16, Y(2.18)), 1.0, 0.84, boxstyle='round,pad=0,rounding_size=0.035',
                            fc=BLUE, ec=BLUE_E, lw=0.7))
ax.text(0.66, Y(1.44), 'VisulaEst', ha='center', va='center', fontsize=7.0, weight='bold')
ax.text(0.66, Y(1.56), 'tracking, outlier rejection,', ha='center', va='center', fontsize=5.9)
ax.text(0.66, Y(1.67), 'velocity estimation', ha='center', va='center', fontsize=5.9)
cls(0.22, 1.78, 1.10, 2.12, 'SparseStereoDepth', 'stereo depth', size=6.0)
cls(1.30, 1.50, 2.18, 2.02, 'FusionKalmanFilter', 'position, velocity', fill=GREEN, edge=GREEN_E, size=6.4)
cls(2.32, 1.34, 3.18, 1.68, 'IMU', 'attitude, acceleration', fill=ORANGE, edge=ORANGE_E)
cls(2.32, 1.84, 3.18, 2.18, 'Barometer', 'altitude, vertical speed', fill=ORANGE, edge=ORANGE_E)

arrow(0.825, 1.06, 0.825, 1.34)                    # images -> VisulaEst
arrow(2.535, 1.06, 2.535, 1.34)                    # sensor data -> IMU
arrow(1.16, 1.76, 1.30, 1.76)                      # camera velocity -> filter
arrow(2.32, 1.51, 2.18, 1.63)                      # IMU -> filter
arrow(2.32, 2.01, 2.18, 1.89)                      # barometer -> filter

# control and output (StateMachine asks Controller for the command and sends it itself)
cls(0.12, 2.44, 1.10, 2.76, 'EstimatePublisher', 'position for the GUI', size=6.3)
cls(1.24, 2.44, 2.22, 2.76, 'Controller', 'computes the command', size=6.6)
cls(2.36, 2.44, 3.20, 2.76, 'StateMachine', 'calibration, hover', size=6.6)

arrow(1.74, 2.02, 1.74, 2.44)                      # position -> Controller
arrow(1.45, 2.02, 0.61, 2.44)                      # position -> EstimatePublisher
arrow(2.22, 2.60, 2.36, 2.60)                      # command -> StateMachine
ax.plot([3.20, 3.30, 3.30], [Y(2.60), Y(2.60), Y(0.90)], color='black', lw=0.7)
arrow(3.30, 0.90, 3.22, 0.90)                      # StateMachine sends it through ReaderSender

# GUI on the PC
cls(0.05, 3.27, 1.60, 3.59, 'drone_gui (PC)', 'live position and video', fill=GREY, edge=GREY_E)
arrow(0.61, 2.76, 0.61, 3.27)
label(0.66, 3.16, 'position')

for ext in ('png', 'svg', 'pdf'):
    fig.savefig(sys.argv[1] + '.' + ext, dpi=600 if ext == 'png' else None)
