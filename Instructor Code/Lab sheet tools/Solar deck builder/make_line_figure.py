"""Concept figure: the best straight line through sunlight vs power (one input), for the beginner deck."""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.linear_model import LinearRegression  # noqa: E402

S = Path(sys.argv[1])
data = pd.read_csv(S / "solar_pv_hourly.csv").sample(400, random_state=3)
m = LinearRegression().fit(data[["Irradiance_W_m2"]], data["PV_Power_kW"])
xs = pd.DataFrame({"Irradiance_W_m2": [0, 1050]})

fig, ax = plt.subplots(figsize=(7, 4.6))
ax.scatter(data["Irradiance_W_m2"], data["PV_Power_kW"], s=10, color="#5DA9B8", alpha=0.7, label="Recorded hours")
ax.plot(xs["Irradiance_W_m2"], m.predict(xs), color="#E9A23B", lw=3, label="Best straight line")
ax.annotate(f"power ≈ {m.coef_[0]:.4f} × sunlight {m.intercept_:+.2f}", xy=(600, m.predict(pd.DataFrame({'Irradiance_W_m2': [600]}))[0]),
            xytext=(80, 8.6), fontsize=12, color="#0F5F6E", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#0F5F6E"))
ax.set_xlabel("Sunlight (W/m²)", fontsize=12)
ax.set_ylabel("PV power (kW)", fontsize=12)
ax.legend(loc="lower right", fontsize=11)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(S / "figs_simple" / "line_concept.png", dpi=170)
print("coef", m.coef_[0], "intercept", m.intercept_)
