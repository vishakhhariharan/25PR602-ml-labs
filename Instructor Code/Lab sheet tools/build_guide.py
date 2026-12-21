"""Build 'OpenDSS Beginner's Guide.docx' (python-docx)."""
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).parent
ACCENT = RGBColor(0x1F, 0x4E, 0x79)
CODE_BG = "F2F2F2"
HEAD_BG = "D9E2F3"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.2))
sec.top_margin, sec.bottom_margin = Cm(2.0), Cm(2.0)

st = doc.styles
st["Normal"].font.name = "Calibri"
st["Normal"].font.size = Pt(11)
st["Normal"].paragraph_format.space_after = Pt(6)
for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 11.5)):
    s = st[name]
    s.font.name = "Calibri"
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = ACCENT
    s.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rpr = s.element.get_or_add_rPr()
    fonts = rpr.find(qn("w:rFonts"))
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        rpr.append(fonts)
    for att in ("w:ascii", "w:hAnsi", "w:cs"):
        fonts.set(qn(att), "Calibri")
    for att in ("w:asciiTheme", "w:hAnsiTheme"):
        if fonts.get(qn(att)) is not None:
            del fonts.attrib[qn(att)]
    s.paragraph_format.space_before = Pt(14 if name == "Heading 1" else 10)
    s.paragraph_format.space_after = Pt(6)


# ------------------------------------------------------------------ helpers
def shade(element, color):
    pr = element.get_or_add_pPr() if hasattr(element, "get_or_add_pPr") else element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    pr.append(shd)


def rich(p, text):
    """**bold** and `code` inline markup."""
    import re
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        if part.startswith("**"):
            p.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(10)
        else:
            p.add_run(part)
    return p


def para(text, style=None, align=None):
    p = doc.add_paragraph(style=style)
    rich(p, text)
    if align:
        p.alignment = align
    return p


def bullets(items):
    for it in items:
        para(it, style="List Bullet")


def h(text, level):
    return doc.add_heading(text, level=level)


def code(text, caption=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.left_indent = Cm(0.3)
    p.paragraph_format.line_spacing = 1.0
    lines = text.strip("\n").splitlines()
    for i, line in enumerate(lines):
        r = p.add_run(line)
        r.font.name = "Consolas"
        r.font.size = Pt(9)
        r._element.rPr.rFonts.set(qn("w:hAnsi"), "Consolas")
        if i < len(lines) - 1:
            r.add_break()
    shade(p._p, CODE_BG)
    border = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    for k, v in (("w:val", "single"), ("w:sz", "18"), ("w:space", "6"), ("w:color", "1F4E79")):
        left.set(qn(k), v)
    border.append(left)
    p._p.get_or_add_pPr().append(border)
    if caption:
        c = doc.add_paragraph()
        r = c.add_run(caption)
        r.italic = True
        r.font.size = Pt(9)


def table(rows, widths, header=True, font=10):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Cm(widths[j])
            cell.paragraphs[0].text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            rich(p, str(val))
            for r in p.runs:
                r.font.size = Pt(font)
                if i == 0 and header:
                    r.bold = True
            if i == 0 and header:
                shade(cell._tc, HEAD_BG)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def figure(path, caption, width_cm=16.5):
    doc.add_picture(str(path), width=Cm(width_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption)
    r.italic = True
    r.font.size = Pt(9.5)


def note(text, label="Note"):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.3)
    r = p.add_run(f"{label}: ")
    r.bold = True
    r.font.color.rgb = ACCENT
    rich(p, text)
    shade(p._p, "EAF1FB")


def field(paragraph, instr):
    r = paragraph.add_run()
    for kind, txt in (("begin", None), (None, instr), ("separate", None), ("text", "Right-click and choose Update Field to show the table of contents."), ("end", None)):
        if kind in ("begin", "separate", "end"):
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r._r.append(fc)
        elif kind == "text":
            t = OxmlElement("w:t")
            t.text = txt
            r._r.append(t)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)


def page_number_footer():
    f = sec.footer.paragraphs[0]
    f.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = f.add_run("OpenDSS Beginner's Guide  |  25PR602  |  Page ")
    run.font.size = Pt(9)
    r = f.add_run()
    r.font.size = Pt(9)
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            r._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)


page_number_footer()

# ------------------------------------------------------------------ title page
for _ in range(5):
    doc.add_paragraph()
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("OpenDSS")
r.bold, r.font.size, r.font.color.rgb = True, Pt(40), ACCENT
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("A Beginner's Guide to Distribution System Modelling")
r.font.size, r.font.color.rgb = Pt(20), ACCENT
doc.add_paragraph()
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Sources • Transformers • Lines • Loads • Generators • PV Systems • Capacitors\n"
              "Power Flow • Daily Simulation • Fault Studies • Python (OpenDSSDirect.py)")
r.font.size = Pt(12)
for _ in range(8):
    doc.add_paragraph()
for line, size, bold in (("25PR602 Machine Learning and Artificial Intelligence", 12, True),
                         ("M.Tech Power and Energy (Smart Grids and Electric Vehicles)", 11, False),
                         ("Department of Electrical and Electronics Engineering", 11, False),
                         ("Amrita Vishwa Vidyapeetham, Amritapuri Campus", 11, False),
                         ("", 11, False),
                         ("Prepared by: Vishakh K H, Assistant Professor", 11, False),
                         ("October 2026", 11, False)):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(line)
    r.font.size, r.bold = Pt(size), bold
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

h("Contents", 1)
field(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ------------------------------------------------------------------ 1
h("1. Introduction", 1)
h("1.1 What is OpenDSS?", 2)
para("**OpenDSS** (Open Distribution System Simulator) is a free, open-source power system simulation program "
     "developed by the **Electric Power Research Institute (EPRI)**. It is designed mainly for **electric "
     "distribution systems** and is widely used in research and by utilities for:")
bullets([
    "Power flow (load flow) studies – voltages, currents, power and losses",
    "Integration studies of distributed generation, rooftop PV, batteries and EV chargers",
    "Time-series (daily / yearly) simulations with load and generation profiles",
    "Short-circuit and fault studies",
    "Voltage regulation, capacitor and regulator control, harmonics and many more",
])
para("A circuit in OpenDSS is described with a simple **text script**. Every component (source, line, load, "
     "generator …) is created with one command, and the circuit is solved with the `Solve` command. "
     "The same scripts can also be driven from **Python**, which makes OpenDSS an excellent tool for "
     "generating data for machine learning studies.")
h("1.2 Installation", 2)
table([
    ["Option", "How to install", "Used for"],
    ["OpenDSS program (Windows)", "Download the installer from the official OpenDSS page on SourceForge "
                                   "(search “OpenDSS EPRI”) and install it", "Writing scripts in the OpenDSS editor, "
                                                                            "clicking Compile / Solve, viewing reports"],
    ["Python interface", "`pip install opendssdirect.py`", "Running OpenDSS from Python / Jupyter "
                                                           "(used in this course)"],
], [4.0, 7.0, 5.6])
para("Check the Python installation:")
code("""import opendssdirect as dss
print(dss.Basic.Version())""")

h("1.3 The example used in this guide", 2)
para("All examples in this guide build up one small distribution feeder: an 11 kV grid supplies a 250 kVA, "
     "11/0.4 kV transformer that feeds a 400 V feeder with three line sections, four loads, a diesel generator, "
     "a 30 kWp rooftop PV system and a capacitor bank. The complete script is **Example_Feeder.dss** "
     "(Section 7).")
figure(HERE / "example_sld.png", "Figure 1: Single line diagram of the example feeder")

# ------------------------------------------------------------------ 2
h("2. OpenDSS Script Basics", 1)
h("2.1 Command syntax", 2)
para("Every component is created with the **New** command:")
code("New  <Class>.<Name>  property1=value1  property2=value2 ...")
code("""New Load.LD1  bus1=B1  phases=3  kv=0.4  kw=60  pf=0.9""", "Example: a 60 kW, 3-phase load called LD1 connected to bus B1")
table([
    ["Syntax", "Meaning"],
    ["`!`", "Comment – everything after ! on the line is ignored"],
    ["`~`", "Continuation – the line continues the previous command"],
    ["`New Class.Name ...`", "Create a new element"],
    ["`Edit Class.Name prop=value` or `Class.Name.prop=value`", "Change a property of an existing element"],
    ["`Set option=value`", "Set a solution option, e.g. `Set mode=snap`"],
    ["`Clear`", "Delete the existing circuit (always the first line of a script)"],
    ["`Solve`", "Solve the circuit"],
    ["`Show ...`", "Display results (voltages, currents, powers, losses)"],
], [7.0, 9.6])
note("OpenDSS is **not case-sensitive**: `New Load.LD1` and `new load.ld1` are the same. "
     "Property values that contain spaces are written in brackets, e.g. `buses=[SRC LV]`.")

h("2.2 Buses and nodes", 2)
para("A **bus** is a connection point. Each bus has **nodes** numbered 1, 2, 3 for phases A, B, C and "
     "**0 for ground** (neutral). You do not create buses – they are created automatically when an element "
     "refers to them.")
table([
    ["Bus specification", "Meaning"],
    ["`bus1=B1`", "Phases 1, 2, 3 of bus B1 (same as B1.1.2.3)"],
    ["`bus1=B1.1`", "Only phase A of bus B1 – used for single-phase elements"],
    ["`bus1=B1.1.2`", "Phases A and B of bus B1"],
    ["`bus2=B1.0`", "Ground node of bus B1 (used for faults to ground)"],
], [5.0, 11.6])

h("2.3 Voltages, units and per-unit", 2)
bullets([
    "`kv` is the **line-to-line** voltage for 2- and 3-phase elements, and the **line-to-neutral** voltage for "
    "single-phase elements (e.g. 0.4 kV for a 3-phase load, 0.23 kV for a single-phase load).",
    "Powers are given in **kW, kvar and kVA**; impedances in **ohms** (or ohms per unit length).",
    "`Set voltagebases=[11 0.4]` followed by `Calcvoltagebases` tells OpenDSS the base voltages, so that "
    "voltages can be reported in **per unit (pu)**.",
])
h("2.4 Structure of a script", 2)
code("""Clear                         ! 1. start a new circuit
New Circuit.MyFeeder ...      ! 2. circuit + source (must be the first element)
New Transformer....           ! 3. power delivery elements: transformers, lines
New Line....
New Load....                  ! 4. power conversion elements: loads, generators, PV
New Generator....
Set voltagebases=[11 0.4]     ! 5. voltage bases
Calcvoltagebases
Solve                         ! 6. solve
Show Voltages LN Nodes        ! 7. results""")

# ------------------------------------------------------------------ 3
h("3. Modelling the Components", 1)
h("3.1 Circuit and source (Vsource)", 2)
para("`New Circuit` creates the circuit and automatically adds a voltage source called **Vsource.Source**, "
     "which represents the upstream grid as a Thevenin equivalent.")
code("New Circuit.Example  basekv=11  pu=1.0  phases=3  bus1=SRC  MVAsc3=250  MVAsc1=200")
table([
    ["Property", "Meaning", "Example"],
    ["basekv", "Line-to-line base voltage (kV)", "11"],
    ["pu", "Operating voltage in per unit", "1.0"],
    ["bus1", "Bus where the source is connected", "SRC"],
    ["MVAsc3, MVAsc1", "3-phase and single-phase short-circuit level of the grid (MVA) – sets the source impedance", "250, 200"],
    ["angle", "Voltage angle (degrees)", "0"],
], [3.6, 9.8, 3.2])
para("To change the grid voltage later: `Vsource.Source.pu=1.03`")

h("3.2 Transformer", 2)
code("""New Transformer.TX  phases=3  windings=2  buses=[SRC LV]  conns=[delta wye]
~ kvs=[11 0.4]  kvas=[250 250]  %r=1.2  xhl=4.5""")
table([
    ["Property", "Meaning"],
    ["windings", "Number of windings (2 for a normal distribution transformer)"],
    ["buses", "Bus of each winding – [HV bus  LV bus]"],
    ["conns", "Connection of each winding – delta or wye (star)"],
    ["kvs", "Rated line-to-line voltage of each winding (kV)"],
    ["kvas", "Rated power of each winding (kVA)"],
    ["%r", "Winding resistance in % (on the transformer rating)"],
    ["xhl", "Leakage reactance between HV and LV windings in %"],
    ["tap / taps", "Tap position in pu, e.g. `taps=[1.0 1.025]`"],
], [3.6, 13.0])

h("3.3 Lines and linecodes", 2)
para("A **Linecode** stores the impedance per unit length of a conductor type. Many lines can use the same linecode.")
code("""New Linecode.LV  nphases=3  r1=0.206  x1=0.080  r0=0.618  x0=0.240  units=km
New Line.L1  bus1=LV  bus2=B1  linecode=LV  length=100  units=m""")
table([
    ["Property", "Meaning"],
    ["r1, x1", "Positive-sequence resistance and reactance per unit length (Ω/km here)"],
    ["r0, x0", "Zero-sequence resistance and reactance – used for earth faults and unbalanced loads"],
    ["c1, c0", "Positive / zero-sequence capacitance (nF per unit length) – important for long or cable lines"],
    ["bus1, bus2", "Sending-end and receiving-end bus"],
    ["length, units", "Length of the line and its unit (m, km, ft, mi)"],
], [3.6, 13.0])
note("Instead of a linecode you can give r1, x1, r0, x0 directly in the Line command. "
     "Short connections can be modelled with `New Line.SW bus1=A bus2=B switch=yes`.", "Tip")

h("3.4 Loads", 2)
code("""New Load.LD1   bus1=B1    phases=3  kv=0.4   kw=60  pf=0.90  model=1
New Load.HOUSE bus1=B3.1  phases=1  kv=0.23  kw=5   pf=0.95  model=1   ! single-phase""")
table([
    ["Property", "Meaning"],
    ["kw, pf  (or kw, kvar  or kva, pf)", "Active power and power factor of the load. A positive pf means lagging (inductive)"],
    ["phases, kv", "Number of phases and rated voltage (L-L for 3-phase, L-N for 1-phase)"],
    ["conn", "wye (default) or delta"],
    ["model", "Load model – how the load changes with voltage (table below)"],
    ["vminpu, vmaxpu", "Below vminpu (default 0.95) or above vmaxpu (default 1.05) the load changes to constant impedance"],
    ["daily / yearly", "Name of a load shape for time-series simulation"],
], [5.4, 11.2])
table([
    ["model", "Type", "Behaviour"],
    ["1", "Constant power (PQ)", "P and Q stay constant when the voltage changes (default)"],
    ["2", "Constant impedance (Z)", "P and Q vary with V²"],
    ["5", "Constant current (I)", "P and Q vary with V"],
    ["8", "ZIP", "Mix of Z, I and P, defined with the ZIPV property"],
], [1.6, 4.6, 10.4])
note("In the example, LD3 is rated 70 kW but OpenDSS reports 69.4 kW. The voltage at B3 is 0.948 pu, below the "
     "default `vminpu=0.95`, so the constant-power load is automatically treated as constant impedance. "
     "Set `vminpu=0.85` if you want the load to stay constant-power at lower voltages.")

h("3.5 Generators", 2)
para("A **Generator** models a synchronous generator (e.g. a diesel generator or a small hydro unit) as a "
     "power injection.")
code("New Generator.DG  bus1=B2  phases=3  kv=0.4  kw=40  pf=0.9  model=1")
table([
    ["Property", "Meaning"],
    ["kw, pf  (or kw, kvar)", "Active power output and power factor (positive pf = supplying vars)"],
    ["kva", "Rating of the generator"],
    ["model", "1 = constant P and Q (default);  3 = constant P with voltage control (PV bus)"],
    ["kv", "Rated voltage (L-L for 3-phase)"],
    ["minkvar, maxkvar", "Reactive power limits for model 3"],
    ["dispmode / daily", "Dispatch mode or daily shape for time-series studies"],
], [4.6, 12.0])
code("""! voltage-controlled generator (PV bus): tries to hold 1.0 pu within its kvar limits
New Generator.G2  bus1=B2  kv=0.4  kw=40  model=3  kvar=0  minkvar=-30  maxkvar=30
Generator.G2.Vpu=1.0""")
para("If the generator reaches `maxkvar` before the voltage reaches the set point, it stays at the limit and the "
     "voltage remains below Vpu – in the example it supplies its full 30 kvar and B2 only reaches about 0.96 pu.")

h("3.6 PV systems", 2)
para("The **PVSystem** element models a solar PV array with its inverter. Its output depends on the "
     "irradiance and the array temperature.")
code("New PVSystem.PV  bus1=B3  phases=3  kv=0.4  kVA=30  Pmpp=30  irradiance=0.8  pf=1  %cutin=0.1  %cutout=0.1")
table([
    ["Property", "Meaning"],
    ["Pmpp", "Array power at maximum power point at 1 kW/m² and 25 °C (kW)"],
    ["kVA", "Inverter rating (kVA)"],
    ["irradiance", "Present irradiance in kW/m² (0.8 means 800 W/m²) → output ≈ 0.8 × 30 = 24 kW"],
    ["pf", "Inverter power factor (1 = only active power)"],
    ["%cutin, %cutout", "Inverter switches on / off at this % of its rating"],
    ["daily, Temperature, P-TCurve", "Irradiance shape, panel temperature and its effect for time-series studies"],
], [4.6, 12.0])

h("3.7 Capacitors", 2)
code("New Capacitor.C1  bus1=B3  phases=3  kv=0.4  kvar=30")
para("The rated **kvar** is delivered at rated voltage. The actual output varies with V² – in the example the "
     "30 kvar bank gives 27 kvar because the bus voltage is 0.948 pu. A capacitor can be switched automatically "
     "with a **CapControl** element (by voltage, kvar, current or time).")

# ------------------------------------------------------------------ 4
h("4. Solving the Circuit and Reading Results", 1)
h("4.1 Snapshot power flow", 2)
code("""Set voltagebases=[11 0.4]
Calcvoltagebases
Set mode=snap          ! single power flow at the present load level
Solve""")
para("The most useful report commands:")
table([
    ["Command", "Shows"],
    ["`Show Voltages LN Nodes`", "Line-to-neutral voltage (V and pu) at every node"],
    ["`Show Currents Elements`", "Current in every element"],
    ["`Show Powers kVA Elements`", "kW and kvar flowing in every element"],
    ["`Show Losses`", "Losses in every element and the total"],
    ["`Show Summary`", "Total power, losses, solution status"],
    ["`Plot Profile`", "Voltage profile along the feeder (OpenDSS program)"],
    ["`Export Voltages`", "Save results to a CSV file"],
], [6.0, 10.6])

h("4.2 Daily (time-series) simulation", 2)
para("A **Loadshape** is a list of multipliers (one per hour here). The load kW is multiplied by the value of "
     "the shape at each time step. A **Monitor** records quantities of an element at every step, and an "
     "**EnergyMeter** totals energy and losses.")
code("""New Loadshape.Res npts=24 interval=1 mult=(0.35 0.30 0.28 0.27 0.30 0.40 0.60 0.75 0.70 0.65 0.62 0.60
~ 0.58 0.57 0.60 0.68 0.80 0.95 1.00 0.98 0.90 0.75 0.55 0.42)
New Loadshape.Solar npts=24 interval=1 mult=(0 0 0 0 0 0 0.05 0.20 0.40 0.60 0.80 0.95 1.00 0.95 0.80
~ 0.60 0.40 0.20 0.05 0 0 0 0 0)
Batchedit Load..* daily=Res          ! give all loads the same shape
PVSystem.PV.daily=Solar
PVSystem.PV.irradiance=1
New Monitor.P_L1 element=Line.L1 terminal=1 mode=1 ppolar=no   ! mode=1: powers
New Monitor.V_B3 element=Line.L3 terminal=2 mode=0             ! mode=0: voltages and currents
New Energymeter.EM1 element=Line.L1 terminal=1
Set mode=daily stepsize=1h number=24
Solve
Export Monitors P_L1                 ! writes a CSV file""")
figure(HERE / "daily_results.png", "Figure 2: Results of the 24-hour simulation (generator switched off)", 14.5)
para("The feeder demand falls at midday when the PV output is high, and the voltage at B3 is lowest during the "
     "evening peak (about 210 V). For this day the energy meter reports **2,533 kWh** delivered, a peak demand "
     "of **184 kW** and **70.8 kWh** of losses.")

# ------------------------------------------------------------------ 5
h("5. Fault Studies", 1)
para("A short circuit is added with the **Fault** element – a resistance connected between nodes. After adding "
     "the fault, solve again and read the currents and voltages.")
table([
    ["Fault type", "OpenDSS command (fault at bus B3, Rf = 0.05 Ω)"],
    ["Single line-to-ground (A-G)", "`New Fault.F1 phases=1 bus1=B3.1 bus2=B3.0 r=0.05`"],
    ["Line-to-line (A-B)", "`New Fault.F1 phases=1 bus1=B3.1 bus2=B3.2 r=0.05`"],
    ["Double line-to-ground (A-B-G)", "`New Fault.F1 phases=2 bus1=B3.1.2 bus2=B3.0.0 r=0.05`"],
    ["Three-phase", "`New Fault.F1 phases=3 bus1=B3 r=0.05`"],
    ["Open conductor (broken phase A of L2)", "`Open Line.L2 term=2 cond=1`"],
], [5.6, 11.0])
para("For the example feeder, an A-G fault at B3 gives these results:")
table([
    ["Quantity", "Phase A", "Phase B", "Phase C"],
    ["Current in line L1 (A)", "1393", "179", "176"],
    ["Voltage at B3 (V, L-N)", "65.1", "249.2", "253.6"],
], [6.0, 3.5, 3.5, 3.5])
para("The faulted phase current rises about eight times and its voltage collapses, while the healthy phases "
     "see a voltage rise. For a full **short-circuit study of every bus**, use `Set mode=faultstudy`, `Solve` and "
     "`Show Faults`.")

# ------------------------------------------------------------------ 6
h("6. Using OpenDSS from Python", 1)
para("The **OpenDSSDirect.py** package runs the OpenDSS engine inside Python, so you can change the circuit in "
     "a loop, collect results in pandas and use them for analysis or machine learning.")
code("""import opendssdirect as dss

dss.Text.Command('compile "Example_Feeder.dss"')   # run the script
dss.Solution.Solve()
print('Converged:', dss.Solution.Converged())

# voltage at every bus
for bus in dss.Circuit.AllBusNames():
    dss.Circuit.SetActiveBus(bus)
    print(bus, dss.Bus.puVmagAngle()[0::2])          # pu magnitude of each phase

# power of an element
dss.Circuit.SetActiveElement('Generator.DG')
print('DG powers (kW, kvar per phase):', dss.CktElement.Powers())

# total power from the grid and losses
print('Grid supply (kW, kvar):', dss.Circuit.TotalPower())
print('Losses (W, var):', dss.Circuit.Losses())""")
table([
    ["Function", "Returns / does"],
    ["`dss.Text.Command('...')`", "Runs any OpenDSS command"],
    ["`dss.Solution.Solve()` / `Converged()`", "Solves the circuit / checks convergence"],
    ["`dss.Circuit.AllBusNames()`", "List of all buses"],
    ["`dss.Circuit.SetActiveBus(name)`", "Selects a bus – then use `dss.Bus.VMagAngle()`, `puVmagAngle()`, `kVBase()`"],
    ["`dss.Circuit.SetActiveElement('Line.L1')`", "Selects an element – then use `dss.CktElement.CurrentsMagAng()`, `Powers()`"],
    ["`dss.Circuit.TotalPower()` / `Losses()`", "Total power (kW, kvar; negative = supplied) / total losses (W, var)"],
    ["`dss.Loads`, `dss.Lines`, `dss.Generators`, `dss.PVsystems`", "Interfaces to read or change elements of each class"],
    ["`dss.Monitors.Channel(n)`", "Data recorded by a monitor"],
], [7.6, 9.0])
para("**Example – changing the circuit in a loop:** switch the elements on one by one and compare the results "
     "(this is how datasets for ML are produced).")
code("""cases = {'Loads only': ['Generator.DG', 'PVSystem.PV', 'Capacitor.C1'],
         '+ Capacitor': ['Generator.DG', 'PVSystem.PV'],
         '+ Capacitor + PV': ['Generator.DG'],
         '+ Capacitor + PV + DG': []}
for name, off in cases.items():
    dss.Text.Command('compile "Example_Feeder.dss"')
    for element in off:
        dss.Text.Command(f'{element}.enabled=no')
    dss.Solution.Solve()
    dss.Circuit.SetActiveBus('B3')
    v_b3 = sum(dss.Bus.VMagAngle()[0::2]) / 3
    print(f'{name:22s} V(B3) = {v_b3:.1f} V   losses = {dss.Circuit.Losses()[0]/1000:.2f} kW')""")

# ------------------------------------------------------------------ 7
h("7. Complete Example and Results", 1)
para("The complete script (**Example_Feeder.dss**) that builds the feeder of Figure 1:")
code((HERE / "Example_Feeder.dss").read_text(encoding="utf-8").split("! 9. Results")[0].strip())
h("7.1 Bus voltages (all elements in service)", 2)
table([
    ["Bus", "Base voltage (V, L-N)", "Voltage (V)", "Voltage (pu)"],
    ["SRC", "6351", "6348.8", "0.9997"],
    ["LV", "231", "227.1", "0.9832"],
    ["B1", "231", "222.7", "0.9645"],
    ["B2", "231", "220.6", "0.9553"],
    ["B3", "231", "218.9", "0.9480"],
], [3.0, 4.6, 4.0, 4.0])
h("7.2 Power of the main elements", 2)
table([
    ["Element", "P (kW)", "Q (kvar)", "Comment"],
    ["Generator.DG", "−40.0", "−19.4", "Negative = power supplied to the network"],
    ["PVSystem.PV", "−24.0", "0.0", "30 kWp × 0.8 irradiance, unity pf"],
    ["Capacitor.C1", "0.0", "−27.0", "30 kvar × (0.948)²"],
    ["Load.LD3", "69.4", "33.6", "Below vminpu, so it behaves as constant Z"],
    ["Grid supply", "124.6", "53.5", "Total losses 4.39 kW"],
], [3.6, 2.4, 2.4, 8.2])
h("7.3 Effect of adding the capacitor, PV and generator", 2)
table([
    ["Case", "V at B3 (V)", "Grid supply (kW)", "Grid supply (kvar)", "Losses (kW)"],
    ["Loads only", "210.3", "186.3", "101.9", "11.91"],
    ["+ Capacitor", "212.2", "188.0", "77.0", "10.72"],
    ["+ Capacitor + PV", "214.7", "164.1", "75.4", "8.00"],
    ["+ Capacitor + PV + DG", "218.9", "124.6", "53.5", "4.39"],
], [4.6, 2.8, 3.2, 3.2, 2.8])
para("Local generation reduces the power drawn through the transformer and the feeder, which **raises the "
     "voltage** at the end of the feeder and **reduces the losses** by more than 60 %.")

# ------------------------------------------------------------------ 8
h("8. Common Mistakes and Tips", 1)
table([
    ["Problem", "Cause and solution"],
    ["“You must create a new circuit object first”", "`New Circuit` must come before any other element (and after `Clear`)."],
    ["Voltages shown as 0 pu or very strange pu values", "`Set voltagebases` / `Calcvoltagebases` missing or wrong."],
    ["Single-phase element gives wrong power", "Use kv = L-N voltage (0.23 kV) and a single node, e.g. `bus1=B3.1`."],
    ["Load power slightly lower than rated", "Bus voltage is below `vminpu` (0.95) – the load becomes constant Z."],
    ["Solution does not converge", "Unrealistic data (very long line, huge load, wrong kV). Check units and ratings; try `Set maxiterations=50`."],
    ["Element added after Solve has no effect", "Every change needs a new `Solve`."],
    ["Python: file not found on compile", "Give the full path in quotes: `dss.Text.Command('compile \"C:/path/file.dss\"')`."],
    ["Results of an old run appear", "Start every script with `Clear` (compile does this automatically if the file starts with Clear)."],
], [6.0, 10.6])

# ------------------------------------------------------------------ 9
h("9. Quick Reference", 1)
table([
    ["Element / command", "Minimum example"],
    ["Circuit / source", "`New Circuit.Name basekv=11 bus1=SRC MVAsc3=250`"],
    ["Transformer", "`New Transformer.T buses=[A B] conns=[delta wye] kvs=[11 0.4] kvas=[250 250] xhl=4.5`"],
    ["Linecode", "`New Linecode.C nphases=3 r1=0.2 x1=0.08 r0=0.6 x0=0.24 units=km`"],
    ["Line", "`New Line.L bus1=A bus2=B linecode=C length=0.1 units=km`"],
    ["Load", "`New Load.LD bus1=B kv=0.4 kw=50 pf=0.9`"],
    ["Generator", "`New Generator.G bus1=B kv=0.4 kw=40 pf=0.9`"],
    ["PV system", "`New PVSystem.PV bus1=B kv=0.4 kVA=30 Pmpp=30 irradiance=1`"],
    ["Capacitor", "`New Capacitor.C bus1=B kv=0.4 kvar=30`"],
    ["Fault", "`New Fault.F bus1=B.1 bus2=B.0 r=0.01`"],
    ["Load shape", "`New Loadshape.S npts=24 interval=1 mult=(...)`"],
    ["Monitor / meter", "`New Monitor.M element=Line.L terminal=1 mode=1`  /  `New Energymeter.E element=Line.L`"],
    ["Change a property", "`Load.LD.kw=60`   or   `Edit Load.LD kw=60`"],
    ["Disable an element", "`Generator.G.enabled=no`"],
    ["Solve", "`Set mode=snap` (or daily / yearly / faultstudy)  then  `Solve`"],
    ["Results", "`Show Voltages LN Nodes`, `Show Powers kVA Elements`, `Show Losses`"],
], [3.8, 12.8], font=9.5)

# ------------------------------------------------------------------ 10
h("10. Practice Exercises", 1)
for i, txt in enumerate([
    "Run Example_Feeder.dss. Note the voltage at every bus and the total losses. Which bus has the lowest voltage?",
    "Change the load model of all loads to constant impedance (`model=2`) and then to constant current "
    "(`model=5`). Compare the total load and the voltage at B3.",
    "Increase the PV size from 30 kWp to 100 kWp at full irradiance with the loads at 30 %. Does any bus "
    "exceed 1.05 pu? This is the reverse power flow / over-voltage problem of high PV penetration.",
    "Make the diesel generator voltage-controlled (`model=3`) to hold 1.0 pu at B2. How much reactive power does it supply?",
    "Apply an A-G fault at LV, B1, B2 and B3 in turn and plot the fault current against the distance from the transformer.",
    "Using Python, run the daily simulation for two different load shapes (residential and commercial) and "
    "compare the energy losses.",
], start=1):
    para(f"**Exercise {i}:** {txt}")

h("Files provided with this guide", 2)
table([
    ["File", "Description"],
    ["Example_Feeder.dss", "Complete OpenDSS script of the example feeder (open in OpenDSS and click Compile)"],
    ["run_example.py", "Runs the example from Python: bus voltages, element powers, case comparison and a fault"],
    ["daily_simulation.py", "24-hour simulation with load and solar shapes, monitors, energy meter and plots"],
], [4.4, 12.2])

# ask Word to refresh the table of contents (and page numbers) when the file is opened
upd = OxmlElement("w:updateFields")
upd.set(qn("w:val"), "true")
doc.settings.element.append(upd)

out = HERE / "OpenDSS Beginner's Guide.docx"
doc.save(out)
print("saved", out)
