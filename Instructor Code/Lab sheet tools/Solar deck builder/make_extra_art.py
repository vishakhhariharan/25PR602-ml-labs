"""Two extra line-art illustrations (models, tomorrow's forecast) in the style of the Lab 6 deck."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle  # noqa: E402

A = Path(sys.argv[1])
ART = "#9FD0D8"
kw = dict(color=ART, lw=2.6, fill=False)


def canvas():
    fig, ax = plt.subplots(figsize=(6, 5.3))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


# models: a small decision tree and a regression line through points
fig, ax = canvas()
nodes = {(3.0, 9.0): [(1.6, 6.8), (4.4, 6.8)], (1.6, 6.8): [(0.9, 4.6), (2.3, 4.6)], (4.4, 6.8): [(3.7, 4.6), (5.1, 4.6)]}
for (x, y), kids in nodes.items():
    for kx, ky in kids:
        ax.plot([x, kx], [y - 0.35, ky + 0.35], color=ART, lw=2.0)
for x, y in [(3.0, 9.0), (1.6, 6.8), (4.4, 6.8), (0.9, 4.6), (2.3, 4.6), (3.7, 4.6), (5.1, 4.6)]:
    ax.add_patch(FancyBboxPatch((x - 0.45, y - 0.32), 0.9, 0.64, boxstyle="round,pad=0.08", **kw))
rng = np.random.default_rng(3)
xs = np.linspace(6.8, 11.4, 14)
ys = 1.2 + 0.85 * (xs - 6.8) + rng.normal(0, 0.45, xs.size)
for x, y in zip(xs, ys):
    ax.add_patch(Circle((x, y), 0.13, color=ART, fill=True))
ax.plot([6.6, 11.6], [1.0, 1.0 + 0.85 * 4.8], color=ART, lw=2.6)
ax.plot([6.4, 11.8], [0.6, 0.6], color=ART, lw=1.4)
ax.plot([6.4, 6.4], [0.6, 6.0], color=ART, lw=1.4)
fig.savefig(A / "art_models.png", dpi=200, transparent=True, bbox_inches="tight")
plt.close(fig)

# tomorrow: calendar page, sun and the bell-shaped PV curve
fig, ax = canvas()
ax.add_patch(FancyBboxPatch((0.8, 5.2), 3.6, 4.0, boxstyle="round,pad=0.12", **kw))
ax.plot([0.8, 4.4], [8.2, 8.2], color=ART, lw=2.0)
for x in (1.7, 3.5):
    ax.plot([x, x], [8.9, 9.6], color=ART, lw=2.6)
ax.text(2.6, 6.6, "31", color=ART, fontsize=30, ha="center", va="center", fontweight="bold")
ax.add_patch(Circle((9.3, 8.4), 0.9, **kw))
for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
    ax.plot([9.3 + 1.25 * np.cos(a), 9.3 + 1.75 * np.cos(a)], [8.4 + 1.25 * np.sin(a), 8.4 + 1.75 * np.sin(a)],
            color=ART, lw=2.4)
h = np.arange(5, 20)
p = np.clip(np.sin(np.pi * (h - 6) / 12.5), 0, None)
for hi, pi in zip(h, p):
    ax.add_patch(Rectangle((0.6 + (hi - 5) * 0.75, 0.8), 0.5, pi * 3.6, **kw))
hh = np.linspace(5, 19, 200)
ax.plot(0.85 + (hh - 5) * 0.75, 0.8 + np.clip(np.sin(np.pi * (hh - 6) / 12.5), 0, None) * 3.6, color=ART, lw=2.0, ls="--")
ax.plot([0.4, 11.8], [0.8, 0.8], color=ART, lw=1.4)
fig.savefig(A / "art_tomorrow.png", dpi=200, transparent=True, bbox_inches="tight")
plt.close(fig)
print("done")
