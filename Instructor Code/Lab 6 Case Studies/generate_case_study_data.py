"""
Generate the six electrical-engineering datasets used in 25PR602 Lab 6 (ML case studies).

    A  solar_pv_power.csv         Linear Regression   - PV output from irradiance and temperature
    B  transformer_dga.csv        Decision Tree       - transformer fault type from dissolved gases
    C  consumer_load_profiles.csv K-Means             - grouping consumers by their load profile
    D  motor_failure.csv          Logistic Regression - induction motor failure within 30 days
    E  power_quality_events.csv   SVM                 - power quality disturbance classification
    F  substation_hourly_load.csv Neural Network      - day-ahead hourly load forecasting

Every dataset is synthetic but follows the engineering relationship of the application, with
realistic ranges and measurement noise.

Requirements:  pip install numpy pandas
Usage:         python generate_case_study_data.py      -> writes the six CSV files
"""
import numpy as np
import pandas as pd

RNG = np.random.default_rng(2026)


# --------------------------------------------------------------------------------------------
# A. Solar PV output (5 kW rooftop plant)
# --------------------------------------------------------------------------------------------
def solar_pv(n=500):
    g = RNG.uniform(50, 1050, n)                                   # plane-of-array irradiance, W/m2
    t_amb = RNG.uniform(20, 38, n)                                 # ambient temperature, C
    t_mod = t_amb + (45 - 20) / 800 * g + RNG.normal(0, 1.5, n)    # NOCT model, NOCT = 45 C
    p_dc = 5.0 * g / 1000 * (1 - 0.004 * (t_mod - 25))             # -0.4 %/C temperature coefficient
    p_ac = np.clip(0.96 * p_dc + RNG.normal(0, 0.08, n), 0, None)  # inverter efficiency 96 %
    return pd.DataFrame({"Irradiance_Wm2": g.round(0), "Ambient_Temp_C": t_amb.round(1),
                         "Module_Temp_C": t_mod.round(1), "AC_Power_kW": p_ac.round(3)})


# --------------------------------------------------------------------------------------------
# B. Dissolved Gas Analysis (gas patterns follow IEC 60599 fault signatures)
# --------------------------------------------------------------------------------------------
def _lognormal(lo, hi, n):
    """log-uniform values between lo and hi (gas levels spread over decades)."""
    return np.exp(RNG.uniform(np.log(lo), np.log(hi), n))


def transformer_dga():
    spec = {  # (n, H2, CH4, C2H6, C2H4, C2H2) ranges in ppm - incipient faults overlap the normal range
        "Normal":            (160, (15, 150), (10, 120), (10, 90), (5, 80), (0.1, 3)),
        "Partial Discharge": (60, (120, 2000), (10, 150), (5, 60), (1, 30), (0.1, 5)),
        "Thermal Fault":     (100, (30, 300), (50, 600), (20, 250), (60, 900), (0.5, 15)),
        "Arcing":            (80, (100, 1200), (30, 350), (10, 90), (40, 450), (8, 450)),
    }
    parts = []
    for label, (n, *ranges) in spec.items():
        cols = [_lognormal(lo, hi, n) for lo, hi in ranges]
        df = pd.DataFrame(dict(zip(["H2_ppm", "CH4_ppm", "C2H6_ppm", "C2H4_ppm", "C2H2_ppm"], cols)))
        df["Fault_Type"] = label
        parts.append(df)
    df = pd.concat(parts, ignore_index=True)
    gas = df.columns[:5]
    df[gas] = (df[gas] * RNG.normal(1, 0.05, (len(df), 5))).round(1)   # lab measurement error
    return df.sample(frac=1, random_state=1).reset_index(drop=True)


# --------------------------------------------------------------------------------------------
# C. Consumer load profiles from smart meters (one row per consumer)
# --------------------------------------------------------------------------------------------
def consumer_profiles():
    spec = {  # n, daily energy kWh, load factor, peak hour range
        "Residential": (120, (5, 15), (0.28, 0.45), (19, 22)),
        "Commercial":  (80, (40, 120), (0.45, 0.62), (11, 15)),
        "Industrial":  (60, (400, 1200), (0.70, 0.90), (9, 17)),
        "Night-shift industry": (40, (150, 500), (0.60, 0.80), (0, 4)),
    }
    parts = []
    for label, (n, (e_lo, e_hi), (lf_lo, lf_hi), (h_lo, h_hi)) in spec.items():
        energy = _lognormal(e_lo, e_hi, n)
        lf = RNG.uniform(lf_lo, lf_hi, n)
        peak = energy / 24 / lf                                    # load factor = average / peak
        hour = RNG.integers(h_lo, h_hi + 1, n)
        parts.append(pd.DataFrame({"Daily_Energy_kWh": energy.round(2), "Peak_Demand_kW": peak.round(2),
                                   "Load_Factor": lf.round(3), "Peak_Hour": hour, "Actual_Category": label}))
    df = pd.concat(parts, ignore_index=True).sample(frac=1, random_state=2).reset_index(drop=True)
    df.insert(0, "Consumer_ID", [f"C{i:03d}" for i in range(1, len(df) + 1)])
    return df


# --------------------------------------------------------------------------------------------
# D. Induction motor condition monitoring
# --------------------------------------------------------------------------------------------
def motor_failure(n=500):
    vib = RNG.gamma(2.2, 1.6, n).clip(0.3, 14)                     # vibration velocity, mm/s RMS (ISO 10816)
    temp = RNG.normal(85, 18, n).clip(45, 150)                     # winding temperature, C (class F: 155 C)
    load = RNG.uniform(40, 120, n)                                 # % of rated load
    hours = RNG.uniform(0, 60000, n)                               # running hours since overhaul
    z = -13.0 + 0.85 * vib + 0.075 * temp + 0.025 * load + 0.00003 * hours
    fail = RNG.random(n) < 1 / (1 + np.exp(-z))
    return pd.DataFrame({"Vibration_mm_s": vib.round(2), "Winding_Temp_C": temp.round(1),
                         "Load_pct": load.round(1), "Running_Hours": hours.round(0),
                         "Failure_30d": fail.astype(int)})


# --------------------------------------------------------------------------------------------
# E. Power quality events: synthesise 50 Hz waveforms and extract features
# --------------------------------------------------------------------------------------------
FS, F0, CYCLES = 3200, 50, 10
SPC = FS // F0                                                     # 64 samples per cycle


def _waveform(kind):
    t = np.arange(CYCLES * SPC) / FS
    amp = np.full(t.size, RNG.uniform(0.94, 1.06))
    v = np.sin(2 * np.pi * F0 * t)
    if kind in ("Sag", "Swell", "Interruption"):
        depth = {"Sag": RNG.uniform(0.1, 0.9), "Swell": RNG.uniform(1.1, 1.8),
                 "Interruption": RNG.uniform(0.0, 0.1)}[kind]
        dur = RNG.uniform(0.5, 8) * SPC                            # 0.5 - 8 cycles, any start point
        start = RNG.integers(SPC // 2, int(CYCLES * SPC - dur))
        amp[start:int(start + dur)] = depth
    v = amp * v
    # background distortion that is present in every supply (THD up to about 5 %)
    harm = {3: RNG.uniform(0, 0.035), 5: RNG.uniform(0, 0.03), 7: RNG.uniform(0, 0.015)}
    if kind == "Harmonics":
        harm = {3: RNG.uniform(0.03, 0.15), 5: RNG.uniform(0.02, 0.10), 7: RNG.uniform(0.0, 0.05)}
    for h, mag in harm.items():
        v += mag * np.sin(2 * np.pi * h * F0 * t + RNG.uniform(0, 2 * np.pi))
    return v + RNG.normal(0, 0.005, t.size)


def _features(v):
    rms_cycle = np.sqrt((v.reshape(CYCLES, SPC) ** 2).mean(axis=1))
    spec = np.abs(np.fft.rfft(v)) / v.size
    fund = spec[CYCLES]                                            # 50 Hz bin
    harmonics = spec[[CYCLES * h for h in range(2, 16)]]
    return {"RMS_Min_pu": rms_cycle.min() * np.sqrt(2), "RMS_Max_pu": rms_cycle.max() * np.sqrt(2),
            "THD_pct": 100 * np.sqrt((harmonics ** 2).sum()) / fund,
            "Crest_Factor": np.abs(v).max() / np.sqrt((v ** 2).mean()),
            "Event_Duration_cycles": int(((rms_cycle * np.sqrt(2) < 0.9) | (rms_cycle * np.sqrt(2) > 1.1)).sum())}


def power_quality(n_per_class=100):
    rows = []
    for kind in ["Normal", "Sag", "Swell", "Harmonics", "Interruption"]:
        for _ in range(n_per_class):
            f = _features(_waveform(kind))
            rows.append({k: round(x, 4) if isinstance(x, float) else x for k, x in f.items()} | {"Event": kind})
    return pd.DataFrame(rows).sample(frac=1, random_state=3).reset_index(drop=True)


def example_waveforms():
    """One example waveform of each event (for plotting in the lab)."""
    t = np.arange(CYCLES * SPC) / FS
    data = {"Time_s": t.round(6)}
    for kind in ["Normal", "Sag", "Swell", "Harmonics", "Interruption"]:
        data[kind] = _waveform(kind).round(4)
    return pd.DataFrame(data)


# --------------------------------------------------------------------------------------------
# F. Hourly load of a 110/11 kV substation for one year
# --------------------------------------------------------------------------------------------
def substation_load():
    idx = pd.date_range("2025-01-01", periods=8760, freq="h")
    hour, dow, doy = idx.hour.values, idx.dayofweek.values, idx.dayofyear.values
    temp = (29 + 3.5 * np.sin(2 * np.pi * (doy - 60) / 365)           # warmest in April-May
            + 3.0 * np.sin(2 * np.pi * (hour - 9) / 24) + RNG.normal(0, 0.8, idx.size))
    daily = (0.75 + 0.18 * np.exp(-((hour - 10) / 2.5) ** 2)          # morning peak
             + 0.30 * np.exp(-((hour - 20) / 2.0) ** 2)               # evening peak
             - 0.12 * np.exp(-((hour - 3.5) / 2.5) ** 2))             # night valley
    weekly = np.where(dow == 6, 0.88, np.where(dow == 5, 0.95, 1.0))
    holidays = RNG.choice(np.unique(doy), 12, replace=False)
    is_holiday = np.isin(doy, holidays).astype(int)
    noise = np.zeros(idx.size)
    for i in range(1, idx.size):                                       # AR(1) random variation
        noise[i] = 0.8 * noise[i - 1] + RNG.normal(0, 0.6)
    # air-conditioning load: grows faster than linearly with temperature and mainly in the afternoon/evening
    ac_use = np.exp(-((hour - 17) / 4.5) ** 2) + 0.25
    cooling = 0.5 * np.clip(temp - 26, 0, None) ** 1.6 * ac_use
    load = 55 * daily * weekly * (1 - 0.15 * is_holiday) + cooling + noise
    return pd.DataFrame({"Datetime": idx, "Hour": hour, "Day_of_Week": dow, "Month": idx.month,
                         "Is_Holiday": is_holiday, "Temperature_C": temp.round(1), "Load_MW": load.round(2)})


if __name__ == "__main__":
    outputs = {
        "solar_pv_power.csv": solar_pv(),
        "transformer_dga.csv": transformer_dga(),
        "consumer_load_profiles.csv": consumer_profiles(),
        "motor_failure.csv": motor_failure(),
        "power_quality_events.csv": power_quality(),
        "power_quality_example_waveforms.csv": example_waveforms(),
        "substation_hourly_load.csv": substation_load(),
    }
    for name, df in outputs.items():
        df.to_csv(name, index=False)
        print(f"{name:40s} {df.shape[0]:5d} rows x {df.shape[1]} columns")
