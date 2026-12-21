"""Logos (white + teal footer badge) and line-art section illustrations for the Lab 6 deck."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

D = Path(sys.argv[1])
A = D / "assets"
A.mkdir(exist_ok=True)
PRIMARY = (0x0F, 0x5F, 0x6E)
ART = "#9FD0D8"

# ---------------------------------------------------------------- white logo from the template's title slide
render = Image.open(D / "tpl_png" / "title_hi.png").convert("RGB")
ppi = render.width / 13.333
box = [int(v * ppi) for v in (0.45, 3.58, 3.85, 4.55)]
crop = np.asarray(render.crop(box)).astype(float)
bg = np.array([0xA7, 0x10, 0x3D], float)
dist = np.linalg.norm(crop - bg, axis=2) / np.linalg.norm(np.array([255, 255, 255]) - bg)
alpha = (np.clip(dist * 1.15, 0, 1) * 255).astype(np.uint8)
logo = np.zeros(crop.shape[:2] + (4,), np.uint8)
logo[..., :3] = 255
logo[..., 3] = alpha
white = Image.fromarray(logo, "RGBA")
white = white.crop(white.getbbox())
white.save(A / "logo_white.png")

# ---------------------------------------------------------------- footer badge: white logo on a teal rounded box
bw, bh = 880, 300
badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
ImageDraw.Draw(badge).rounded_rectangle([0, 0, bw - 1, bh - 1], radius=24, fill=PRIMARY + (255,))
scale = min((bw - 70) / white.width, (bh - 50) / white.height)
lg = white.resize((int(white.width * scale), int(white.height * scale)), Image.LANCZOS)
badge.alpha_composite(lg, ((bw - lg.width) // 2, (bh - lg.height) // 2))
badge.save(A / "logo_badge.png")


# ---------------------------------------------------------------- line-art illustrations
def canvas():
    fig, ax = plt.subplots(figsize=(6, 5.3))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save(fig, name):
    fig.savefig(A / name, dpi=200, transparent=True, bbox_inches="tight")
    plt.close(fig)


kw = dict(color=ART, lw=2.6, fill=False)

# A: sun and PV panel
fig, ax = canvas()
ax.add_patch(Circle((8.8, 8.2), 1.1, **kw))
for a in np.linspace(0, 2 * np.pi, 12, endpoint=False):
    ax.plot([8.8 + 1.5 * np.cos(a), 8.8 + 2.1 * np.cos(a)], [8.2 + 1.5 * np.sin(a), 8.2 + 2.1 * np.sin(a)], color=ART, lw=2.6)
panel = np.array([[1.5, 2.6], [7.5, 2.6], [9.0, 6.0], [3.0, 6.0]])
ax.add_patch(Polygon(panel, closed=True, **kw))
for t in np.linspace(0, 1, 5)[1:-1]:
    p1 = panel[0] + t * (panel[1] - panel[0]); p2 = panel[3] + t * (panel[2] - panel[3])
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=ART, lw=1.8)
for t in np.linspace(0, 1, 4)[1:-1]:
    p1 = panel[0] + t * (panel[3] - panel[0]); p2 = panel[1] + t * (panel[2] - panel[1])
    ax.plot([p1[0], p2[0]], [p1[1], p2[1]], color=ART, lw=1.8)
ax.plot([5.2, 5.2], [2.6, 0.9], color=ART, lw=2.6); ax.plot([3.8, 6.6], [0.9, 0.9], color=ART, lw=2.6)
save(fig, "art_A.png")

# B: transformer with gas bubbles
fig, ax = canvas()
ax.add_patch(FancyBboxPatch((2.5, 1.0), 6.5, 5.6, boxstyle="round,pad=0.2", **kw))
for x in (3.2, 4.2, 5.2, 6.2, 7.2, 8.2):
    ax.plot([x, x], [1.6, 6.0], color=ART, lw=1.4)
for x in (3.6, 5.75, 7.9):
    ax.add_patch(Rectangle((x - 0.35, 6.8), 0.7, 1.5, **kw))
    ax.plot([x - 0.6, x + 0.6], [8.5, 8.5], color=ART, lw=2.6)
for cx, cy, r in [(10.2, 5.5, 0.35), (10.8, 6.8, 0.25), (10.1, 7.9, 0.45), (10.9, 9.2, 0.3)]:
    ax.add_patch(Circle((cx, cy), r, **kw))
save(fig, "art_B.png")

# C: houses, office and factory
fig, ax = canvas()
for x0 in (0.6, 3.0):
    ax.add_patch(Rectangle((x0, 1.0), 1.8, 1.8, **kw))
    ax.add_patch(Polygon([[x0 - 0.2, 2.8], [x0 + 0.9, 3.9], [x0 + 2.0, 2.8]], closed=True, **kw))
ax.add_patch(Rectangle((5.6, 1.0), 2.0, 5.0, **kw))
for yy in np.arange(1.6, 5.8, 0.8):
    for xx in (6.0, 6.9):
        ax.add_patch(Rectangle((xx, yy), 0.4, 0.4, color=ART, lw=1.4, fill=False))
ax.add_patch(Polygon([[8.2, 1.0], [8.2, 3.6], [9.4, 2.8], [9.4, 3.6], [10.6, 2.8], [10.6, 3.6], [11.6, 2.8], [11.6, 1.0]], closed=True, **kw))
ax.add_patch(Rectangle((8.5, 3.6), 0.5, 2.6, **kw))
ax.plot([0.3, 11.8], [1.0, 1.0], color=ART, lw=2.6)
xs = np.linspace(0.8, 11.2, 200)
ax.plot(xs, 8.0 + 1.0 * np.sin(xs * 0.9) + 0.4 * np.sin(xs * 2.3), color=ART, lw=2.2)
save(fig, "art_C.png")

# D: induction motor with vibration waves
fig, ax = canvas()
ax.add_patch(FancyBboxPatch((1.6, 2.5), 6.0, 4.4, boxstyle="round,pad=0.3", **kw))
for yy in np.arange(3.0, 6.6, 0.6):
    ax.plot([2.0, 7.2], [yy, yy], color=ART, lw=1.3)
ax.add_patch(Rectangle((7.9, 4.3), 2.2, 0.8, **kw))
ax.add_patch(Rectangle((2.2, 1.2), 4.8, 0.7, **kw))
ax.plot([3.0, 3.0], [1.9, 2.2], color=ART, lw=2.6); ax.plot([6.2, 6.2], [1.9, 2.2], color=ART, lw=2.6)
for r in (1.0, 1.6, 2.2):
    th = np.linspace(-0.6, 0.6, 50)
    ax.plot(10.0 + r * np.cos(th), 8.0 + r * np.sin(th), color=ART, lw=2.2)
save(fig, "art_D.png")

# E: voltage waveform with a sag
fig, ax = canvas()
t = np.linspace(0, 10, 1000)
amp = np.where((t > 3.5) & (t < 6.5), 0.45, 1.0)
ax.plot(0.8 + t * 1.05, 5.4 + 2.6 * amp * np.sin(2 * np.pi * t), color=ART, lw=2.4)
ax.plot([0.6, 11.6], [5.4, 5.4], color=ART, lw=1.2)
ax.add_patch(Rectangle((4.3, 1.4), 3.3, 8.0, color=ART, lw=1.6, fill=False, ls="--"))
save(fig, "art_E.png")

# F: daily load curve and a small neural network
fig, ax = canvas()
h = np.linspace(0, 24, 200)
load = 0.75 + 0.18 * np.exp(-((h - 10) / 2.5) ** 2) + 0.30 * np.exp(-((h - 20) / 2.0) ** 2) - 0.12 * np.exp(-((h - 3.5) / 2.5) ** 2)
ax.plot(0.6 + h * 0.46, 0.8 + (load - 0.6) * 9, color=ART, lw=2.6)
ax.plot([0.6, 11.8], [0.8, 0.8], color=ART, lw=1.4)
layers = [(6.6, [6.6, 7.8, 9.0]), (8.4, [6.0, 7.2, 8.4, 9.6]), (10.2, [7.2, 8.4]), (11.5, [7.8])]
for (x1, ys1), (x2, ys2) in zip(layers[:-1], layers[1:]):
    for y1 in ys1:
        for y2 in ys2:
            ax.plot([x1, x2], [y1, y2], color=ART, lw=0.9)
for x, ys in layers:
    for y in ys:
        ax.add_patch(Circle((x, y), 0.28, color=ART, lw=2.0, fill=True))
save(fig, "art_F.png")

# Overview: six small tiles motif
fig, ax = canvas()
for i in range(6):
    x, y = 1.0 + (i % 3) * 3.6, 6.2 - (i // 3) * 4.0
    ax.add_patch(FancyBboxPatch((x, y), 2.8, 2.8, boxstyle="round,pad=0.15", **kw))
    ax.text(x + 1.4, y + 1.4, "ABCDEF"[i], color=ART, fontsize=34, ha="center", va="center", fontweight="bold")
save(fig, "art_overview.png")
print("assets done:", sorted(p.name for p in A.iterdir()))
