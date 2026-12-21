"""Divider art and content figures for the logistic regression deck (crimson Open Defense palette)."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import Circle, FancyBboxPatch  # noqa: E402

D = Path(sys.argv[1])
A, F, DEMO = D / "assets", D / "figs", D / "demos"
CRIMSON, ROSE, GREY, INK, AMBER, TEAL = "#A7103D", "#E8A3B5", "#8A8A8A", "#262626", "#E9A23B", "#2E7D8C"
plt.rcParams.update({"font.family": "Calibri", "font.size": 13, "axes.edgecolor": "#BBBBBB", "axes.labelcolor": INK,
                     "xtick.color": "#555555", "ytick.color": "#555555", "axes.spines.top": False,
                     "axes.spines.right": False})
ART = "#D9768F"
sig = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731


def canvas():
    fig, ax = plt.subplots(figsize=(6, 5.3))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 10.6)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def save_art(fig, name):
    fig.savefig(A / name, dpi=200, transparent=True, bbox_inches="tight")
    plt.close(fig)


def save(fig, name):
    fig.savefig(F / name, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


rng = np.random.default_rng(1)

# ------------------------------------------------------------------ divider art
fig, ax = canvas()                                            # classification: two clouds
for cx, cy, mk in [(3.5, 3.5, "o"), (8.5, 7.5, "x")]:
    p = rng.normal(0, 1.1, (18, 2)) + [cx, cy]
    ax.scatter(p[:, 0], p[:, 1], s=110, color=ART, marker=mk, facecolors="none" if mk == "o" else ART, lw=2.4)
ax.plot([1, 11], [10, 1], color=ART, lw=2.6, ls="--")
save_art(fig, "art_class.png")

fig, ax = canvas()                                            # sigmoid
z = np.linspace(-6, 6, 200)
ax.plot(6 + z * 0.9, 1.5 + 7.5 * sig(z), color=ART, lw=3.2)
ax.plot([0.4, 11.6], [1.5, 1.5], color=ART, lw=1.8)
ax.plot([6, 6], [0.8, 10], color=ART, lw=1.8)
ax.plot([0.4, 11.6], [9.0, 9.0], color=ART, lw=1.2, ls=":")
ax.text(0.6, 9.3, "g(z)", color=ART, fontsize=24, fontweight="bold")
save_art(fig, "art_sigmoid.png")

fig, ax = canvas()                                            # cost bowl
t = np.linspace(-1, 1, 200)
for k, a in enumerate((1.0, 0.75, 0.5, 0.25)):
    ax.plot(6 + 5 * t * a, 2 + 7 * (t ** 2) * a + k * 0.0, color=ART, lw=2.6 - k * 0.4)
ax.add_patch(Circle((6, 2), 0.25, color=ART))
pts = [(10.3, 8.3), (8.6, 5.1), (7.3, 3.2), (6.4, 2.3)]
for (a1, b1), (a2, b2) in zip(pts[:-1], pts[1:]):
    ax.annotate("", xy=(a2, b2), xytext=(a1, b1), arrowprops=dict(arrowstyle="-|>", color=ART, lw=2.2, mutation_scale=18))
ax.text(0.5, 9.4, "J(θ)", color=ART, fontsize=26, fontweight="bold")
save_art(fig, "art_cost.png")

fig, ax = canvas()                                            # one-vs-all: three groups
for (cx, cy), mk in zip([(3, 7.5), (9, 7.5), (6, 2.8)], ["o", "^", "s"]):
    p = rng.normal(0, 0.8, (12, 2)) + [cx, cy]
    ax.scatter(p[:, 0], p[:, 1], s=100, marker=mk, facecolors="none", edgecolors=ART, lw=2.2)
ax.add_patch(Circle((6, 6), 4.9, color=ART, fill=False, lw=1.6, ls=":"))
save_art(fig, "art_multi.png")

fig, ax = canvas()                                            # overfitting: wiggly boundary
th = np.linspace(0, 2 * np.pi, 400)
r = 3.6 + 0.9 * np.sin(7 * th) + 0.4 * np.cos(13 * th)
ax.plot(6 + r * np.cos(th), 5.3 + r * np.sin(th), color=ART, lw=2.6)
ax.plot(6 + 3.6 * np.cos(th), 5.3 + 3.6 * np.sin(th), color=ART, lw=2.0, ls="--")
save_art(fig, "art_overfit.png")

fig, ax = canvas()                                            # code / lab
ax.add_patch(FancyBboxPatch((0.8, 1.2), 10.4, 8.2, boxstyle="round,pad=0.2", color=ART, fill=False, lw=2.6))
for i, w in enumerate([6, 8.5, 4, 7, 5.5, 8]):
    ax.plot([1.8, 1.8 + w], [8.2 - i * 1.15, 8.2 - i * 1.15], color=ART, lw=3, solid_capstyle="round")
save_art(fig, "art_code.png")

fig, ax = canvas()                                            # summary: check list
for i in range(4):
    y = 8.2 - i * 2.2
    ax.add_patch(FancyBboxPatch((1.0, y), 1.3, 1.3, boxstyle="round,pad=0.08", color=ART, fill=False, lw=2.6))
    ax.plot([1.25, 1.6, 2.1], [y + 0.65, y + 0.3, y + 1.05], color=ART, lw=3)
    ax.plot([3.2, 10.8], [y + 0.65, y + 0.65], color=ART, lw=2.6)
save_art(fig, "art_summary.png")

# ------------------------------------------------------------------ why not linear regression
size = np.array([1, 1.5, 2, 2.5, 3.4, 4.0, 4.6, 5.2])
lab = np.array([0, 0, 0, 0, 1, 1, 1, 1])
fig, axs = plt.subplots(1, 2, figsize=(11, 4.0), sharey=True)
for ax, extra, title in [(axs[0], False, "8 tumours: the line works"), (axs[1], True, "Add one large tumour: the line tilts")]:
    s, l = (np.r_[size, 15.0], np.r_[lab, 1]) if extra else (size, lab)
    ax.scatter(s[l == 0], l[l == 0], s=70, facecolors="none", edgecolors=TEAL, lw=2, label="benign (0)")
    ax.scatter(s[l == 1], l[l == 1], s=80, marker="x", color=CRIMSON, lw=2.4, label="malignant (1)")
    a, b = np.polyfit(s, l, 1)
    xs = np.linspace(0, 16, 100)
    ax.plot(xs, a * xs + b, color=INK, lw=1.8)
    ax.axhline(0.5, color=GREY, ls=":", lw=1.2)
    cut = (0.5 - b) / a
    ax.axvline(cut, color=AMBER, lw=2)
    ax.text(cut + 0.2, -0.32, f"threshold {cut:.1f}", color=AMBER, fontsize=12)
    ax.set_title(title, fontsize=14, color=INK)
    ax.set_xlabel("tumour size (cm)")
    ax.set_ylim(-0.45, 1.45)
    ax.set_xlim(0, 16)
axs[0].set_ylabel("y")
axs[0].legend(frameon=False, loc="upper left", fontsize=11)
save(fig, "linear_fails.png")

# ------------------------------------------------------------------ sigmoid
fig, ax = plt.subplots(figsize=(6.2, 4.2))
z = np.linspace(-8, 8, 400)
ax.plot(z, sig(z), color=CRIMSON, lw=2.8)
ax.axhline(0.5, color=GREY, ls=":", lw=1)
ax.axvline(0, color=GREY, ls=":", lw=1)
for zz in (-4, -2, 0, 2, 4):
    ax.scatter(zz, sig(zz), color=INK, zorder=3, s=30)
    ax.annotate(f"{sig(zz):.3f}", (zz, sig(zz)), textcoords="offset points", xytext=(6, -14 if zz > 0 else 6), fontsize=11)
ax.set_xlabel("z = θᵀx")
ax.set_ylabel("g(z)")
ax.set_ylim(-0.05, 1.08)
save(fig, "sigmoid.png")

# ------------------------------------------------------------------ boundaries (Andrew Ng's two examples, redrawn)
fig, axs = plt.subplots(1, 2, figsize=(11, 4.6))
ax = axs[0]
pos = np.array([[2.2, 2.6], [2.6, 2.2], [3, 2.8], [2.4, 3.2], [3.3, 2.2], [2.9, 1.7], [1.9, 3.0], [3.4, 3.1]])
neg = np.array([[0.4, 0.5], [0.8, 1.2], [1.2, 0.6], [0.5, 1.6], [1.5, 1.1], [0.9, 0.3], [1.6, 0.4], [0.3, 2.2]])
ax.scatter(*pos.T, marker="x", color=CRIMSON, s=70, lw=2.2, label="y = 1")
ax.scatter(*neg.T, facecolors="none", edgecolors=TEAL, s=60, lw=2, label="y = 0")
xs = np.linspace(0, 3.6, 10)
ax.plot(xs, 3 - xs, color=INK, lw=2)
ax.fill_between(xs, 3 - xs, 4, color=CRIMSON, alpha=0.06)
ax.text(2.7, 0.15, "x₁ + x₂ = 3", fontsize=13)
ax.set_title("θ = [−3, 1, 1]: a straight line", fontsize=14, color=INK)
ax.set_xlim(0, 3.6), ax.set_ylim(0, 3.6), ax.set_aspect("equal")
ax.set_xlabel("x₁"), ax.set_ylabel("x₂")
ax.legend(frameon=False, loc="upper left", fontsize=11)
ax = axs[1]
ang = rng.uniform(0, 2 * np.pi, 40)
rr = np.r_[rng.uniform(0, 0.8, 20), rng.uniform(1.25, 1.8, 20)]
P = np.column_stack([rr * np.cos(ang), rr * np.sin(ang)])
inside = rr < 1
ax.scatter(*P[inside].T, facecolors="none", edgecolors=TEAL, s=55, lw=2, label="y = 0")
ax.scatter(*P[~inside].T, marker="x", color=CRIMSON, s=65, lw=2.2, label="y = 1")
t = np.linspace(0, 2 * np.pi, 200)
ax.plot(np.cos(t), np.sin(t), color=INK, lw=2)
ax.text(0.55, -1.15, "x₁² + x₂² = 1", fontsize=13)
ax.set_title("θ = [−1, 0, 0, 1, 1] on x₁², x₂²: a circle", fontsize=14, color=INK)
ax.set_xlim(-2, 2), ax.set_ylim(-2, 2), ax.set_aspect("equal")
ax.set_xlabel("x₁"), ax.set_ylabel("x₂")
save(fig, "boundaries.png")

# ------------------------------------------------------------------ cost curves
fig, ax = plt.subplots(figsize=(6.2, 4.2))
h = np.linspace(0.001, 0.999, 400)
ax.plot(h, -np.log(h), color=CRIMSON, lw=2.6, label="y = 1:  −log(h)")
ax.plot(h, -np.log(1 - h), color=TEAL, lw=2.6, label="y = 0:  −log(1 − h)")
for hv in (0.9, 0.1):
    ax.scatter(hv, -np.log(hv), color=CRIMSON, zorder=3)
    ax.annotate(f"{-np.log(hv):.2f}", (hv, -np.log(hv)), textcoords="offset points", xytext=(-10, 8), fontsize=12, color=CRIMSON)
ax.set_ylim(0, 5)
ax.set_xlabel("prediction h_θ(x)")
ax.set_ylabel("cost")
ax.legend(frameon=False, loc="upper center")
save(fig, "cost_curves.png")

# ------------------------------------------------------------------ convex vs non-convex J on real data
d1 = np.loadtxt(DEMO / "ex2data1.txt", delimiter=",")
Xr, yr = d1[:, :2], d1[:, 2]
mu, sd = Xr.mean(0), Xr.std(0)
Xs = np.column_stack([np.ones(len(yr)), (Xr - mu) / sd])
th_best = np.array([1.718, 3.993, 3.725])
ws = np.linspace(-12, 20, 300)
ce, se = [], []
for w in ws:
    t_ = th_best.copy()
    t_[1] = w
    hh = np.clip(sig(Xs @ t_), 1e-12, 1 - 1e-12)
    ce.append(-np.mean(yr * np.log(hh) + (1 - yr) * np.log(1 - hh)))
    se.append(np.mean((hh - yr) ** 2) / 2)
fig, axs = plt.subplots(1, 2, figsize=(11, 3.9))
axs[0].plot(ws, se, color=GREY, lw=2.4)
axs[0].set_title("Squared error with the sigmoid: non-convex, flat tails", fontsize=13.5, color=INK)
axs[1].plot(ws, ce, color=CRIMSON, lw=2.4)
axs[1].set_title("Log-loss: convex, one minimum", fontsize=13.5, color=INK)
for ax in axs:
    ax.set_xlabel("θ₁ (other θ fixed at their best values)")
axs[0].set_ylabel("J(θ)")
save(fig, "convexity.png")

# ------------------------------------------------------------------ ex2data1 scatter + boundary
theta = np.load(DEMO / "theta_part1.npy")
fig, ax = plt.subplots(figsize=(6.2, 5.0))
ax.scatter(*Xr[yr == 1].T, marker="+", color=CRIMSON, s=70, lw=2, label="Admitted")
ax.scatter(*Xr[yr == 0].T, facecolors=AMBER, edgecolors="#9A6A1E", s=40, label="Not admitted")
save(fig, "ex2_scatter.png") if False else None
xs = np.array([28, 102])
ax.plot(xs, -(theta[0] + theta[1] * xs) / theta[2], color=INK, lw=2, label="decision boundary")
ax.scatter(45, 85, marker="*", s=260, color=TEAL, zorder=4, label="new student (45, 85): P = 0.776")
ax.set_xlabel("Exam 1 score")
ax.set_ylabel("Exam 2 score")
ax.set_xlim(28, 102), ax.set_ylim(28, 102)
ax.legend(frameon=False, fontsize=11, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
save(fig, "ex2_boundary.png")

fig, ax = plt.subplots(figsize=(6.2, 5.0))
ax.scatter(*Xr[yr == 1].T, marker="+", color=CRIMSON, s=70, lw=2, label="Admitted")
ax.scatter(*Xr[yr == 0].T, facecolors=AMBER, edgecolors="#9A6A1E", s=40, label="Not admitted")
ax.set_xlabel("Exam 1 score")
ax.set_ylabel("Exam 2 score")
ax.legend(frameon=False, fontsize=12, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
save(fig, "ex2_scatter.png")

hist = np.load(DEMO / "gd_history.npy")
fig, ax = plt.subplots(figsize=(6.2, 4.2))
ax.plot(np.arange(1, len(hist) + 1), hist, color=CRIMSON, lw=2.4)
ax.axhline(0.2035, color=GREY, ls=":", lw=1.2)
ax.text(250, 0.215, "minimum 0.2035", color=GREY, fontsize=12)
ax.set_xlabel("iteration")
ax.set_ylabel("J(θ)")
ax.set_xscale("log")
save(fig, "gd_curve.png")

# learning-rate comparison
fig, ax = plt.subplots(figsize=(6.2, 4.2))
for a, col in [(0.01, GREY), (0.1, AMBER), (1.0, CRIMSON), (8.0, TEAL)]:
    t_, hs = np.zeros(3), []
    for _ in range(100):
        t_ = t_ - a * Xs.T @ (sig(Xs @ t_) - yr) / len(yr)
        hh = np.clip(sig(Xs @ t_), 1e-12, 1 - 1e-12)
        hs.append(-np.mean(yr * np.log(hh) + (1 - yr) * np.log(1 - hh)))
    ax.plot(np.arange(1, 101), hs, color=col, lw=2.2, label=f"α = {a}")
ax.set_xlabel("iteration")
ax.set_ylabel("J(θ)")
ax.set_ylim(0, 0.75)
ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(1.0, 1.0))
save(fig, "alpha_compare.png")


# ------------------------------------------------------------------ ex2data2 with three lambdas
def map_feature(a, b, degree=6):
    cols = [np.ones_like(a)]
    for i in range(1, degree + 1):
        for j in range(i + 1):
            cols.append(a ** (i - j) * b ** j)
    return np.column_stack(cols)


d2 = np.loadtxt(DEMO / "ex2data2.txt", delimiter=",")
u = np.linspace(-1, 1.5, 300)
U, V = np.meshgrid(u, u)
G = map_feature(U.ravel(), V.ravel())
fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
for ax, lam, title in zip(axs, (0, 1, 100), ("λ = 0: overfits (91.5%)", "λ = 1: just right (83.1%)", "λ = 100: underfits (61.0%)")):
    th = np.load(DEMO / f"theta_lambda_{lam}.npy")
    ax.scatter(*d2[d2[:, 2] == 1, :2].T, marker="+", color=CRIMSON, s=40, lw=1.6)
    ax.scatter(*d2[d2[:, 2] == 0, :2].T, facecolors=AMBER, edgecolors="#9A6A1E", s=22)
    ax.contour(U, V, (G @ th).reshape(U.shape), levels=[0], colors=INK, linewidths=2)
    ax.set_title(title, fontsize=14, color=INK)
    ax.set_xlim(-1, 1.5), ax.set_ylim(-0.9, 1.3)
    ax.set_xlabel("Microchip test 1")
axs[0].set_ylabel("Microchip test 2")
save(fig, "ex2_lambdas.png")

fig, ax = plt.subplots(figsize=(6.2, 5.0))
ax.scatter(*d2[d2[:, 2] == 1, :2].T, marker="+", color=CRIMSON, s=60, lw=2, label="Accepted (y = 1)")
ax.scatter(*d2[d2[:, 2] == 0, :2].T, facecolors=AMBER, edgecolors="#9A6A1E", s=35, label="Rejected (y = 0)")
ax.set_xlabel("Microchip test 1")
ax.set_ylabel("Microchip test 2")
ax.legend(frameon=False, fontsize=12, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
ax.set_ylim(-0.9, 1.4)
save(fig, "ex2_chips.png")

# ------------------------------------------------------------------ one-vs-all on three made-up classes
from sklearn.linear_model import LogisticRegression  # noqa: E402

cent = np.array([[1.0, 4.0], [4.0, 4.2], [2.5, 1.2]])
Xm = np.vstack([rng.normal(c, 0.55, (25, 2)) for c in cent])
ym = np.repeat([0, 1, 2], 25)
fig, axs = plt.subplots(1, 4, figsize=(13, 3.4))
gx = np.linspace(-0.5, 5.5, 200)
GX, GY = np.meshgrid(gx, gx)
cols = [CRIMSON, TEAL, AMBER]
mk = ["^", "s", "o"]
for k in range(3):
    ax = axs[k]
    clf = LogisticRegression().fit(Xm, (ym == k).astype(int))
    pr = clf.predict_proba(np.c_[GX.ravel(), GY.ravel()])[:, 1].reshape(GX.shape)
    ax.contourf(GX, GY, pr, levels=[0.5, 1], colors=[cols[k]], alpha=0.12)
    ax.contour(GX, GY, pr, levels=[0.5], colors=[cols[k]], linewidths=2)
    for j in range(3):
        ax.scatter(*Xm[ym == j].T, marker=mk[j], s=22, color=cols[j] if j == k else "#BBBBBB")
    ax.set_title(f"h⁽{k + 1}⁾: class {k + 1} vs rest", fontsize=13, color=INK)
ax = axs[3]
clfs = [LogisticRegression().fit(Xm, (ym == k).astype(int)) for k in range(3)]
P = np.stack([c.predict_proba(np.c_[GX.ravel(), GY.ravel()])[:, 1] for c in clfs]).argmax(0).reshape(GX.shape)
ax.contourf(GX, GY, P, levels=[-0.5, 0.5, 1.5, 2.5], colors=cols, alpha=0.15)
for j in range(3):
    ax.scatter(*Xm[ym == j].T, marker=mk[j], s=22, color=cols[j])
ax.set_title("Pick the largest h⁽ⁱ⁾", fontsize=13, color=INK)
for ax in axs:
    ax.set_xticks([]), ax.set_yticks([])
save(fig, "one_vs_all.png")

# ------------------------------------------------------------------ fit types (under / right / over) in classification
fig, axs = plt.subplots(1, 3, figsize=(12, 3.6))
ang = rng.uniform(0, 2 * np.pi, 60)
rr = np.r_[rng.uniform(0, 1.0, 30), rng.uniform(1.0, 1.9, 30)]
P = np.column_stack([rr * np.cos(ang) * 1.2, rr * np.sin(ang)])
yy = (rr < 1).astype(int)
flip = rng.choice(60, 5, replace=False)
yy[flip] = 1 - yy[flip]
gx = np.linspace(-2.6, 2.6, 300)
GX, GY = np.meshgrid(gx, gx)
for ax, deg, C, title in zip(axs, (1, 2, 8), (1e3, 1e3, 1e6), ("Underfit: high bias", "Just right", "Overfit: high variance")):
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures, StandardScaler
    clf = make_pipeline(PolynomialFeatures(deg), StandardScaler(), LogisticRegression(C=C, max_iter=20000)).fit(P, yy)
    Z = clf.decision_function(np.c_[GX.ravel(), GY.ravel()]).reshape(GX.shape)
    ax.contour(GX, GY, Z, levels=[0], colors=INK, linewidths=2)
    ax.scatter(*P[yy == 1].T, facecolors="none", edgecolors=TEAL, s=30, lw=1.6)
    ax.scatter(*P[yy == 0].T, marker="x", color=CRIMSON, s=30, lw=1.8)
    ax.set_title(title, fontsize=14, color=INK)
    ax.set_xticks([]), ax.set_yticks([])
    ax.set_xlim(-2.6, 2.6), ax.set_ylim(-2.2, 2.2)
save(fig, "fit_types.png")

# ------------------------------------------------------------------ ROC for ex2data1
from sklearn.metrics import roc_auc_score, roc_curve  # noqa: E402

ph = sig(np.column_stack([np.ones(len(yr)), Xr]) @ theta)
fpr, tpr, thr = roc_curve(yr, ph)
auc = roc_auc_score(yr, ph)
fig, ax = plt.subplots(figsize=(5.4, 4.6))
ax.plot(fpr, tpr, color=CRIMSON, lw=2.6, label=f"logistic regression, AUC = {auc:.3f}")
ax.plot([0, 1], [0, 1], color=GREY, ls=":", label="random guess, AUC = 0.5")
ax.set_xlabel("false-positive rate")
ax.set_ylabel("true-positive rate (recall)")
ax.legend(frameon=False, loc="lower right", fontsize=11)
save(fig, "roc.png")
print("AUC", round(auc, 3))
for t_ in (0.3, 0.5, 0.7):
    pr = (ph >= t_).astype(int)
    tp = int(((pr == 1) & (yr == 1)).sum()); fp = int(((pr == 1) & (yr == 0)).sum())
    fn = int(((pr == 0) & (yr == 1)).sum())
    print(f"threshold {t_}: precision {tp / (tp + fp):.3f} recall {tp / (tp + fn):.3f} TP {tp} FP {fp} FN {fn}")
print("figs:", sorted(p.name for p in F.iterdir()))
