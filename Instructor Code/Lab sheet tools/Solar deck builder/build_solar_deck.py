"""Build 'Solar PV Forecast - Code Walkthrough.pptx' in the Lab 6 / Open Defense design."""
import sys
from pathlib import Path

import nbformat
import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "lab6_deck"))
import deck_kit  # noqa: E402
from deck_kit import ACCENT, MUTED, PRIMARY, SUBTLE, TEXT, TINT, Deck  # noqa: E402

deck_kit.SECTIONS = ["Overview", "The Data", "Data Generator", "Explore", "Models", "Tomorrow", "Summary"]
deck_kit.FOOTER = "25PR602 Solar PV Forecasting  |  Vishakh K H"

S = ROOT / "solar_forecast"
FIG = S / "figs"
GEN = S / "generate_solar_pv_data.py"
NB = nbformat.read(S / "Solar_PV_Forecast.ipynb", as_version=4)
CELLS = {c.execution_count: c.source for c in NB.cells if c.cell_type == "code"}
NB_LABEL = "Solar_PV_Forecast.ipynb"

deck = Deck(ROOT / "lab6_deck" / "template_open_defense.pptx", ROOT / "lab6_deck" / "assets")
df = pd.read_csv(S / "solar_pv_hourly.csv")
orig = pd.read_csv(Path.home() / "Desktop" / "solar_pv.csv")


def gen_lines(a, b):
    src = GEN.read_text(encoding="utf-8").splitlines()
    return [(i, src[i - 1].rstrip()) for i in range(a, b + 1) if src[i - 1].strip()]


def cells(*numbers):
    """Several one-line notebook cells: the number column shows the cell number [n]."""
    out = []
    for n in numbers:
        for k, line in enumerate(l for l in CELLS[n].splitlines() if l.strip()):
            out.append((f"[{n}]" if k == 0 else None, line))
    return out


def cell_lines(n, a=1, b=None):
    """One notebook cell, numbered by line inside the cell."""
    src = CELLS[n].splitlines()
    b = b or len(src)
    return [(i, src[i - 1]) for i in range(a, b + 1) if src[i - 1].strip()]


def gen_code(title, sec, a, b, items, band=None):
    deck.code_slide(title, sec, GEN.name, gen_lines(a, b), items, band=band)


def nb_code(title, sec, lines, label, items, band=None, fig=None):
    s = deck.code_slide(title, sec, f"{NB_LABEL}  ·  {label}", lines, items, band=band)
    if fig:                                           # the cell's output plot, in the space below the explanations
        top = deck.last_free_top + 0.1
        bottom = 6.05 if band else 6.85
        if bottom - top < 1.5:
            deck.warnings.append(f"slide {deck.n} '{title}': no room for the output figure")
        else:
            deck.fit_picture(s, FIG / fig, 2.04, top, 10.81, bottom - top, name="Cell output")
    return s


def letter_circle(s, x, y, txt, fill=PRIMARY, color="FFFFFF", d=0.6, size=18):
    c = deck.rect(s, x, y, d, d, fill, shape=MSO_SHAPE.OVAL, name=f"Badge {txt}")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, txt, size, color, bold=True)


# =====================================================================================================================
SEC = "Overview"
deck.title_slide("25PR602  ·  SOLAR PV FORECASTING",
                 "Solar PV Power Prediction and Tomorrow's Forecast",
                 ["Data and code walkthrough",
                  ("A year of hourly data, three ML models and an hour-by-hour forecast", 16, MUTED, False),
                  ("Vishakh K H, Assistant Professor", 20, TEXT, True),
                  ("Department of Electrical and Electronics Engineering", 16, MUTED, False),
                  ("October 2026", 16, MUTED, False)])

s = deck.frame("What We Will Do", SEC)
steps = [("1", "Data", "One year of hourly readings of a 10 kW rooftop PV plant", "solar_pv_hourly.csv"),
         ("2", "Explore", "Daily pattern, one week, correlation heatmap", "pandas · matplotlib · seaborn"),
         ("3", "Models", "Decision Tree, Linear Regression and Random Forest", "scikit-learn"),
         ("4", "Tomorrow", "Use tomorrow's weather forecast to predict every hour", "tomorrow_weather.csv"),
         ("5", "Check", "Compare the forecast with what the plant really produced", "tomorrow_actual.csv")]
for i, (n, head, desc, tool) in enumerate(steps):
    x = 2.04 + i * 2.18
    deck.rect(s, x, 1.45, 2.0, 3.9, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.07, name=f"Step {n}")
    letter_circle(s, x + 0.7, 1.7, n)
    deck.text(s, x + 0.1, 2.45, 1.8, 0.4, head, 16, PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    deck.text(s, x + 0.15, 2.95, 1.7, 1.5, desc, 13, TEXT, align=PP_ALIGN.CENTER)
    deck.text(s, x + 0.1, 4.6, 1.8, 0.55, tool, 10.5, MUTED, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        a = deck.rect(s, x + 2.02, 3.25, 0.13, 0.22, ACCENT, shape=MSO_SHAPE.ISOSCELES_TRIANGLE, name="Flow arrow")
        a.rotation = 90
deck.band(s, "Goal: how much energy will the PV plant produce tomorrow – hour by hour?")

s = deck.frame("From solar_pv.csv to a Year of Hourly Data", SEC)
deck.table(s, [
    ["", "solar_pv.csv (original)", "solar_pv_hourly.csv (new)"],
    ["Rows", "500 random samples", f"{len(df):,} = 364 days × 15 hours"],
    ["Order in time", "No – samples are independent", "Yes – continuous hourly series (5:00–19:00)"],
    ["Columns", "9 (Sample_ID … PV_Power_kW)", "Same 9 columns + Date"],
    ["PV model", "10 kW × G/1000 × (1 − 0.004 (T − 25))", "Same model + daily dust factor and noise"],
    ["Mean irradiance / PV power", f"{orig.Irradiance_W_m2.mean():.0f} W/m²  /  {orig.PV_Power_kW.mean():.2f} kW",
     f"{df.Irradiance_W_m2.mean():.0f} W/m²  /  {df.PV_Power_kW.mean():.2f} kW"],
    ["Can forecast tomorrow?", "No – no idea what comes next", "Yes – yesterday and the hours before are known"],
], 2.04, 1.35, [2.8, 3.95, 4.05], size=12, row_h=0.52)
deck.band(s, "Forecasting needs data that follows time – the same columns, arranged as a real hourly record")

# =====================================================================================================================
SEC = "The Data"
deck.divider("The Data\nOne Year of a 10 kW PV Plant", "solar_pv_hourly.csv  ·  tomorrow_weather.csv  ·  tomorrow_actual.csv",
             "art_A.png", SEC)
s = deck.frame("The Columns", SEC)
rng = lambda c, u, f="{:.0f}": f"{f.format(df[c].min())} – {f.format(df[c].max())} {u}"
deck.table(s, [
    ["Column", "Meaning", "Range"],
    ["Sample_ID", "Row number", f"1 – {len(df):,}"],
    ["Date", "Day of the reading", "1 Jan – 30 Dec 2025"],
    ["Time_Hour", "Hour of the day", "5 – 19"],
    ["Irradiance_W_m2", "Sunlight on the panels", rng("Irradiance_W_m2", "W/m²")],
    ["Temperature_C", "Air temperature", rng("Temperature_C", "°C", "{:.1f}")],
    ["Humidity_percent", "Relative humidity", rng("Humidity_percent", "%")],
    ["Wind_Speed_m_s", "Wind speed", rng("Wind_Speed_m_s", "m/s", "{:.1f}")],
    ["Day_of_Year", "1 = 1 January", "1 – 364"],
    ["Previous_Hour_PV_Power_kW", "PV power one hour earlier", "0 – 10 kW"],
    ["PV_Power_kW", "PV power now (target)", "0 – 10 kW"],
], 2.04, 1.3, [3.2, 4.1, 3.5], size=12, row_h=0.42)
deck.band(s, "Two extra files: tomorrow's weather forecast and tomorrow's actual PV output")

s = deck.frame("What the Data Looks Like", SEC)
deck.fit_picture(s, FIG / "cell09.png", 2.04, 1.2, 5.25, 3.9, name="Hourly scatter")
deck.fit_picture(s, FIG / "cell10.png", 7.5, 1.2, 5.35, 3.9, name="First week")
deck.bullets(s, 2.04, 5.2, 10.8, 0.9, [
    "Left: power peaks around noon and is zero before 6:00 and after 18:30; the spread at each hour comes from clouds.",
    "Right: the first week of January – one 'bell' per day; cloudy hours make dents in the curve."], size=13.5, gap=4)
deck.band(s, "Each day is a bell-shaped curve – exactly what we will forecast for tomorrow")

# =====================================================================================================================
SEC = "Data Generator"
gen_code("Generator: Setup", SEC, 19, 24, [
    ("L19–20", "`numpy` for random numbers and maths, `pandas` for the tables."),
    ("L22", "Random generator with a fixed seed (7) – the same data every time it runs."),
    ("L23", "Plant rating: **10 kW** (the maximum power, as in solar_pv.csv)."),
    ("L24", "Hours 5, 6 … 19 – one reading per hour from 5:00 to 19:00 (15 per day)."),
], band="Run python generate_solar_pv_data.py to create all three CSV files")
gen_code("Generator: Clear-Sky Sunlight", SEC, 27, 32, [
    ("L27", "Function returning the irradiance on a **clear day** for a given day of year and hour."),
    ("L29", "Day length in Kerala varies a little over the year: about 12.1 to 12.9 hours."),
    ("L30", "Sunrise = solar noon (12:15) minus half the day length – about 6:00."),
    ("L31", "Peak sunlight about 1050 W/m², slightly stronger around March."),
    ("L32", "A **half-sine curve** from sunrise to sunset; `clip(…, 0)` makes the night zero."),
], band="The same sine-shaped day as solar_pv.csv: irradiance ≈ 1050 × sin(π (hour − sunrise) / day length)")
gen_code("Generator: Each Day's Weather", SEC, 35, 43, [
    ("L35–36", "Function that builds the rows for a list of dates."),
    ("L37–38", "Loop over the dates; `dayofyear` gives 1 … 365."),
    ("L39", "Monsoon flag: 1 from June to September (days 152–273)."),
    ("L40", "Cloudiness of the day from a **beta distribution** (0 = clear, 1 = overcast) – cloudier in the monsoon."),
    ("L41", "Average temperature of the day: warmest in April–May, cooler in the monsoon."),
    ("L42", "Dust / panel condition of the day: ±3 %."),
    ("L43", "At 5:00 the previous hour (4:00) had no sun: 0 kW."),
])
gen_code("Generator: Each Hour's Weather", SEC, 44, 49, [
    ("L44", "Loop over the 15 hours of the day."),
    ("L45", "This hour's cloudiness: the day's value plus a small hourly change."),
    ("L46", "Irradiance = clear-sky value reduced by clouds (up to 75 %), ±3 % noise, at most 1050 W/m²."),
    ("L47", "Temperature: daily cycle, warmest in the afternoon, smaller swing on cloudy days."),
    ("L48", "Humidity falls as temperature rises and rises with clouds."),
    ("L49", "Wind speed from a gamma distribution, a little stronger later in the day."),
])
gen_code("Generator: PV Power", SEC, 50, 52, [
    ("L50", "Comment: the same PV model as solar_pv.csv."),
    ("L51", "**PV power = 10 × G/1000 × (1 − 0.004 (T − 25))** – the panels lose 0.4 % per °C above 25 °C; "
            "`soiling` adds the day's ±3 % dust effect."),
    ("L52", "Add ±0.2 kW measurement noise and keep the value between 0 and the 10 kW rating; no sunlight → 0 kW."),
], band="Example: 900 W/m² at 32 °C → 10 × 0.9 × (1 − 0.028) ≈ 8.7 kW")
gen_code("Generator: Store the Rows", SEC, 53, 58, [
    ("L53–56", "One dictionary per hour with the 9 columns, rounded like solar_pv.csv."),
    ("L56", "`Previous_Hour_PV_Power_kW` is the power stored from the hour before."),
    ("L57", "Remember this hour's power – it becomes the next hour's 'previous hour'."),
    ("L58", "Turn the list of rows into a DataFrame."),
], band="Previous_Hour_PV_Power_kW now really is the power one hour earlier")
gen_code("Generator: History and Tomorrow", SEC, 61, 68, [
    ("L61", "This part runs only when the file is executed as a program."),
    ("L62", "History: every day from 1 Jan to 30 Dec 2025."),
    ("L63", "Insert `Sample_ID` 1, 2, 3 … as the first column (as in solar_pv.csv)."),
    ("L64", "Save as `solar_pv_hourly.csv`."),
    ("L66", "Tomorrow (31 Dec) is simulated in the same way – this is what **really** happens."),
    ("L67–68", "The weather columns – everything except the PV power."),
], band="Tomorrow's real values are kept aside – the model must not see them")
gen_code("Generator: Tomorrow's Weather Forecast (1/2)", SEC, 69, 73, [
    ("L69–70", "A weather forecast is never exact: start from a copy of tomorrow's real weather."),
    ("L71", "A whole-day error of about ±6 % – the forecaster expects a slightly sunnier or cloudier day."),
    ("L72–73", "Plus ±10 % hour-by-hour error on irradiance, kept within 0–1050 W/m²."),
], band="Irradiance errors matter most, because irradiance decides the PV power")
gen_code("Generator: Tomorrow's Weather Forecast (2/2)", SEC, 74, 78, [
    ("L74", "Temperature forecast error ±1 °C."),
    ("L75", "Humidity error ±5 %, kept within 25–100 %."),
    ("L76", "Wind error ±1 m/s."),
    ("L77", "Save the **forecast** (no PV power) as `tomorrow_weather.csv`."),
    ("L78", "Save the real PV power as `tomorrow_actual.csv` – used only to check the forecast."),
])

# =====================================================================================================================
SEC = "Explore"
deck.divider("Explore the Data", "pandas  ·  matplotlib  ·  seaborn", "art_C.png", SEC)
nb_code("Load and Inspect", SEC, cells(1, 2, 3, 4, 5, 6, 7), "In [1] – [7]", [
    ("[1]", "`pandas` – reads and handles tables."),
    ("[2]", "`matplotlib.pyplot` – plotting."),
    ("[3]", "Read the CSV file into the DataFrame `df`."),
    ("[4]", "Show the whole table (Jupyter prints the first and last rows)."),
    ("[5]", "`head()` – the first 5 rows."),
    ("[6]", "`info()` – columns, data types and missing values (none)."),
    ("[7]", "`describe()` – count, mean, min, max and quartiles of each column."),
], band=f"{len(df):,} rows × 10 columns, no missing values")
nb_code("Plot the Daily Pattern", SEC, cell_lines(8), "In [8]", [
    ("L1", "Scatter of hour of the day vs PV power; `s=5` small dots."),
    ("L2–4", "Axis labels and a title."),
    ("L5", "Display the plot – one vertical band of points per hour."),
], fig="cell09.png")
nb_code("Plot One Week", SEC, cell_lines(9), "In [9]", [
    ("L2", "`head(15 * 7)` – the first 105 rows = 7 days × 15 hours."),
    ("L3", "A wide figure, 10 × 4 inches."),
    ("L4", "Plot the PV power values in order, with a dot at each hour."),
    ("L5–7", "Labels and title."),
    ("L8", "Show the plot – seven daily 'bells'."),
], fig="cell10.png")
nb_code("Correlation Heatmap", SEC, cell_lines(10), "In [10]", [
    ("L1", "`seaborn` – statistical plots built on matplotlib."),
    ("L2", "`corr()` – correlation of every pair of numeric columns (−1 … +1)."),
    ("L3", "Draw it as a coloured grid with the values written in (2 decimals); red = positive, blue = negative."),
    ("L4", "Show the plot."),
])
s = deck.frame("What the Heatmap Tells Us", SEC)
deck.fit_picture(s, FIG / "cell11.png", 2.04, 1.15, 5.6, 4.9, name="Heatmap")
deck.bullets(s, 8.0, 1.4, 4.85, 4.6, [
    "**Irradiance → PV power: 1.00** – sunlight decides the output.",
    "**Previous hour → PV power: 0.89** – useful, but the sun moves a lot in one hour.",
    "Temperature 0.68 – hot hours are sunny hours.",
    "Humidity −0.65 – humid hours are cloudy or early morning.",
    "Wind and day of year: almost no direct effect.",
], size=14, gap=7)
deck.band(s, "Irradiance is by far the most important input")

# =====================================================================================================================
SEC = "Models"
deck.divider("Train and Compare Models", "Decision Tree  ·  Linear Regression  ·  Random Forest", "art_models.png", SEC)
nb_code("Choose the Inputs and the Output", SEC, cell_lines(11) + [(None, "")] + cells(12), "In [11] – [12]", [
    ("L1–7", "**X** – the seven input columns (same as in Untitled3): hour, irradiance, temperature, humidity, wind, "
             "day of year and previous-hour power."),
    ("[12]", "**y** – the output we want to predict: `PV_Power_kW`."),
])
nb_code("Split into Training and Test Data", SEC, cell_lines(13), "In [13]", [
    ("L1", "Import the splitting function."),
    ("L3–7", "80 % of the rows for training, 20 % for testing; `random_state=42` gives the same split every time."),
], band="The test rows are never shown to the model while it learns")
nb_code("Decision Tree", SEC, cell_lines(14) + [(None, "")] + [(f"[15] {i}", l) for i, l in cell_lines(15)], "In [14] – [15]", [
    ("L1", "Import the decision-tree model for numbers (regression)."),
    ("L3", "Create the tree; `random_state=42` makes it repeatable."),
    ("L5", "`fit` – learn if-then rules from the training data."),
    ("L7", "Predict the PV power of the test rows."),
    ("[15]", "MAE = average size of the error in kW; R² = share of the variation explained. "
             "Result: **MAE 0.233 kW, R² 0.989**."),
])
nb_code("Plot Actual vs Predicted", SEC, cell_lines(16), "In [16]", [
    ("L1", "New figure, 8 × 5 inches."),
    ("L3", "Actual power of the first 100 test rows."),
    ("L4", "Predicted power of the same rows."),
    ("L6–9", "Axis labels, title and legend."),
    ("L10", "Show – the two lines almost overlap."),
], fig="cell19.png")
nb_code("Linear Regression", SEC, cell_lines(17), "In [17]", [
    ("L1", "Import linear regression."),
    ("L3–4", "Create the model and learn one weight per input (least squares)."),
    ("L6", "Predict the test rows."),
    ("L7–8", "Error: **MAE 0.178 kW, R² 0.994** – better than the tree, because power is almost proportional to irradiance."),
], band="The same plot cell, In [18], draws actual vs predicted for linear regression")
nb_code("Random Forest and the Comparison Table", SEC, cell_lines(19) + [(None, "")] + [(f"[20] {i}", l) for i, l in cell_lines(20)],
        "In [19] – [20]", [
    ("L1", "Import the random forest."),
    ("L3–4", "200 decision trees, each trained on a random part of the data; their predictions are averaged."),
    ("L6", "Predict the test rows."),
    ("[20]", "Put MAE and R² of all three models in one table, rounded to 3 decimals."),
])
s = deck.frame("Model Results", SEC)
deck.table(s, [["Model", "MAE (kW)", "R²"],
               ["Decision Tree", "0.233", "0.989"],
               ["Linear Regression", "0.178", "0.994"],
               ["Random Forest", "0.176", "0.994"]], 2.04, 1.35, [2.6, 1.4, 1.2], size=13, row_h=0.45)
deck.bullets(s, 2.04, 3.4, 5.2, 2.6, [
    "All three models are very accurate on test rows.",
    "One tree makes step-shaped predictions; averaging 200 trees (Random Forest) smooths them.",
    "Linear Regression is almost as good and much simpler.",
], size=14, gap=7)
deck.fit_picture(s, FIG / "cell22.png", 7.55, 1.25, 5.3, 4.75, name="LR actual vs predicted")
deck.band(s, "We use Linear Regression and Random Forest for tomorrow's forecast")

# =====================================================================================================================
SEC = "Tomorrow"
deck.divider("Forecast Tomorrow's Solar Power", "31 December 2025  ·  hour by hour", "art_tomorrow.png", SEC)
s = deck.frame("How the Forecast Works", SEC)
flow = [("Weather forecast", "Irradiance, temperature, humidity and wind for every hour of tomorrow"),
        ("5:00", "Previous hour = 0 kW (night) → model predicts 5:00"),
        ("6:00 … 19:00", "Previous hour = the prediction just made → predict the next hour"),
        ("Daily energy", "Each prediction lasts one hour, so kWh = sum of the hourly kW values")]
for i, (head, desc) in enumerate(flow):
    y = 1.3 + i * 1.18
    letter_circle(s, 2.04, y + 0.1, str(i + 1))
    deck.rect(s, 2.85, y, 10.0, 0.95, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12, name=f"Flow {i + 1}")
    deck.text(s, 3.05, y + 0.08, 2.6, 0.8, head, 15, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, 5.7, y + 0.08, 7.0, 0.8, desc, 14, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "Previous-hour power is unknown for tomorrow, so each forecast hour feeds the next")
nb_code("Read Tomorrow's Weather Forecast", SEC, cell_lines(21), "In [21]", [
    ("L1", "Read the 15 forecast hours of 31 December: the same weather columns, but **no PV power**."),
    ("L2", "Show the table."),
], band="These are forecast values – the real weather tomorrow will be a little different")
nb_code("Forecast Hour by Hour (1/2)", SEC, cell_lines(22, 1, 12), "In [22]", [
    ("L1", "Function: takes a trained model and the weather table."),
    ("L2", "Start: the hour before 5:00 had no sun."),
    ("L3", "Empty list for the 15 predictions."),
    ("L4", "Go through the weather table one hour at a time."),
    ("L5–12", "Build a one-row table with the **same seven inputs** used in training – the weather values of this hour "
              "and the previous-hour power."),
])
nb_code("Forecast Hour by Hour (2/2)", SEC, cell_lines(22, 13, 23), "In [22]", [
    ("L13", "Predict this hour's PV power."),
    ("L14", "Keep it between 0 and the 10 kW rating."),
    ("L15–16", "No sunlight → no power."),
    ("L17", "Store the prediction."),
    ("L18", "**It becomes the previous-hour power of the next hour.**"),
    ("L19", "Return all 15 predictions."),
    ("L21–22", "Run the forecast with both models and add them as new columns."),
    ("L23", "Show the forecast table."),
])
nb_code("Total Energy and the Forecast Plot", SEC, cell_lines(23), "In [23]", [
    ("L1–2", "Daily energy = sum of the hourly power (each value lasts 1 hour): **70.5 kWh** (LR), **70.3 kWh** (RF)."),
    ("L4", "New figure."),
    ("L5", "Random Forest forecast as orange bars."),
    ("L6", "Linear Regression forecast as a blue line."),
    ("L7–11", "Labels, title, legend and show."),
])
s = deck.frame("Tomorrow's Forecast", SEC)
deck.fit_picture(s, FIG / "cell29.png", 2.04, 1.15, 6.4, 4.9, name="Tomorrow forecast")
deck.rect(s, 8.75, 1.35, 4.1, 1.75, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name="Energy card")
deck.text(s, 8.95, 1.45, 3.7, 0.9, "≈ 70.4 kWh", 40, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
deck.text(s, 8.95, 2.35, 3.7, 0.6, "forecast energy for 31 Dec 2025", 13, MUTED)
deck.bullets(s, 8.75, 3.4, 4.1, 2.6, [
    "Peak about 10 kW at 13:00.",
    "Power from 7:00 to 18:00.",
    "Both models agree within 0.2 kWh.",
], size=14, gap=7)
deck.band(s, "The plant should produce about 70 kWh tomorrow")
nb_code("Check Against What Really Happened", SEC, cell_lines(24), "In [24]", [
    ("L1–2", "Read the real PV power of 31 December and put it next to the forecast."),
    ("L4–6", "For each model: hourly MAE and the error in daily energy."),
    ("L7", "Actual energy produced: **78.1 kWh**."),
    ("L9–17", "Plot actual (thick black) against both forecasts."),
])
s = deck.frame("Forecast vs Actual", SEC)
deck.fit_picture(s, FIG / "cell31.png", 2.04, 1.15, 6.4, 4.9, name="Forecast vs actual")
deck.table(s, [["", "Energy", "Hourly MAE"],
               ["Actual", "78.1 kWh", "–"],
               ["Linear Regression", "70.5 kWh", "0.62 kW"],
               ["Random Forest", "70.3 kWh", "0.62 kW"]], 8.75, 1.3, [1.9, 1.1, 1.1], size=12, row_h=0.4)
deck.bullets(s, 8.75, 3.15, 4.1, 2.9, [
    "Forecast ~10 % low: the **weather forecast** under-estimated tomorrow's sunshine.",
    "On test data the models erred by only 0.18 kW – so most of tomorrow's error comes from the weather forecast, "
    "not from the ML model.",
], size=13.5, gap=7)
deck.band(s, "A solar forecast is only as good as the weather forecast behind it")

# =====================================================================================================================
SEC = "Summary"
s = deck.frame("Key Points", SEC)
points = [("Data", "Forecasting needs a time-ordered record – one year of hourly readings."),
          ("Inputs", "Irradiance matters most; the previous hour helps but is unknown for tomorrow."),
          ("Models", "Linear Regression ≈ Random Forest (R² 0.994); a single tree is a little worse."),
          ("Tomorrow", "Predict hour by hour, feeding each prediction forward; sum the hours for kWh."),
          ("Accuracy", "Tomorrow's error comes mainly from the weather forecast (−10 % here).")]
for i, (head, txt) in enumerate(points):
    y = 1.3 + i * 0.93
    letter_circle(s, 2.04, y + 0.06, str(i + 1), d=0.55, size=16)
    deck.text(s, 2.8, y, 2.0, 0.7, head, 15, PRIMARY, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, 4.7, y, 8.1, 0.7, txt, 14, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "Same steps as Untitled3 – plus the forecast for the next day")
s = deck.frame("Practice Exercises", SEC)
exercises = [
    "Remove `Previous_Hour_PV_Power_kW` from X. How much worse are the models? Does tomorrow's forecast change?",
    "Use the last 30 days as the test set instead of a random split (`df.Date >= '2025-12-01'`). Compare MAE.",
    "Change `n_estimators` of the Random Forest to 10, 50 and 500. What happens to accuracy and run time?",
    "Edit `tomorrow_weather.csv` to make the afternoon cloudy (halve the irradiance after 13:00). Forecast again.",
    "Forecast the energy of a monsoon day: pick a July date from the history and forecast it as if it were tomorrow.",
    "Add a column with the hour's clear-sky irradiance and see whether the tree improves."]
for i, ex in enumerate(exercises):
    x, y = 2.04 + (i % 2) * 5.5, 1.3 + (i // 2) * 1.55
    deck.rect(s, x, y, 5.25, 1.35, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Exercise {i + 1}")
    letter_circle(s, x + 0.2, y + 0.38, str(i + 1), fill=ACCENT, color="2B2B2B")
    deck.text(s, x + 1.0, y + 0.1, 4.1, 1.15, ex, 13, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "Files: solar_pv_hourly.csv, tomorrow_weather.csv, tomorrow_actual.csv, Solar_PV_Forecast.ipynb")

s = deck.new_slide()
deck.rect(s, 0, 0, 13.333, 7.5, PRIMARY, name="Closing background")
deck.fit_picture(s, ROOT / "lab6_deck" / "assets" / "art_tomorrow.png", 7.6, 1.0, 5.0, 4.8, name="Closing illustration")
deck.text(s, 0.55, 2.2, 7.0, 1.2, "Questions?", 44, "FFFFFF", bold=True, anchor=MSO_ANCHOR.BOTTOM)
deck.rect(s, 0.55, 3.55, 1.20, 0.06, "FFFFFF", name="Closing rule")
deck.text(s, 0.55, 3.75, 7.0, 1.6, ["Solar PV Power Prediction and Tomorrow's Forecast",
                                    "25PR602 Machine Learning and Artificial Intelligence"], 18, SUBTLE)
deck.fit_picture(s, ROOT / "lab6_deck" / "assets" / "logo_white.png", 0.55, 5.8, 3.0, 0.9, name="Amrita logo")

out = S / "Solar PV Forecast - Code Walkthrough.pptx"
deck.save(out)
print("saved", out.name, "slides:", deck.n)
for w in deck.warnings:
    print("WARNING", w)
