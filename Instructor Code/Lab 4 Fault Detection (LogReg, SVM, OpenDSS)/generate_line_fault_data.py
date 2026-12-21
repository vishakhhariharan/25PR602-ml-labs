"""
Generate a fault-detection dataset for a 400 V (230 V phase-to-neutral) distribution feeder using OpenDSS.

Test system (built in feeder_model.py; the same feeder is also given as Feeder_400V.dss)
    11 kV grid  ->  250 kVA, 11/0.4 kV Dyn11 transformer  ->  400 V feeder with 6 line sections (B1 ... B6)
    A load is connected at every node. A protection relay at the feeder head (bus LV) measures
    the RMS voltage (phase A to neutral) and the RMS current of phase A.

Each row of the dataset is one OpenDSS snapshot power-flow / fault study:
    Voltage_V : RMS phase-A voltage at the relay (V)
    Current_A : RMS phase-A current at the relay (A)
    Condition : operating condition that was simulated
    Fault     : 0 = Normal (normal load, overload), 1 = Fault (short circuit, open conductor)

Conditions simulated (random loading, power factor, grid voltage and fault location in every case)
    Normal load     : load multiplier 0.1 - 1.0
    Overload        : load multiplier 1.1 - 1.6
    Short circuit   : A-G, A-B, A-B-G or 3-phase fault at a random bus, fault resistance 0.005 - 0.4 ohm
    Open conductor  : phase A of a random line section is opened (broken conductor)

A small measurement error (PT 0.5 %, CT 1 %) is added to every reading.

Requirements:  pip install opendssdirect.py pandas numpy   (keep feeder_model.py in the same folder)
Usage:         python generate_line_fault_data.py      -> writes line_fault_data.csv
"""
import numpy as np
import pandas as pd

import feeder_model as fm

RNG = np.random.default_rng(42)


def simulate(condition):
    grid_pu = RNG.uniform(0.98, 1.04)
    pf = RNG.uniform(0.85, 0.98)
    load_mult = RNG.uniform(1.1, 1.6) if condition == "Overload" else RNG.uniform(0.1, 1.0)
    scale, pfs = [], []
    for _ in range(fm.N_SECTIONS):                 # every load gets its own random variation
        scale.append(RNG.uniform(0.8, 1.2))
        pfs.append(pf * RNG.uniform(0.98, 1.0))
    fm.build_feeder(grid_pu, load_mult, pf=pfs, load_scale=scale)

    if condition == "Short circuit":
        bus = f"B{RNG.integers(1, fm.N_SECTIONS + 1)}"
        kind = RNG.choice(["A-G", "A-B", "A-B-G", "A-B-C"])
        fm.inject_fault(bus, kind, r=RNG.uniform(0.005, 0.4))
    elif condition == "Open conductor":
        fm.open_conductor(f"L{RNG.integers(1, 3)}")   # broken conductor on the main trunk (L1 or L2)

    if not fm.solve():
        return None
    va, ia = fm.relay_reading()
    va *= 1 + RNG.normal(0, 0.005)            # PT error
    ia *= 1 + RNG.normal(0, 0.01)             # CT error
    return {"Voltage_V": round(va, 1), "Current_A": round(ia, 1), "Condition": condition,
            "Fault": int(condition in ("Short circuit", "Open conductor"))}


def make_dataset(counts=None):
    counts = counts or {"Normal": 320, "Overload": 80, "Short circuit": 140, "Open conductor": 60}
    rows = []
    for condition, n in counts.items():
        while sum(r["Condition"] == condition for r in rows) < n:
            row = simulate(condition)
            if row:
                rows.append(row)
    return pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)


if __name__ == "__main__":
    data = make_dataset()
    data.to_csv("line_fault_data.csv", index=False)
    print(data.head())
    print("\n", data.groupby("Condition")[["Voltage_V", "Current_A"]].describe().round(1).T)
    print("\nSaved line_fault_data.csv with", len(data), "rows")
