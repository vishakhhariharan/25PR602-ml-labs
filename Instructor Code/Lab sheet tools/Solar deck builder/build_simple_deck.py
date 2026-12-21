"""Build 'Solar Power Prediction - Beginners.pptx': ML + Python for first-time B.Tech students (Open Defense design)."""
import sys
from pathlib import Path

import nbformat
import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "lab6_deck"))
import deck_kit  # noqa: E402
from deck_kit import ACCENT, CODE_BG, CODE_TXT, C_COM, MONO, MUTED, PRIMARY, SUBTLE, TEXT, TINT, Deck  # noqa: E402

deck_kit.SECTIONS = ["Introduction", "Python Basics", "The Data", "ML Idea", "Train & Test", "Tomorrow", "Summary"]
deck_kit.FOOTER = "Predicting Solar Power with Machine Learning  |  Vishakh K H"

S = ROOT / "solar_forecast"
FIG = S / "figs_simple"
NB = nbformat.read(S / "Solar_PV_Beginner.ipynb", as_version=4)
CELLS = {c.execution_count: c.source for c in NB.cells if c.cell_type == "code"}
LABEL = "Solar_PV_Beginner.ipynb"
deck = Deck(ROOT / "lab6_deck" / "template_open_defense.pptx", ROOT / "lab6_deck" / "assets")
data = pd.read_csv(S / "solar_pv_hourly.csv")
tomorrow = pd.read_csv(S / "tomorrow_weather.csv")


def lines_of(n, a=1, b=None):
    src = CELLS[n].splitlines()
    b = b or len(src)
    return [(i, src[i - 1]) for i in range(a, b + 1) if src[i - 1].strip()]


def many(*numbers):
    out = []
    for n in numbers:
        for k, line in enumerate(l for l in CELLS[n].splitlines() if l.strip()):
            out.append((f"[{n}]" if k == 0 else None, line))
    return out


OUTPUTS = {}
for c in NB.cells:
    if c.cell_type == "code":
        txt = []
        for o in c.get("outputs", []):
            if o.output_type == "stream":
                txt.append(o.text.rstrip())
            elif "data" in o and "text/plain" in o.data and "image/png" not in o.data:
                txt.append(o.data["text/plain"].rstrip())
        OUTPUTS[c.execution_count] = "\n".join(txt)


def output_box(s, cell, max_lines=8, band=None):
    """Show what the cell printed, in a light box below the explanations."""
    lines = OUTPUTS[cell].splitlines()[:max_lines]
    top = deck.last_free_top + 0.15
    bottom = 6.05 if band else 6.85
    if bottom - top < 0.85:
        deck.warnings.append(f"slide {deck.n}: no room for the output of In [{cell}]")
        return
    h = min(max(0.85, 0.55 + 0.24 * len(lines)), bottom - top)
    deck.rect(s, 2.04, top, 10.81, h, "F4F7F8", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, line="C9DDE1",
              name="Output box")
    deck.text(s, 2.2, top + 0.08, 3.0, 0.3, f"Output of In [{cell}]", 11, PRIMARY, bold=True)
    tb = deck.text(s, 2.2, top + 0.38, 10.5, h - 0.45, lines, 11.5, TEXT, font=MONO, name="Output text")
    for p in tb.text_frame.paragraphs:
        p.space_after = 0
        for r in p.runs:
            r.font.name = MONO


def nb_code(title, sec, lines, label, items, band=None, fig=None, out=None):
    s = deck.code_slide(title, sec, f"{LABEL}  ·  {label}", lines, items, band=band)
    if out:
        output_box(s, *(out if isinstance(out, tuple) else (out,)), band=band)
    if fig:
        top = deck.last_free_top + 0.1
        bottom = 6.05 if band else 6.85
        if bottom - top < 1.5:
            deck.warnings.append(f"slide {deck.n} '{title}': no room for the figure")
        else:
            deck.fit_picture(s, FIG / fig, 2.04, top, 10.81, bottom - top, name="Cell output")
    return s


def circle(s, x, y, txt, fill=PRIMARY, color="FFFFFF", d=0.6, size=18):
    c = deck.rect(s, x, y, d, d, fill, shape=MSO_SHAPE.OVAL, name=f"Badge {txt}")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, txt, size, color, bold=True)


def box(s, x, y, w, h, title, body=None, fill=TINT, tcolor=PRIMARY, size=15, body_size=12.5, center=True):
    deck.rect(s, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1, name=f"Box {title[:20]}")
    al = PP_ALIGN.CENTER if center else PP_ALIGN.LEFT
    if body:
        deck.text(s, x + 0.12, y + 0.12, w - 0.24, 0.45, title, size, tcolor, bold=True, align=al)
        deck.text(s, x + 0.12, y + 0.6, w - 0.24, h - 0.7, body, body_size, TEXT if fill == TINT else "FFFFFF", align=al)
    else:
        deck.text(s, x + 0.1, y, w - 0.2, h, title, size, tcolor, bold=True, align=al, anchor=MSO_ANCHOR.MIDDLE)


def arrow(s, x, y, w=0.5, color=ACCENT):
    a = deck.rect(s, x, y, w, 0.32, color, shape=MSO_SHAPE.RIGHT_ARROW, name="Arrow")
    return a


def code_box(s, x, y, w, h, code, out=None):
    deck.rect(s, x, y, w, h, CODE_BG, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, name="Code example")
    tb = deck.text(s, x + 0.15, y + 0.1, w - 0.3, h - 0.2, code, 12, CODE_TXT, font=MONO, name="Code text")
    for p in tb.text_frame.paragraphs:
        for r in p.runs:
            r.font.name = MONO
    return tb


# =====================================================================================================================
SEC = "Introduction"
deck.title_slide("MACHINE LEARNING FOR BEGINNERS",
                 "Predicting Solar Power with Machine Learning",
                 ["A first hands-on example in Python",
                  ("No programming or ML background needed", 16, MUTED, False),
                  ("Vishakh K H, Assistant Professor", 20, TEXT, True),
                  ("Department of Electrical and Electronics Engineering", 16, MUTED, False),
                  ("October 2026", 16, MUTED, False)])

s = deck.frame("The Problem", SEC)
deck.bullets(s, 2.04, 1.35, 5.3, 4.5, [
    "Our college has a **10 kW solar PV plant** on the roof.",
    "Its output changes every hour with the **sunlight** and the **temperature**.",
    "Engineers need to know **tomorrow's** solar power to plan grid power, battery charging and diesel generator use.",
    "**Question:** can a computer learn from past readings and predict tomorrow?",
], size=16, gap=10)
for i, (num, lab) in enumerate([("10 kW", "solar plant on the roof"), (f"{len(data):,}", "hourly readings from 2025"),
                                ("1 day", "to forecast: tomorrow")]):
    y = 1.35 + i * 1.55
    deck.rect(s, 7.8, y, 5.05, 1.35, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1, name=f"Stat {i}")
    deck.text(s, 8.0, y + 0.1, 2.3, 1.15, num, 34, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, 10.3, y + 0.1, 2.45, 1.15, lab, 14, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "We will teach the computer the link between weather and solar power")

s = deck.frame("What Is Machine Learning?", SEC)
deck.text(s, 2.04, 1.25, 10.8, 0.4, "Normal programming – we write the rule", 15, PRIMARY, bold=True)
box(s, 2.04, 1.75, 2.6, 0.9, "Rules we write")
deck.text(s, 4.8, 1.75, 0.5, 0.9, "+", 28, PRIMARY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, 5.4, 1.75, 2.6, 0.9, "Data")
arrow(s, 8.25, 2.04)
box(s, 9.0, 1.75, 3.85, 0.9, "Answers", fill=PRIMARY, tcolor="FFFFFF")
deck.text(s, 2.04, 3.0, 10.8, 0.4, "Machine learning – the computer finds the rule from examples", 15, PRIMARY, bold=True)
box(s, 2.04, 3.5, 2.6, 0.9, "Data")
deck.text(s, 4.8, 3.5, 0.5, 0.9, "+", 28, PRIMARY, bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
box(s, 5.4, 3.5, 2.6, 0.9, "Known answers")
arrow(s, 8.25, 3.79)
box(s, 9.0, 3.5, 3.85, 0.9, "The rule (a model)", fill=PRIMARY, tcolor="FFFFFF")
deck.bullets(s, 2.04, 4.75, 10.8, 1.3, [
    "Example: we show the computer thousands of hours of **sunlight + temperature → power**.",
    "It learns the rule itself, and then uses it for new hours – such as tomorrow.",
], size=14.5, gap=5)
deck.band(s, "Machine learning = learning a rule from examples, instead of writing it by hand")

s = deck.frame("Our Plan in Six Steps", SEC)
plan = [("Read", "Open the data file"), ("Look", "Draw graphs"), ("Choose", "Inputs and output"),
        ("Split", "Training and testing"), ("Train", "The model learns"), ("Predict", "Test rows and tomorrow")]
for i, (head, desc) in enumerate(plan):
    x = 2.04 + i * 1.83
    deck.rect(s, x, 1.6, 1.65, 3.2, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Plan {i + 1}")
    circle(s, x + 0.52, 1.85, str(i + 1))
    deck.text(s, x + 0.08, 2.65, 1.5, 0.45, head, 16, PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    deck.text(s, x + 0.1, 3.15, 1.45, 1.4, desc, 13, TEXT, align=PP_ALIGN.CENTER)
    if i < len(plan) - 1:
        a = deck.rect(s, x + 1.67, 3.05, 0.13, 0.22, ACCENT, shape=MSO_SHAPE.ISOSCELES_TRIANGLE, name="Flow arrow")
        a.rotation = 90
deck.band(s, "Every step is one small box of Python code in a Jupyter notebook")

# =====================================================================================================================
SEC = "Python Basics"
deck.divider("Python Basics\nJust Enough to Start", "Jupyter notebook  ·  variables  ·  tables", "art_overview.png", SEC)
s = deck.frame("The Jupyter Notebook", SEC)
deck.bullets(s, 2.04, 1.35, 4.9, 4.6, [
    "A notebook is a page made of **cells** (boxes).",
    "**Code cells** contain Python; **text cells** contain explanations.",
    "Click a code cell and press **Shift + Enter** to run it – the result appears just below.",
    "Run the cells **from top to bottom**: later cells use what earlier cells created.",
], size=15, gap=9)
deck.rect(s, 7.3, 1.45, 5.55, 4.45, "F4F7F8", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04, line="C9DDE1", name="Notebook mock")
deck.text(s, 7.5, 1.6, 5.2, 0.35, "Solar_PV_Beginner.ipynb", 12, MUTED, bold=True)
deck.text(s, 7.5, 2.15, 0.8, 0.35, "In [1]:", 11, PRIMARY, font=MONO)
code_box(s, 8.35, 2.05, 4.3, 0.6, "print(2 + 3)")
deck.text(s, 8.45, 2.75, 4.1, 0.35, "5", 13, TEXT, font=MONO)
deck.text(s, 7.5, 3.4, 0.8, 0.35, "In [2]:", 11, PRIMARY, font=MONO)
code_box(s, 8.35, 3.3, 4.3, 0.9, ["power = 7.5", "print(\"Power is\", power, \"kW\")"])
deck.text(s, 8.45, 4.3, 4.1, 0.35, "Power is 7.5 kW", 13, TEXT, font=MONO)
deck.text(s, 7.5, 4.95, 5.2, 0.8, "Grey box = code you run;  plain text below = its output", 12, MUTED, italic=True)
deck.band(s, "Shift + Enter runs a cell")

s = deck.frame("Six Python Ideas You Need", SEC)
ideas = [("Variable", 'power = 7.5', "A named box that stores a value."),
         ("Text", '"Time_Hour"', "Words go inside quotes."),
         ("List", '["Hour", "Sunlight"]', "Several values inside [ ]."),
         ("Function call", 'len(data)', "A name followed by ( ) does a job – here: count rows."),
         ("Library", 'import pandas as pd', "Load a toolbox; pd is its short nickname."),
         ("Comment", '# this is a note', "Text after # is ignored by Python – notes for humans.")]
for i, (head, snippet, mean) in enumerate(ideas):
    x, y = 2.04 + (i % 3) * 3.65, 1.3 + (i // 3) * 2.4
    deck.rect(s, x, y, 3.45, 2.2, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07, name=f"Idea {head}")
    deck.text(s, x + 0.15, y + 0.12, 3.15, 0.4, head, 15, PRIMARY, bold=True)
    code_box(s, x + 0.15, y + 0.6, 3.15, 0.55, snippet)
    deck.text(s, x + 0.15, y + 1.28, 3.15, 0.85, mean, 12.5, TEXT)
deck.band(s, "That is all the Python we need today")

s = deck.frame("A Table in Python Is Like an Excel Sheet", SEC)
sample = data[["Date", "Time_Hour", "Irradiance_W_m2", "Temperature_C", "PV_Power_kW"]].iloc[2:7]
deck.df_table(s, sample, 2.04, 1.35, [2.0, 1.6, 2.4, 2.2, 2.0], size=12, row_h=0.4)
deck.bullets(s, 2.04, 4.05, 10.8, 2.0, [
    "pandas stores a table in a **DataFrame** – rows and columns, exactly like an Excel sheet.",
    "Each **row** is one hour; each **column** is one measurement.",
    "`data[\"PV_Power_kW\"]` picks one column;  `data.head()` shows the first rows.",
], size=14.5, gap=7)
deck.band(s, "Columns we use: Time_Hour, Irradiance_W_m2 (sunlight), Temperature_C, PV_Power_kW")

# =====================================================================================================================
SEC = "The Data"
deck.divider("The Data\nOne Year of the Rooftop Plant", "solar_pv_hourly.csv  ·  every hour from 5:00 to 19:00", "art_A.png", SEC)
nb_code("Step 1 – Open the Toolbox", SEC, lines_of(1), "In [1]", [
    ("L1", "Load **pandas**, the table library, and call it `pd` for short."),
    ("L2", "Load the plotting library and call it `plt`. Everything after `#` is only a note."),
], band="Libraries are ready-made code written by others – we just import and use them")
nb_code("Step 2 – Read the Data File", SEC, many(2, 3, 4), "In [2] – [4]", [
    ("[2]", "`read_csv` opens the file and stores the table in a variable called `data`."),
    ("[3]", "`head()` shows the first 5 rows – a quick look at the columns."),
    ("[4]", f"`len(data)` counts the rows: **{len(data):,}** hours (364 days × 15 hours)."),
], band="data now holds the whole year – like an Excel sheet with 5,460 rows", out=4)
nb_code("Step 3 – One Day of Solar Power", SEC, lines_of(5), "In [5]", [
    ("L2", "Keep only the rows where Date is 1 January – a filter."),
    ("L4", "Draw a line: hour on the x-axis, power on the y-axis, a dot at each hour."),
    ("L5–7", "Name the axes and give the graph a title."),
    ("L8", "Show the graph."),
], fig="in05.png")
nb_code("Step 3 – Sunlight vs Power", SEC, lines_of(6), "In [6]", [
    ("L2", "`scatter` puts one dot per hour: sunlight across, power up; `s=2` makes tiny dots."),
    ("L3–5", "Axis names and title."),
    ("L6", "Show it – the dots form an almost straight band."),
], fig="in06.png")

# =====================================================================================================================
SEC = "ML Idea"
deck.divider("The Machine Learning Idea", "Inputs  ·  output  ·  training  ·  testing", "art_models.png", SEC)
s = deck.frame("Inputs and Output", SEC)
for i, (name, col) in enumerate([("Hour", "Time_Hour"), ("Sunlight", "Irradiance_W_m2"), ("Temperature", "Temperature_C")]):
    y = 1.45 + i * 1.25
    box(s, 2.04, y, 3.2, 1.0, name, col, size=15, body_size=11.5)
    arrow(s, 5.45, y + 0.34, 0.9)
box(s, 6.55, 1.95, 2.6, 2.6, "MODEL", "learns the rule", fill=PRIMARY, tcolor="FFFFFF", size=20, body_size=13)
arrow(s, 9.35, 3.1, 0.9)
box(s, 10.45, 2.6, 2.4, 1.35, "Power (kW)", "PV_Power_kW", size=15, body_size=11.5)
deck.bullets(s, 2.04, 5.3, 10.8, 0.8, ["**Inputs (X)** – what we know.   **Output (y)** – what we want to predict."], size=15)
deck.band(s, "The model is a machine that turns inputs into an output")
nb_code("Step 4 – Choose the Inputs and the Output", SEC, lines_of(7), "In [7]", [
    ("L1", "A **list** with the names of the three input columns."),
    ("L3", "`X` = a smaller table with only those three columns."),
    ("L4", "`y` = the column we want to predict: the power."),
], band="Capital X for the inputs and small y for the output is the usual ML naming")
s = deck.frame("Training and Testing", SEC)
deck.rect(s, 2.04, 1.6, 8.6, 1.1, PRIMARY, name="Train part")
deck.text(s, 2.04, 1.6, 8.6, 1.1, "TRAINING – 80 %  (4,368 rows): the model learns from these", 16, "FFFFFF", bold=True,
          align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
deck.rect(s, 10.64, 1.6, 2.21, 1.1, ACCENT, name="Test part")
deck.text(s, 10.64, 1.6, 2.21, 1.1, "TEST – 20 %\n(1,092 rows)", 14, "2B2B2B", bold=True, align=PP_ALIGN.CENTER,
          anchor=MSO_ANCHOR.MIDDLE)
box(s, 2.04, 3.1, 5.25, 2.6, "Like a student", "Studies from the textbook questions (training). The real exam has NEW "
    "questions (testing) – that shows whether the student really understood.", size=16, body_size=14, center=False)
box(s, 7.6, 3.1, 5.25, 2.6, "Why not test on training rows?", "The model has already seen them – it could just remember "
    "the answers. Only new rows show how it will work on tomorrow's data.", size=16, body_size=14, center=False)
deck.band(s, "Never test a model on the rows it learned from")
nb_code("Step 5 – Split the Data", SEC, many(8, 9), "In [8] – [9]", [
    ("[8]", "Import the splitting tool from **sklearn** (scikit-learn), Python's machine-learning library."),
    ("[8]", "`train_test_split` shuffles the rows and gives four parts: training inputs, test inputs, training "
            "outputs, test outputs. `test_size=0.2` → 20 % for testing; `random_state=1` → same split every time."),
    ("[9]", "Print how many rows went to each part: 4,368 and 1,092."),
], out=9)
s = deck.frame("Linear Regression – the Best Straight Line", SEC)
deck.fit_picture(s, FIG / "line_concept.png", 2.04, 1.15, 6.4, 4.9, name="Line concept")
deck.bullets(s, 8.75, 1.35, 4.1, 4.6, [
    "Each dot is one recorded hour.",
    "Linear regression draws the line that is **closest to all the dots**.",
    "With one input: power ≈ 0.0097 × sunlight.",
    "With our three inputs the rule is:",
    "power = a×hour + b×sunlight + c×temperature + d",
    "**Training = finding a, b, c, d.**",
], size=14, gap=6)
deck.band(s, "Once we know the line, any new sunlight value gives a predicted power")
nb_code("Step 6 – Create and Train the Model", SEC, lines_of(10), "In [10]", [
    ("L1", "Import the Linear Regression model from sklearn."),
    ("L3", "Create an empty model – it knows nothing yet."),
    ("L4", "`fit` = **learn**: the model finds a, b, c and d from the training rows. This takes less than a second."),
    ("Output", "Jupyter just prints the model's name – it means training finished."),
], band="Two lines of code – this is the actual 'machine learning'", out=10)

# =====================================================================================================================
SEC = "Train & Test"
deck.divider("Test the Model", "Predictions  ·  error  ·  what the model learned", "art_C.png", SEC)
nb_code("Step 7 – Predict the Test Rows", SEC, many(11, 12), "In [11] – [12]", [
    ("[11]", "`predict` – the model gives its answer for each of the 1,092 test rows it has never seen."),
    ("[12]", "Build a small table with the real and predicted power side by side; show 10 rows, rounded to 2 decimals."),
])
cmp = pd.DataFrame({"Real power (kW)": [3.40, 5.18, 7.23, 4.73, 1.12, 4.14], "Predicted power (kW)": [3.61, 5.58, 6.60, 4.36, 0.91, 4.29]})
s = deck.frame("Real vs Predicted – First Test Rows", SEC)
deck.df_table(s, cmp, 2.04, 1.4, [3.0, 3.0], size=13, row_h=0.45)
deck.bullets(s, 8.6, 1.5, 4.25, 4.3, [
    "The predictions are close to the real values, but not exact.",
    "Example: real 7.23 kW, predicted 6.60 kW → error 0.63 kW.",
    "Next we measure the **average** error over all test rows.",
], size=14.5, gap=8)
deck.band(s, "Close, not perfect – that is normal for any prediction")
nb_code("Measure the Error", SEC, lines_of(13), "In [13]", [
    ("L1", "Import the error measure."),
    ("L3", "**Mean absolute error (MAE)**: for every test row take |real − predicted|, then the average."),
    ("L4", "Print it, rounded: **0.18 kW** – about 2 % of the 10 kW plant."),
], band="On average the model is wrong by only 0.18 kW", out=13)
nb_code("Plot Predicted vs Real", SEC, lines_of(14), "In [14]", [
    ("L1", "One dot per test row: real power across, predicted power up."),
    ("L2", "A red line from (0, 0) to (10, 10) – where perfect predictions would lie."),
    ("L3–6", "Labels, title and show."),
], fig="in14.png")
nb_code("Step 8 – What Did the Model Learn?", SEC, lines_of(15), "In [15]", [
    ("L1", "Hour: +0.003 kW per hour – almost no effect."),
    ("L2", "Sunlight: **+0.0098 kW per W/m²** → +1 kW for every 100 W/m² more."),
    ("L3", "Temperature: **−0.012 kW per °C** – hotter panels are less efficient."),
], band="The model learned real solar physics: more sunlight → more power, more heat → slightly less", out=15)
nb_code("Step 9 – Predict One Hour", SEC, lines_of(16), "In [16]", [
    ("L1", "A one-row table: 12:00, 800 W/m² sunlight, 30 °C. Column names must match the inputs."),
    ("L3", "Predict: **7.8 kW**. The answer is shown inside `array([…])` – a list of results, here just one."),
], band="Change the numbers and run again – the model answers instantly", out=16)

# =====================================================================================================================
SEC = "Tomorrow"
deck.divider("Forecast Tomorrow", "31 December 2025  ·  weather forecast → solar power", "art_tomorrow.png", SEC)
s = deck.frame("How We Forecast Tomorrow", SEC)
flow = [("Weather forecast", "sunlight and temperature for each hour"), ("Trained model", "the rule learned from 2025"),
        ("Power per hour", "kW at 5:00, 6:00 … 19:00"), ("Energy for the day", "kWh = sum of the hours")]
for i, (head, desc) in enumerate(flow):
    x = 2.04 + i * 2.8
    box(s, x, 1.7, 2.3, 2.3, head, desc, fill=PRIMARY if i in (1, 3) else TINT,
        tcolor="FFFFFF" if i in (1, 3) else PRIMARY, size=15, body_size=13)
    if i < 3:
        arrow(s, x + 2.33, 2.7, 0.45)
deck.bullets(s, 2.04, 4.4, 10.8, 1.5, [
    "The weather department forecasts tomorrow's sunlight and temperature.",
    "The model turns that forecast into solar power – no new training needed.",
], size=14.5, gap=6)
deck.band(s, "The model learned once; now it can forecast any day")
nb_code("Step 10 – Read Tomorrow's Weather", SEC, lines_of(17), "In [17]", [
    ("L1", "Read the forecast file: 15 hours of tomorrow, but **no power column** – that is what we predict."),
    ("L2", "Show the three columns we need."),
])
s = deck.frame("Tomorrow's Weather Forecast", SEC)
tw = tomorrow[["Time_Hour", "Irradiance_W_m2", "Temperature_C"]].iloc[2:14].round(1)
tw["Time_Hour"] = tw["Time_Hour"].astype(int)
tw.columns = ["Hour", "Sunlight (W/m²)", "Temperature (°C)"]
deck.df_table(s, tw, 2.04, 1.25, [1.4, 2.2, 2.2], size=12, row_h=0.36)
deck.bullets(s, 8.3, 1.4, 4.55, 4.5, [
    "A sunny day: sunlight above 800 W/m² from 11:00 to 15:00.",
    "No sunlight before 7:00 or after 18:00 (not shown).",
    "Temperature from 24 °C in the morning to 31 °C in the afternoon.",
], size=14.5, gap=8)
deck.band(s, "These are forecast values – the real weather may be a little different")
nb_code("Step 10 – Predict Tomorrow's Power", SEC, lines_of(18), "In [18]", [
    ("L1", "Give tomorrow's three input columns to the model; store the answers in a **new column**."),
    ("L3", "A note explaining the next line."),
    ("L4", "Where sunlight is 0, set the power to 0 – a straight line can give small negative values at night."),
    ("L6", "Show hour and predicted power."),
], band="One line of code forecasts all 15 hours", out=(18, 8))
nb_code("Plot Tomorrow's Forecast", SEC, lines_of(19), "In [19]", [
    ("L1", "A bar chart: one orange bar per hour."),
    ("L2–5", "Labels, title and show."),
], fig="in19.png")
nb_code("From Power (kW) to Energy (kWh)", SEC, lines_of(20), "In [20]", [
    ("L1", "Power (kW) is a rate; energy (kWh) is power × time. Each value lasts 1 hour."),
    ("L2", "So the day's energy = sum of the 15 hourly values."),
    ("L3", "Result: about **70.7 kWh** tomorrow."),
], band="70.7 kWh ≈ the daily use of about 10 Kerala homes", out=20)
nb_code("Step 11 – Was the Forecast Right?", SEC, lines_of(21), "In [21]", [
    ("L1", "Read what the plant really produced on 31 December."),
    ("L3–4", "Draw the real power and the forecast on one graph."),
    ("L5–8", "Labels, legend and show."),
    ("L10", "Print both totals: forecast **70.7 kWh**, real **78.1 kWh**."),
], fig="in21.png")
s = deck.frame("Why Was the Forecast About 10 % Low?", SEC)
for i, (num, lab) in enumerate([("70.7 kWh", "forecast"), ("78.1 kWh", "real"), ("0.18 kW", "model error on test rows")]):
    y = 1.35 + i * 1.5
    deck.rect(s, 2.04, y, 4.6, 1.3, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1, name=f"Result {i}")
    deck.text(s, 2.24, y + 0.08, 2.5, 1.15, num, 28, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, 4.75, y + 0.08, 1.8, 1.15, lab, 13.5, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.bullets(s, 7.1, 1.45, 5.75, 4.5, [
    "On test rows the model is very accurate (0.18 kW).",
    "But tomorrow it used **forecast** weather – and the forecast expected less sunshine than really came.",
    "Wrong input → wrong output: the model cannot be better than the weather forecast it is given.",
    "Better weather forecasts give better solar forecasts.",
], size=14.5, gap=8)
deck.band(s, "A solar forecast is only as good as the weather forecast behind it")

# =====================================================================================================================
SEC = "Summary"
s = deck.frame("What We Learned", SEC)
pts = ["Machine learning finds a rule from examples instead of us writing it.",
       "pandas reads the data into a table (DataFrame), like an Excel sheet.",
       "Choose inputs (X) and the output (y), then split into training and test rows.",
       "Linear Regression: `fit` learns the best straight line, `predict` uses it.",
       "Mean absolute error tells how wrong the predictions are on average.",
       "Tomorrow's weather forecast + the model → tomorrow's power and energy."]
for i, t in enumerate(pts):
    y = 1.3 + i * 0.78
    circle(s, 2.04, y + 0.04, str(i + 1), d=0.52, size=15)
    deck.text(s, 2.8, y, 10.0, 0.6, t, 15, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "About 30 lines of Python – from raw readings to tomorrow's forecast")
s = deck.frame("Try It Yourself", SEC)
tries = ["In Step 9 change the sunlight to 400 W/m². What happens to the power?",
         "In Step 4 use only \"Irradiance_W_m2\" as input. Is the error bigger or smaller?",
         "Draw the one-day graph for \"2025-07-15\", a monsoon day. What is different?",
         "Make tomorrow cloudy: multiply its sunlight by 0.5 before Step 10. How much energy now?"]
for i, t in enumerate(tries):
    x, y = 2.04 + (i % 2) * 5.5, 1.35 + (i // 2) * 2.3
    deck.rect(s, x, y, 5.25, 2.05, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Try {i + 1}")
    circle(s, x + 0.2, y + 0.72, str(i + 1), fill=ACCENT, color="2B2B2B")
    deck.text(s, x + 1.0, y + 0.15, 4.1, 1.75, t, 14.5, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "Change one thing at a time, run again and watch the result")
s = deck.frame("Glossary", SEC)
deck.table(s, [["Word", "Meaning"],
               ["Machine learning", "The computer learns a rule from examples"],
               ["Model", "The learned rule (here: a straight-line formula)"],
               ["Input (X) / Output (y)", "What we know / what we want to predict"],
               ["Training / Testing", "Learning from rows / checking on new rows"],
               ["fit / predict", "Learn the rule / use the rule"],
               ["MAE", "Average size of the error"],
               ["kW / kWh", "Power at a moment / energy over time"]],
           2.04, 1.3, [3.6, 7.2], size=13, row_h=0.55)
deck.band(s, "Notebook: Solar_PV_Beginner.ipynb  ·  Data: solar_pv_hourly.csv, tomorrow_weather.csv, tomorrow_actual.csv")

s = deck.new_slide()
deck.rect(s, 0, 0, 13.333, 7.5, PRIMARY, name="Closing background")
deck.fit_picture(s, ROOT / "lab6_deck" / "assets" / "art_tomorrow.png", 7.6, 1.0, 5.0, 4.8, name="Closing illustration")
deck.text(s, 0.55, 2.2, 7.0, 1.2, "Questions?", 44, "FFFFFF", bold=True, anchor=MSO_ANCHOR.BOTTOM)
deck.rect(s, 0.55, 3.55, 1.20, 0.06, "FFFFFF", name="Closing rule")
deck.text(s, 0.55, 3.75, 7.0, 1.6, ["Predicting Solar Power with Machine Learning",
                                    "Department of Electrical and Electronics Engineering"], 18, SUBTLE)
deck.fit_picture(s, ROOT / "lab6_deck" / "assets" / "logo_white.png", 0.55, 5.8, 3.0, 0.9, name="Amrita logo")

out = S / "Solar Power Prediction - Beginners.pptx"
deck.save(out)
print("saved", out.name, "slides:", deck.n)
for w in deck.warnings:
    print("WARNING", w)
