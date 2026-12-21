"""
OpenDSS model of the 25PR602 Lab 4 feeder, written in Python (OpenDSSDirect.py).

    11 kV grid -> 250 kVA, 11/0.4 kV Dyn11 transformer -> 400 V feeder
    6 line sections L1 ... L6 (60 m each), one load LD1 ... LD6 at buses B1 ... B6
    Relay at bus LV: measures phase-A voltage (L-N) and phase-A current of line L1

Functions
    build_feeder(grid_pu, load_mult, pf)  create the circuit (optionally with new loading)
    solve()                               run a snapshot power flow / fault study
    relay_reading()                       (V_A in volts, I_A in amps) seen by the relay
    inject_fault(bus, kind, r)            add a short-circuit fault: 'A-G', 'A-B', 'A-B-G', 'A-B-C'
    open_conductor(line, phase=1)         break one conductor of a line
    bus_voltages()                        phase-A voltage at every LV bus (for plotting)

Requirements:  pip install opendssdirect.py
"""
import opendssdirect as dss

N_SECTIONS = 6
SECTION_KM = 0.06
LOAD_KW = [45, 35, 40, 30, 35, 25]          # rated load at B1 ... B6 (total 210 kW)
BUSES = ["LV"] + [f"B{i}" for i in range(1, N_SECTIONS + 1)]


def build_feeder(grid_pu=1.0, load_mult=1.0, pf=0.9, load_scale=None):
    """Create the feeder. load_scale: optional list of 6 per-load multipliers (random variation)."""
    cmd = dss.Text.Command
    cmd("clear")
    cmd("new circuit.Feeder basekv=11 pu=1.0 phases=3 bus1=SRC MVAsc3=250 MVAsc1=200")
    cmd("new transformer.TX phases=3 windings=2 buses=[SRC LV] conns=[delta wye] "
        "kvs=[11 0.4] kvas=[250 250] %r=1.2 xhl=4.5")
    cmd("new linecode.LV nphases=3 r1=0.206 x1=0.080 r0=0.618 x0=0.240 units=km")
    for i in range(1, N_SECTIONS + 1):
        cmd(f"new line.L{i} bus1={BUSES[i - 1]} bus2=B{i} linecode=LV length={SECTION_KM} units=km")
    for i, kw in enumerate(LOAD_KW, start=1):
        cmd(f"new load.LD{i} bus1=B{i} phases=3 kv=0.4 kw={kw} pf=0.9 model=1")
    cmd("set voltagebases=[11 0.4]")
    cmd("calcvoltagebases")

    cmd(f"vsource.source.pu={grid_pu}")
    scale = load_scale or [1.0] * N_SECTIONS
    for i in range(1, N_SECTIONS + 1):
        cmd(f"load.LD{i}.kw={LOAD_KW[i - 1] * load_mult * scale[i - 1]:.2f}")
        cmd(f"load.LD{i}.pf={pf if isinstance(pf, (int, float)) else pf[i - 1]:.3f}")


def solve():
    dss.Text.Command("set mode=snap")
    dss.Solution.Solve()
    return dss.Solution.Converged()


def relay_reading():
    """Phase-A voltage (L-N, V) at bus LV and phase-A current (A) in line L1."""
    dss.Circuit.SetActiveBus("LV")
    va = dss.Bus.VMagAngle()[0]
    dss.Circuit.SetActiveElement("Line.L1")
    ia = dss.CktElement.CurrentsMagAng()[0]
    return va, ia


def inject_fault(bus="B4", kind="A-G", r=0.1):
    """Add a short-circuit fault at a bus. kind: 'A-G', 'A-B', 'A-B-G' or 'A-B-C'."""
    cmd = dss.Text.Command
    if kind == "A-G":
        cmd(f"new fault.F phases=1 bus1={bus}.1 bus2={bus}.0 r={r}")
    elif kind == "A-B":
        cmd(f"new fault.F phases=1 bus1={bus}.1 bus2={bus}.2 r={r}")
    elif kind == "A-B-G":
        cmd(f"new fault.F phases=2 bus1={bus}.1.2 bus2={bus}.0.0 r={r}")
    elif kind == "A-B-C":
        cmd(f"new fault.F phases=3 bus1={bus} r={r}")
    else:
        raise ValueError(f"unknown fault type {kind}")


def open_conductor(line="L1", phase=1):
    """Break one conductor (phase 1 = A) at the receiving end of a line."""
    dss.Text.Command(f"open line.{line} term=2 cond={phase}")


def bus_voltages():
    """Phase-A voltage (V, L-N) at LV, B1 ... B6."""
    out = {}
    for b in BUSES:
        dss.Circuit.SetActiveBus(b)
        out[b] = dss.Bus.VMagAngle()[0]
    return out
