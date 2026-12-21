"""Draw the single line diagram of the Lab 4 feeder (Feeder_400V.dss) -> feeder_sld.png"""
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, FancyArrow

LOAD_KW = [45, 35, 40, 30, 35, 25]
fig, ax = plt.subplots(figsize=(13, 5.2))
ax.set_xlim(-0.6, 13.2)
ax.set_ylim(-3.3, 1.9)
ax.set_aspect("equal")
ax.axis("off")
LW = 1.8
Y = 0.0  # main line level


def hline(x1, x2, y=Y, **kw):
    ax.plot([x1, x2], [y, y], color="k", lw=LW, **kw)


def bus(x, name, h=0.8):
    ax.plot([x, x], [Y - h / 2, Y + h / 2], color="k", lw=5, solid_capstyle="butt")
    ax.text(x, Y + h / 2 + 0.15, name, ha="center", va="bottom", fontsize=10, fontweight="bold")


# ---- grid source -----------------------------------------------------------
ax.add_patch(Circle((0, Y), 0.38, fill=False, lw=LW))
ax.plot([-0.2, -0.1, 0.0, 0.1, 0.2], [Y, Y + 0.1, Y, Y - 0.1, Y], color="k", lw=1.4)
ax.text(0, Y - 0.6, "11 kV Grid\n250 MVA S.C.", ha="center", va="top", fontsize=9)
hline(0.38, 1.2)
bus(1.2, "SRC (11 kV)")

# ---- transformer -----------------------------------------------------------
hline(1.2, 1.75)
ax.add_patch(Circle((2.05, Y), 0.32, fill=False, lw=LW))
ax.add_patch(Circle((2.5, Y), 0.32, fill=False, lw=LW))
ax.text(2.05, Y, "Δ", ha="center", va="center", fontsize=10)
ax.text(2.5, Y, "Y", ha="center", va="center", fontsize=10)
ax.text(2.27, Y - 0.55, "TX  250 kVA\n11/0.4 kV, Dyn11\nZ = 4.5 %", ha="center", va="top", fontsize=9)
hline(2.82, 3.4)
bus(3.4, "LV (400 V)")

# ---- CT + relay on L1 ---------------------------------------------------------
hline(3.4, 5.0)
ax.add_patch(Circle((4.1, Y), 0.16, fill=False, lw=1.5, color="tab:blue"))
ax.text(4.1, Y + 0.25, "CT", ha="center", fontsize=8, color="tab:blue")
ax.plot([4.1, 4.1], [Y - 0.16, Y - 1.2], color="tab:blue", lw=1.2, ls="--")
# PT connected to bus LV
ax.plot([3.4, 3.4], [Y - 0.4, Y - 0.62], color="tab:blue", lw=1.2)
ax.add_patch(Circle((3.4, Y - 0.75), 0.13, fill=False, lw=1.5, color="tab:blue"))
ax.text(3.22, Y - 0.75, "PT", ha="right", va="center", fontsize=8, color="tab:blue")
ax.plot([3.4, 3.4], [Y - 0.88, Y - 1.2], color="tab:blue", lw=1.2, ls="--")
ax.add_patch(Rectangle((2.95, Y - 2.0), 1.7, 0.8, fill=True, fc="#e8f0fb", ec="tab:blue", lw=1.5))
ax.text(3.8, Y - 1.6, "RELAY\nmeasures V_A and I_A", ha="center", va="center", fontsize=8.5, color="tab:blue")

# ---- feeder sections and buses -------------------------------------------------
xs = [5.0 + 1.35 * i for i in range(6)]
prev = 3.4
for i, x in enumerate(xs, start=1):
    hline(prev, x)
    lx = (prev + x) / 2 + (0.3 if i == 1 else 0) - (0.3 if i == 2 else 0)
    ax.text(lx, Y + 0.12, f"L{i}", ha="center", va="bottom", fontsize=9)
    bus(x, f"B{i}")
    # load arrow
    ax.plot([x, x], [Y - 0.4, Y - 0.9], color="k", lw=1.4)
    ax.add_patch(FancyArrow(x, Y - 0.9, 0, -0.3, width=0.0, head_width=0.22, head_length=0.3,
                            color="k", length_includes_head=True))
    ax.text(x, Y - 1.35, f"LD{i}\n{LOAD_KW[i - 1]} kW", ha="center", va="top", fontsize=8.5)
    prev = x

# ---- fault events ----------------------------------------------------------
# short-circuit (lightning symbol) at a random bus, drawn at B4
fx = xs[3]
ax.plot([fx + 0.15, fx + 0.38, fx + 0.25, fx + 0.5], [Y + 1.25, Y + 0.85, Y + 0.85, Y + 0.45],
        color="red", lw=2.2)
ax.text(fx + 0.55, Y + 1.3, "F: short circuit at any bus B1–B6\n(A-G, A-B, A-B-G, 3φ;  Rf = 0.005–0.4 Ω)",
        ha="left", va="bottom", fontsize=8.5, color="red")
# open conductor on L1 / L2
ox = (xs[0] + xs[1]) / 2 + 0.25
ax.plot([ox - 0.15, ox + 0.15], [Y - 0.15, Y + 0.15], color="purple", lw=2.4)
ax.plot([ox - 0.15, ox + 0.15], [Y + 0.15, Y - 0.15], color="purple", lw=2.4)
ax.annotate("Open conductor\n(phase A of L1 or L2)", xy=(ox, Y + 0.18), xytext=(ox - 0.9, Y + 1.25),
            fontsize=8.5, color="purple", ha="center",
            arrowprops=dict(arrowstyle="->", color="purple", lw=1.2))

# ---- data box ----------------------------------------------------------------
ax.text(-0.5, -3.2,
        "Line data:  each section 60 m,  Z₁ = 0.206 + j0.080 Ω/km,  Z₀ = 0.618 + j0.240 Ω/km      "
        "Total load 210 kW (rated), pf 0.9      Nominal voltage 400 V L-L / 230 V L-N",
        fontsize=8.5, va="bottom")
ax.set_title("Single Line Diagram – 400 V Distribution Feeder (OpenDSS model: Feeder_400V.dss)",
             fontsize=12, fontweight="bold", pad=4)
fig.tight_layout()
fig.savefig("feeder_sld.png", dpi=200, bbox_inches="tight", facecolor="white")
print("saved feeder_sld.png")
