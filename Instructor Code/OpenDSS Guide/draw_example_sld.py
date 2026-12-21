"""Single line diagram of Example_Feeder.dss -> example_sld.png"""
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrow, Rectangle

fig, ax = plt.subplots(figsize=(11, 4.6))
ax.set_xlim(-0.6, 13.6)
ax.set_ylim(-3.1, 1.6)
ax.set_aspect("equal")
ax.axis("off")
LW, Y = 1.8, 0.0


def hline(x1, x2):
    ax.plot([x1, x2], [Y, Y], color="k", lw=LW)


def bus(x, name):
    ax.plot([x, x], [Y - 0.45, Y + 0.45], color="k", lw=5, solid_capstyle="butt")
    ax.text(x, Y + 0.6, name, ha="center", va="bottom", fontsize=10, fontweight="bold")


def load(x, dx, label, color="k", drop=0.0):
    ax.plot([x, x + dx, x + dx], [Y - 0.3, Y - 0.3, Y - 0.95 - drop], color=color, lw=1.4)
    ax.add_patch(FancyArrow(x + dx, Y - 0.95 - drop, 0, -0.3, width=0, head_width=0.2, head_length=0.3,
                            color=color, length_includes_head=True))
    ax.text(x + dx, Y - 1.35 - drop, label, ha="center", va="top", fontsize=8.5, color=color)


# source and transformer
ax.add_patch(Circle((0, Y), 0.38, fill=False, lw=LW))
ax.plot([-0.2, -0.1, 0, 0.1, 0.2], [Y, Y + 0.1, Y, Y - 0.1, Y], color="k", lw=1.4)
ax.text(0, Y - 0.55, "Vsource\n11 kV, 250 MVA", ha="center", va="top", fontsize=8.5)
hline(0.38, 1.2); bus(1.2, "SRC")
hline(1.2, 1.7)
ax.add_patch(Circle((2.0, Y), 0.32, fill=False, lw=LW)); ax.add_patch(Circle((2.45, Y), 0.32, fill=False, lw=LW))
ax.text(2.22, Y - 0.5, "Transformer.TX\n250 kVA, 11/0.4 kV\nΔ-Y, 4.5 %", ha="center", va="top", fontsize=8.5)
hline(2.77, 3.3); bus(3.3, "LV")

xs = [5.3, 8.0, 10.9]
prev = 3.3
for i, x in enumerate(xs, start=1):
    hline(prev, x)
    ax.text((prev + x) / 2, Y + 0.1, f"Line.L{i}\n100 m", ha="center", va="bottom", fontsize=8.5)
    bus(x, f"B{i}")
    prev = x

load(xs[0], 0, "Load.LD1\n60 kW, pf 0.90")
load(xs[1], -0.7, "Load.LD2\n50 kW, pf 0.85")
load(xs[2], -0.7, "Load.LD3\n70 kW, pf 0.90")
load(xs[2], 0.15, "Load.HOUSE\n5 kW, 1-phase", color="tab:gray", drop=0.75)

# generator at B2
gx = xs[1] + 0.75
ax.plot([xs[1], gx, gx], [Y - 0.3, Y - 0.3, Y - 0.85], color="tab:green", lw=1.4)
ax.add_patch(Circle((gx, Y - 1.15), 0.3, fill=False, lw=1.6, color="tab:green"))
ax.text(gx, Y - 1.15, "G", ha="center", va="center", fontsize=11, color="tab:green", fontweight="bold")
ax.text(gx - 0.05, Y - 1.55, "Generator.DG\n40 kW, pf 0.9", ha="center", va="top", fontsize=8.5, color="tab:green")

# PV and capacitor at B3 (drawn above the bus)
px = xs[2] + 0.75
ax.plot([xs[2], px, px], [Y + 0.3, Y + 0.3, Y + 0.75], color="tab:orange", lw=1.4)
ax.add_patch(Rectangle((px - 0.35, Y + 0.75), 0.7, 0.45, fill=False, lw=1.6, ec="tab:orange"))
ax.text(px, Y + 0.97, "PV", ha="center", va="center", fontsize=10, color="tab:orange", fontweight="bold")
ax.text(px + 0.45, Y + 0.97, "PVSystem.PV\n30 kWp", ha="left", va="center", fontsize=8.5, color="tab:orange")
cx = xs[2] + 1.25
ax.plot([xs[2], cx, cx], [Y - 0.3, Y - 0.3, Y - 0.85], color="tab:blue", lw=1.4)
ax.plot([cx - 0.25, cx + 0.25], [Y - 0.85, Y - 0.85], color="tab:blue", lw=2.2)
ax.plot([cx - 0.25, cx + 0.25], [Y - 1.0, Y - 1.0], color="tab:blue", lw=2.2)
ax.text(cx + 0.05, Y - 1.15, "Capacitor.C1\n30 kvar", ha="center", va="top", fontsize=8.5, color="tab:blue")

ax.text(-0.5, -3.05, "Linecode.LV:  Z1 = 0.206 + j0.080 Ω/km,  Z0 = 0.618 + j0.240 Ω/km", fontsize=8.5, va="bottom")
ax.set_title("Example feeder used in this guide (Example_Feeder.dss)", fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig("example_sld.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved example_sld.png")
