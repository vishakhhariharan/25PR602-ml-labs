"""
Generate a fault-detection dataset for a 400 V (230 V phase-to-neutral) distribution feeder using OpenDSS.

Test system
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

Requirements:  pip install opendssdirect.py pandas numpy
Usage:         python generate_line_fault_data.py      -> writes line_fault_data.csv
"""
import numpy as np
import pandas as pd
import opendssdirect as dss

RNG = np.random.default_rng(42)
N_SECTIONS = 6
LOAD_KW = [45, 35, 40, 30, 35, 25]          # rated load at buses B1 ... B6 (total 210 kW)

FEEDER = f"""
clear
new circuit.feeder basekv=11 pu=1.0 phases=3 bus1=SRC MVAsc3=250 MVAsc1=200
new transformer.TX phases=3 windings=2 buses=[SRC LV] conns=[delta wye] kvs=[11 0.4] kvas=[250 250] %r=1.2 xhl=4.5
new linecode.LV nphases=3 r1=0.206 x1=0.080 r0=0.618 x0=0.240 units=km
""" + "\n".join(
    f"new line.L{i} bus1={'LV' if i == 1 else f'B{i - 1}'} bus2=B{i} linecode=LV length=0.06 units=km"
    for i in range(1, N_SECTIONS + 1)
) + "\n" + "\n".join(
    f"new load.LD{i} bus1=B{i} phases=3 kv=0.4 kw={kw} pf=0.9 model=1"
    for i, kw in enumerate(LOAD_KW, start=1)
) + """
set voltagebases=[11 0.4]
calcvoltagebases
"""


def build_feeder(grid_pu, load_mult, pf):
    for line in FEEDER.strip().splitlines():
        dss.Text.Command(line)
    dss.Text.Command(f"vsource.source.pu={grid_pu}")
    for i in range(1, N_SECTIONS + 1):
        # every load gets its own random variation around the system loading
        kw = LOAD_KW[i - 1] * load_mult * RNG.uniform(0.8, 1.2)
        dss.Text.Command(f"load.LD{i}.kw={kw:.2f}")
        dss.Text.Command(f"load.LD{i}.pf={pf * RNG.uniform(0.98, 1.0):.3f}")


def relay_reading():
    """Phase-A voltage (L-N) at bus LV and phase-A current in line L1."""
    dss.Circuit.SetActiveBus("LV")
    va = dss.Bus.VMagAngle()[0]
    dss.Circuit.SetActiveElement("Line.L1")
    ia = dss.CktElement.CurrentsMagAng()[0]
    return va, ia


def simulate(condition):
    grid_pu = RNG.uniform(0.98, 1.04)
    pf = RNG.uniform(0.85, 0.98)
    load_mult = RNG.uniform(1.1, 1.6) if condition == "Overload" else RNG.uniform(0.1, 1.0)
    build_feeder(grid_pu, load_mult, pf)

    if condition == "Short circuit":
        bus = f"B{RNG.integers(1, N_SECTIONS + 1)}"
        kind = RNG.choice(["A-G", "A-B", "A-B-G", "A-B-C"])
        r = RNG.uniform(0.005, 0.4)
        if kind == "A-G":
            dss.Text.Command(f"new fault.F phases=1 bus1={bus}.1 bus2={bus}.0 r={r}")
        elif kind == "A-B":
            dss.Text.Command(f"new fault.F phases=1 bus1={bus}.1 bus2={bus}.2 r={r}")
        elif kind == "A-B-G":
            dss.Text.Command(f"new fault.F phases=2 bus1={bus}.1.2 bus2={bus}.0.0 r={r}")
        else:
            dss.Text.Command(f"new fault.F phases=3 bus1={bus} r={r}")
    elif condition == "Open conductor":
        section = RNG.integers(1, 3)          # broken conductor on the main trunk (L1 or L2)
        dss.Text.Command(f"open line.L{section} term=2 cond=1")

    dss.Text.Command("set mode=snap")
    dss.Solution.Solve()
    if not dss.Solution.Converged():
        return None
    va, ia = relay_reading()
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
