"""Write the OpenDSS fault-injection demo notebook."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("<h1 align='center' style='color:purple'>Fault Injection in a Distribution Feeder using OpenDSS</h1>\n\n"
   "This notebook shows how the Lab 4 dataset is produced: we build a 400 V feeder in OpenDSS from Python, "
   "inject short-circuit and open-conductor faults, and record what the relay at the feeder head sees.\n\n"
   "<img src='feeder_sld.png' width='900'>\n\n"
   "The feeder model is in **feeder_model.py** (keep it in the same folder). "
   "Install OpenDSS for Python with `pip install opendssdirect.py`.")

code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import opendssdirect as dss
import feeder_model as fm

print('OpenDSS version:', dss.Basic.Version())""")

md("<h3 style='color:purple'>Step 1: Build the feeder and run a normal power flow</h3>")
code("""fm.build_feeder()          # rated load (210 kW), pf 0.9, grid at 1.0 pu
fm.solve()
v, i = fm.relay_reading()
print(f'Relay reading (normal):  V_A = {v:.1f} V,  I_A = {i:.1f} A')""")
code("""# summary of the circuit
print('Total power from grid: %.1f kW, %.1f kvar' % tuple(-x for x in dss.Circuit.TotalPower()))
print('Losses: %.2f kW' % (dss.Circuit.Losses()[0] / 1000))""")
code("""def plot_profile(volts, title):
    plt.bar(volts.keys(), volts.values(), color='tab:blue')
    plt.ylim(min(volts.values()) * 0.95 - 5, 245)
    plt.axhline(230 * 0.94, color='red', ls='--', label='-6 % limit')
    plt.ylabel('Phase-A voltage (V)')
    plt.title(title)
    plt.legend()
    plt.show()

plot_profile(fm.bus_voltages(), 'Voltage profile – normal operation')""")

md("<h3 style='color:purple'>Step 2: Inject a single line-to-ground fault</h3>\n"
   "Phase A to ground at bus **B4**, fault resistance **Rf = 0.1 Ω**. A fault is just another OpenDSS element: "
   "`New Fault.F phases=1 bus1=B4.1 bus2=B4.0 r=0.1`.")
code("""fm.build_feeder()
fm.inject_fault(bus='B4', kind='A-G', r=0.1)
fm.solve()
v_f, i_f = fm.relay_reading()
print(f'Relay reading (A-G fault at B4): V_A = {v_f:.1f} V,  I_A = {i_f:.1f} A')
print(f'Current increased {i_f / i:.1f} times, voltage dropped by {v - v_f:.1f} V')

# all three phase currents in line L1
dss.Circuit.SetActiveElement('Line.L1')
print('L1 phase currents (A):', np.round(dss.CktElement.CurrentsMagAng()[0:6:2], 1))""")
code("""plot_profile(fm.bus_voltages(), 'Voltage profile – A-G fault at B4 (Rf = 0.1 Ω)')""")

md("<h3 style='color:purple'>Step 3: Effect of fault location</h3>\nA bolted (Rf = 0.01 Ω) A-G fault at each bus in turn.")
code("""rows = []
for k in range(1, 7):
    fm.build_feeder()
    fm.inject_fault(bus=f'B{k}', kind='A-G', r=0.01)
    fm.solve()
    v_k, i_k = fm.relay_reading()
    rows.append({'Fault bus': f'B{k}', 'Distance (m)': 60 * k, 'Relay V_A (V)': round(v_k, 1), 'Relay I_A (A)': round(i_k, 1)})
loc = pd.DataFrame(rows)
loc""")
code("""plt.plot(loc['Distance (m)'], loc['Relay I_A (A)'], 'o-')
plt.xlabel('Distance of fault from relay (m)')
plt.ylabel('Fault current seen by relay (A)')
plt.title('Fault current decreases with distance')
plt.grid(True)
plt.show()""")

md("<h3 style='color:purple'>Step 4: Effect of fault resistance</h3>\nA-G fault at B3 with Rf from 0.005 Ω to 1 Ω.")
code("""rf_values = np.geomspace(0.005, 1.0, 12)
rf_rows = []
for rf in rf_values:
    fm.build_feeder()
    fm.inject_fault(bus='B3', kind='A-G', r=rf)
    fm.solve()
    rf_rows.append(fm.relay_reading())
rf_rows = np.array(rf_rows)

fig, ax1 = plt.subplots()
ax1.semilogx(rf_values, rf_rows[:, 1], 'o-', color='tab:red')
ax1.set_xlabel('Fault resistance Rf (Ω)')
ax1.set_ylabel('Relay current I_A (A)', color='tab:red')
ax2 = ax1.twinx()
ax2.semilogx(rf_values, rf_rows[:, 0], 's--', color='tab:blue')
ax2.set_ylabel('Relay voltage V_A (V)', color='tab:blue')
plt.title('High-resistance faults look almost like normal load')
plt.show()""")

md("<h3 style='color:purple'>Step 5: Different fault types</h3>")
code("""rows = []
for kind in ['A-G', 'A-B', 'A-B-G', 'A-B-C']:
    fm.build_feeder()
    fm.inject_fault(bus='B4', kind=kind, r=0.05)
    fm.solve()
    v_k, i_k = fm.relay_reading()
    dss.Circuit.SetActiveElement('Line.L1')
    ia, ib, ic = dss.CktElement.CurrentsMagAng()[0:6:2]
    rows.append({'Fault type': kind, 'V_A (V)': round(v_k, 1), 'I_A (A)': round(ia, 1),
                 'I_B (A)': round(ib, 1), 'I_C (A)': round(ic, 1)})
pd.DataFrame(rows)""")

md("<h3 style='color:purple'>Step 6: Open-conductor (broken conductor) fault</h3>\n"
   "Phase A of a line is opened: `Open Line.L1 term=2 cond=1`. The relay current collapses while the voltage rises slightly.")
code("""rows = []
for line in ['L1', 'L2', 'L4']:
    fm.build_feeder()
    fm.open_conductor(line)
    fm.solve()
    v_k, i_k = fm.relay_reading()
    rows.append({'Open conductor in': line, 'Relay V_A (V)': round(v_k, 1), 'Relay I_A (A)': round(i_k, 1)})
pd.DataFrame(rows)""")
md("Notice that an open conductor further down the feeder (L4) leaves a relay current that looks like a "
   "normal light load – this is why open-conductor faults are hard to detect from V and I alone.")

md("<h3 style='color:purple'>Step 7: Generate a small dataset</h3>\n"
   "Repeat many simulations with random loading, fault type, fault location and fault resistance, "
   "and store each relay reading as one row. (The full 600-row Lab 4 dataset is created the same way by "
   "`generate_line_fault_data.py`.)")
code("""rng = np.random.default_rng(0)
data = []
for condition, n in {'Normal': 40, 'Overload': 10, 'Short circuit': 20, 'Open conductor': 10}.items():
    for _ in range(n):
        mult = rng.uniform(1.1, 1.6) if condition == 'Overload' else rng.uniform(0.1, 1.0)
        fm.build_feeder(grid_pu=rng.uniform(0.98, 1.04), load_mult=mult, pf=rng.uniform(0.85, 0.98))
        if condition == 'Short circuit':
            fm.inject_fault(bus=f'B{rng.integers(1, 7)}', kind=rng.choice(['A-G', 'A-B', 'A-B-G', 'A-B-C']),
                            r=rng.uniform(0.005, 0.4))
        elif condition == 'Open conductor':
            fm.open_conductor(f'L{rng.integers(1, 3)}')
        fm.solve()
        v_k, i_k = fm.relay_reading()
        data.append({'Voltage_V': round(v_k, 1), 'Current_A': round(i_k, 1), 'Condition': condition,
                     'Fault': int(condition in ('Short circuit', 'Open conductor'))})
demo = pd.DataFrame(data)
demo.head(10)""")
code("""colors = {'Normal': 'green', 'Overload': 'orange', 'Short circuit': 'red', 'Open conductor': 'purple'}
for cond, grp in demo.groupby('Condition'):
    plt.scatter(grp.Voltage_V, grp.Current_A.clip(lower=1), color=colors[cond], label=cond)
plt.yscale('log')
plt.xlabel('Relay voltage V_A (V)')
plt.ylabel('Relay current I_A (A, log scale)')
plt.title('Simulated relay measurements')
plt.legend()
plt.show()""")
code("""demo.to_csv('demo_fault_data.csv', index=False)
print('Saved demo_fault_data.csv with', len(demo), 'rows')""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
