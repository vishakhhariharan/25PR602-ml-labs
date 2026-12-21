"""
OpenDSS Beginner's Guide - 24-hour (daily) simulation of Example_Feeder.dss
with load and solar profiles, monitors and an energy meter.

Requirements:  pip install opendssdirect.py matplotlib
Usage:         python daily_simulation.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
import opendssdirect as dss

DSS_FILE = Path(__file__).with_name("Example_Feeder.dss")

COMMANDS = """
New Loadshape.Res npts=24 interval=1 mult=(0.35 0.30 0.28 0.27 0.30 0.40 0.60 0.75 0.70 0.65 0.62 0.60 0.58 0.57 0.60 0.68 0.80 0.95 1.00 0.98 0.90 0.75 0.55 0.42)
New Loadshape.Solar npts=24 interval=1 mult=(0 0 0 0 0 0 0.05 0.20 0.40 0.60 0.80 0.95 1.00 0.95 0.80 0.60 0.40 0.20 0.05 0 0 0 0 0)
Batchedit Load..* daily=Res
Generator.DG.enabled=no
PVSystem.PV.daily=Solar
PVSystem.PV.irradiance=1
New Monitor.P_L1 element=Line.L1 terminal=1 mode=1 ppolar=no
New Monitor.V_B3 element=Line.L3 terminal=2 mode=0
New Energymeter.EM1 element=Line.L1 terminal=1
Set mode=daily stepsize=1h number=24
Solve
"""

if __name__ == "__main__":
    dss.Text.Command(f'compile "{DSS_FILE}"')
    for line in COMMANDS.strip().splitlines():
        dss.Text.Command(line)
    print("Converged:", dss.Solution.Converged())

    dss.Monitors.Name("P_L1")
    hours = dss.Monitors.dblHour()
    p_feeder = [a + b + c for a, b, c in zip(dss.Monitors.Channel(1), dss.Monitors.Channel(3), dss.Monitors.Channel(5))]
    dss.Monitors.Name("V_B3")
    v_b3 = dss.Monitors.Channel(1)                       # phase-A voltage magnitude at B3

    dss.Meters.Name("EM1")
    reg = dict(zip(dss.Meters.RegisterNames(), dss.Meters.RegisterValues()))
    print("Energy delivered by feeder : %.1f kWh" % reg["kWh"])
    print("Peak demand                : %.1f kW" % reg["Max kW"])
    print("Energy losses              : %.2f kWh" % reg["Zone Losses kWh"])

    fig, ax = plt.subplots(2, 1, figsize=(9, 6), sharex=True)
    ax[0].plot(hours, p_feeder, "o-")
    ax[0].set_ylabel("Feeder power (kW)")
    ax[0].set_title("24-hour simulation – feeder power and voltage at B3")
    ax[0].grid(True)
    ax[1].plot(hours, v_b3, "s-", color="tab:red")
    ax[1].set_ylabel("Voltage at B3 (V)")
    ax[1].set_xlabel("Hour")
    ax[1].grid(True)
    plt.tight_layout()
    plt.savefig("daily_results.png", dpi=150)
    plt.show()
