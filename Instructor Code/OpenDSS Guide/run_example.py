"""
OpenDSS Beginner's Guide - run Example_Feeder.dss from Python and print the main results.

Requirements:  pip install opendssdirect.py pandas
Usage:         python run_example.py
"""
from pathlib import Path

import opendssdirect as dss
import pandas as pd

DSS_FILE = Path(__file__).with_name("Example_Feeder.dss")


def solve_case(dg_on=True, pv_on=True, cap_on=True):
    dss.Text.Command(f'compile "{DSS_FILE}"')
    if not dg_on:
        dss.Text.Command("Generator.DG.enabled=no")
    if not pv_on:
        dss.Text.Command("PVSystem.PV.enabled=no")
    if not cap_on:
        dss.Text.Command("Capacitor.C1.enabled=no")
    dss.Solution.Solve()
    return dss.Solution.Converged()


def bus_voltages():
    """Average phase-to-neutral voltage (V) and per-unit voltage of every bus."""
    rows = []
    for name in dss.Circuit.AllBusNames():
        dss.Circuit.SetActiveBus(name)
        mags = dss.Bus.VMagAngle()[0::2]
        rows.append({"Bus": name.upper(), "kV base (L-N)": round(dss.Bus.kVBase(), 3),
                     "V avg (V)": round(sum(mags) / len(mags), 1),
                     "V (pu)": round(sum(dss.Bus.puVmagAngle()[0::2]) / len(mags), 4)})
    return pd.DataFrame(rows)


def summary():
    p, q = dss.Circuit.TotalPower()
    loss_kw = dss.Circuit.Losses()[0] / 1000
    return {"Grid supply (kW)": round(-p, 1), "Grid supply (kvar)": round(-q, 1), "Losses (kW)": round(loss_kw, 2)}


if __name__ == "__main__":
    solve_case()
    print("Converged:", dss.Solution.Converged())
    print(bus_voltages().to_string(index=False))
    print(summary())

    # element powers
    for el in ["Generator.DG", "PVSystem.PV", "Capacitor.C1", "Load.LD3"]:
        dss.Circuit.SetActiveElement(el)
        pw = dss.CktElement.Powers()
        n = len(pw) // 2 // dss.CktElement.NumTerminals()
        print(f"{el:14s} P = {sum(pw[0:2 * n:2]):8.2f} kW   Q = {sum(pw[1:2 * n:2]):8.2f} kvar")

    # compare cases
    rows = []
    for label, kw in [("Loads only", dict(dg_on=False, pv_on=False, cap_on=False)),
                      ("+ Capacitor", dict(dg_on=False, pv_on=False, cap_on=True)),
                      ("+ Capacitor + PV", dict(dg_on=False, pv_on=True, cap_on=True)),
                      ("+ Capacitor + PV + DG", dict(dg_on=True, pv_on=True, cap_on=True))]:
        solve_case(**kw)
        v = bus_voltages().set_index("Bus")
        rows.append({"Case": label, "V at B3 (V)": v.loc["B3", "V avg (V)"], **summary()})
    print(pd.DataFrame(rows).to_string(index=False))

    # fault at B3
    solve_case()
    dss.Text.Command("New Fault.F1 phases=1 bus1=B3.1 bus2=B3.0 r=0.05")
    dss.Solution.Solve()
    dss.Circuit.SetActiveElement("Line.L1")
    ia, ib, ic = dss.CktElement.CurrentsMagAng()[0:6:2]
    print(f"A-G fault at B3 (Rf=0.05): L1 currents A={ia:.0f} B={ib:.0f} C={ic:.0f} A")
    dss.Circuit.SetActiveBus("B3")
    print("B3 voltages during fault (V):", [round(x, 1) for x in dss.Bus.VMagAngle()[0::2]])
