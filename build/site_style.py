"""The dark 'space' plotting style used for every figure and animation on the site."""

STYLE_CODE = r'''
import matplotlib.pyplot as plt
from cycler import cycler

plt.rcParams.update({
    # dark background that matches the site
    'figure.facecolor': '#0b1024', 'axes.facecolor': '#0b1024', 'savefig.facecolor': '#0b1024',
    # light text and axes
    'text.color': '#e4e8f7', 'axes.labelcolor': '#e4e8f7', 'axes.titlecolor': '#e4e8f7',
    'xtick.color': '#a9b2d6', 'ytick.color': '#a9b2d6', 'axes.edgecolor': '#3a4673',
    'grid.color': '#7f8cc0', 'grid.alpha': 0.25,
    'legend.facecolor': '#141b3a', 'legend.edgecolor': '#2c3766', 'legend.framealpha': 0.85,
    # the site's colour-coding as the default colour cycle
    'axes.prop_cycle': cycler(color=['#6cb8ff', '#ff9e5e', '#5ee6a8', '#ff7eb6',
                                     '#b18cff', '#f5c56b', '#4fd1c5', '#ff6b81']),
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes3d.xaxis.panecolor': (1, 1, 1, 0.03), 'axes3d.yaxis.panecolor': (1, 1, 1, 0.03),
    'axes3d.zaxis.panecolor': (1, 1, 1, 0.05),
    'font.size': 11, 'axes.titlesize': 12,
})
'''


def apply():
    exec(STYLE_CODE, {})
