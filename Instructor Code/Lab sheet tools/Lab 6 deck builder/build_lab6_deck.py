"""Build 'Lab 6 ML Case Studies - Code Walkthrough.pptx' in the Open Defense design (teal palette)."""
import sys
from pathlib import Path

import pandas as pd
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN

from deck_kit import (ACCENT, MUTED, PRIMARY, SUBTLE, TEXT, TINT, Deck)

ROOT = Path(sys.argv[1])            # scratch workspace
D = ROOT / "lab6_deck"
LAB6 = ROOT / "lab6"
FIG = D / "figs"
GEN_FILE = ROOT / "generate_case_study_data.py"
SCRIPTS = {c: next(LAB6.glob(f"case{c}_*.py")) for c in "ABCDEF"}

deck = Deck(D / "template_open_defense.pptx", D / "assets")


def L(path, a, b):
    """Lines a..b (1-based, inclusive) of a file as (number, text), skipping blank lines."""
    src = Path(path).read_text(encoding="utf-8").splitlines()
    return [(i, src[i - 1].rstrip()) for i in range(a, b + 1) if src[i - 1].strip()]


def csv(name):
    return pd.read_csv(LAB6 / name)


def code(title, section, case, a, b, items, band=None, gen=False):
    path = GEN_FILE if gen else SCRIPTS[case]
    label = path.name
    deck.code_slide(title, section, label, L(path, a, b), items, band=band)


def data_slide(title, section, background, var_rows, widths, band, size_note=None):
    s = deck.frame(title, section)
    deck.text(s, 2.04, 1.25, 4.6, 0.35, "Background", 15, PRIMARY, bold=True)
    deck.bullets(s, 2.04, 1.70, 4.6, 4.3, background, size=14.5, gap=7)
    deck.text(s, 7.0, 1.25, 5.85, 0.35, "Dataset" + (f"  ·  {size_note}" if size_note else ""), 15, PRIMARY, bold=True)
    deck.table(s, var_rows, 7.0, 1.70, widths, size=11.5, row_h=0.42)
    deck.band(s, band)
    return s


def fig_slide(title, section, fig, bullets, band=None, fig_w=6.6, table=None):
    s = deck.frame(title, section)
    bottom = 6.0 if band else 6.85
    deck.fit_picture(s, FIG / fig, 2.04, 1.2, fig_w, bottom - 1.25, name="Result figure")
    x = 2.04 + fig_w + 0.35
    w = 12.85 - x
    y = 1.3
    if table:
        rows, widths, size = table
        deck.table(s, rows, x, y, widths, size=size, row_h=0.36)
        y += 0.36 * len(rows) + 0.35
    if bullets:
        deck.bullets(s, x, y, w, bottom - y, bullets, size=14, gap=7)
    if band:
        deck.band(s, band)
    return s


def sample_slide(title, section, df, widths, notes, fig=None, band=None, size=11):
    s = deck.frame(title, section)
    deck.text(s, 2.04, 1.20, 10.8, 0.35, "First rows of the CSV file", 14, PRIMARY, bold=True)
    deck.df_table(s, df, 2.04, 1.60, widths, size=size, row_h=0.32)
    y = 1.60 + 0.32 * (len(df) + 1) + 0.35
    bottom = 6.0 if band else 6.85
    if fig:
        deck.fit_picture(s, FIG / fig, 2.04, y, 6.3, bottom - y, name="Data figure")
        deck.bullets(s, 8.65, y + 0.1, 4.2, bottom - y, notes, size=14, gap=7)
    else:
        deck.bullets(s, 2.04, y, 10.8, bottom - y, notes, size=14.5, gap=7)
    if band:
        deck.band(s, band)
    return s


# =====================================================================================================================
# OVERVIEW
# =====================================================================================================================
SEC = "Overview"
deck.title_slide(
    "25PR602  ·  LAB 6",
    "Machine Learning for Electrical Engineering: Six Case Studies",
    ["Data and code walkthrough",
     ("Every dataset and every program, explained line by line", 16, MUTED, False),
     ("Vishakh K H, Assistant Professor", 20, TEXT, True),
     ("Department of Electrical and Electronics Engineering", 16, MUTED, False),
     ("October 2026", 16, MUTED, False)])

s = deck.frame("Lab 6 at a Glance", SEC)
cards = [("A", "Solar PV Power Prediction", "Linear Regression", "solar_pv_power.csv · 500 rows"),
         ("B", "Transformer Fault Diagnosis (DGA)", "Decision Tree", "transformer_dga.csv · 400 rows"),
         ("C", "Consumer Load Profile Grouping", "K-Means Clustering", "consumer_load_profiles.csv · 300 rows"),
         ("D", "Induction Motor Failure Prediction", "Logistic Regression", "motor_failure.csv · 500 rows"),
         ("E", "Power Quality Disturbances", "Support Vector Machine", "power_quality_events.csv · 500 rows"),
         ("F", "Day-Ahead Load Forecasting", "Neural Network", "substation_hourly_load.csv · 8,760 rows")]
for i, (letter, name, model, data) in enumerate(cards):
    x, y = 2.04 + (i % 3) * 3.68, 1.25 + (i // 3) * 2.35
    deck.rect(s, x, y, 3.45, 2.1, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06, name=f"Card {letter}")
    c = deck.rect(s, x + 0.2, y + 0.22, 0.62, 0.62, PRIMARY, shape=MSO_SHAPE.OVAL, name=f"Card {letter} letter")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, letter, 20, "FFFFFF", bold=True)
    deck.text(s, x + 0.98, y + 0.18, 2.35, 0.75, name, 14, TEXT, bold=True, anchor=MSO_ANCHOR.MIDDLE)
    deck.text(s, x + 0.2, y + 1.05, 3.1, 0.35, model, 14, PRIMARY, bold=True)
    deck.text(s, x + 0.2, y + 1.42, 3.1, 0.5, data, 11.5, MUTED)
deck.band(s, "Six real electrical problems, one model each: regression, classification and clustering")

s = deck.frame("The Workflow Used in Every Case", SEC)
steps = [("1", "Load", "Read the CSV file with pandas"),
         ("2", "Explore", "Statistics, plots and correlation"),
         ("3", "Prepare", "Split into train / test sets, transform and scale"),
         ("4", "Train", "Fit the model on the training set"),
         ("5", "Evaluate", "Metrics on unseen test data"),
         ("6", "Interpret", "Coefficients, rules, clusters, plots"),
         ("7", "Predict", "Apply the model to a new case")]
for i, (n, head, desc) in enumerate(steps):
    x = 2.04 + i * 1.55
    deck.rect(s, x, 1.6, 1.38, 2.9, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Step {n}")
    c = deck.rect(s, x + 0.39, 1.8, 0.6, 0.6, PRIMARY, shape=MSO_SHAPE.OVAL, name=f"Step {n} number")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, n, 18, "FFFFFF", bold=True)
    deck.text(s, x + 0.08, 2.55, 1.22, 0.4, head, 15, PRIMARY, bold=True, align=PP_ALIGN.CENTER)
    deck.text(s, x + 0.1, 3.0, 1.18, 1.4, desc, 12, TEXT, align=PP_ALIGN.CENTER)
    if i < len(steps) - 1:
        a = deck.rect(s, x + 1.40, 2.95, 0.13, 0.22, ACCENT, shape=MSO_SHAPE.ISOSCELES_TRIANGLE, name="Flow arrow")
        a.rotation = 90
deck.bullets(s, 2.04, 4.85, 10.8, 1.2, [
    "Test data is **never** used for training or for fitting the scaler – it measures how the model works on new data.",
    "Each script is self-contained: keep the CSV files in the same folder and run it in Jupyter or with `python`."],
    size=14, gap=6)
deck.band(s, "Same seven steps, different engineering problems")

code("Imports Shared by All Six Scripts", SEC, "A", 7, 13, [
    ("L7", "`numpy` (as `np`): fast numerical arrays and maths functions such as `log10`, `mean` and `abs`."),
    ("L8", "`pandas` (as `pd`): reads CSV files into **DataFrames** – tables with named columns."),
    ("L9", "`matplotlib.pyplot` (as `plt`): every plot in the lab – scatter, line, bar."),
    ("L10", "`train_test_split` divides the rows into training and test sets; `GridSearchCV` tries hyper-parameter "
            "combinations with cross-validation."),
    ("L11", "`StandardScaler` rescales each feature to mean 0 and standard deviation 1."),
    ("L12–13", "Metrics for regression (MAE, MSE, R²) and classification (accuracy, confusion matrix, ROC AUC) "
               "plus two plotting helpers."),
], band="Line 15 of each script then imports the model used in that case")

s = deck.frame("How the Six Datasets Were Generated", SEC)
deck.text(s, 2.04, 1.2, 10.8, 0.6, "All datasets come from one program, `generate_case_study_data.py`. Each is synthetic but "
          "follows the engineering relationship of its application, with realistic ranges and measurement noise.", 14, TEXT)
deck.table(s, [
    ["Case", "File", "Rows × columns", "Engineering basis used to generate the data"],
    ["A", "solar_pv_power.csv", "500 × 4", "PV equation, NOCT module temperature, −0.4 %/°C, 96 % inverter"],
    ["B", "transformer_dga.csv", "400 × 6", "IEC 60599 key-gas patterns for each fault type"],
    ["C", "consumer_load_profiles.csv", "300 × 6", "Load factor = average / peak; typical peak hours"],
    ["D", "motor_failure.csv", "500 × 5", "Logistic risk of vibration, temperature, load, hours"],
    ["E", "power_quality_events.csv", "500 × 6", "Synthesised 50 Hz waveforms → RMS, THD, crest factor"],
    ["F", "substation_hourly_load.csv", "8,760 × 7", "Daily, weekly, holiday and temperature-driven load"],
], 2.04, 2.05, [0.7, 3.1, 1.6, 5.4], size=11.5, row_h=0.42)
deck.band(s, "Run once: python generate_case_study_data.py → all seven CSV files")

code("Data Generator: Setup", SEC, None, 17, 20, [
    ("L17–18", "Only `numpy` and `pandas` are needed – the generator uses no machine-learning library."),
    ("L20", "`default_rng(2026)` creates a random-number generator with a **fixed seed**. Every run produces exactly "
            "the same datasets, so all students get identical numbers."),
    ("Why?", "A fixed seed makes results **reproducible** – essential when you compare your answers with the solution."),
], band="All random choices in the generator come from this one RNG", gen=True)

# =====================================================================================================================
# CASE A  Solar PV - Linear Regression
# =====================================================================================================================
SEC = "A  Solar PV"
deck.divider("Case Study A\nSolar PV Power Prediction", "Linear Regression  ·  solar_pv_power.csv", "art_A.png", SEC)
data_slide("A · Problem and Dataset", SEC, [
    "A **5 kW rooftop PV plant** – its output rises with irradiance and falls by about **0.4 % per °C** of module "
    "temperature above 25 °C.",
    "Grid operators need PV forecasts to schedule other generators.",
    "**Task:** predict the AC power from weather measurements – a **regression** problem.",
], [["Column", "Meaning", "Range"],
    ["Irradiance_Wm2", "Solar irradiance on the panel", "52 – 1049 W/m²"],
    ["Ambient_Temp_C", "Air temperature", "20 – 38 °C"],
    ["Module_Temp_C", "PV module temperature", "21 – 72 °C"],
    ["AC_Power_kW", "Inverter output (target)", "0.10 – 4.42 kW"]],
    [1.75, 2.45, 1.65], "Model: AC_Power = b0 + b1·Irradiance + b2·Ambient + b3·Module", size_note="500 rows")
code("A · How the PV Data Is Generated", SEC, None, 26, 33, [
    ("L26", "Function creating `n = 500` samples."),
    ("L27", "Irradiance drawn uniformly between 50 and 1050 W/m² (early morning to clear noon)."),
    ("L28", "Ambient temperature uniformly 20 – 38 °C."),
    ("L29", "**NOCT model:** the module is hotter than air by (NOCT − 20)/800 × G, with NOCT = 45 °C, plus ±1.5 °C noise."),
    ("L30", "DC power = 5 kW × G/1000, reduced by **0.4 % per °C** above 25 °C."),
    ("L31", "AC power = 96 % inverter efficiency + 0.08 kW measurement noise; `clip(…, 0)` prevents negative power."),
    ("L32–33", "Collect the four columns in a DataFrame, rounded to sensible precision."),
], gen=True)
pv = csv("solar_pv_power.csv")
sample_slide("A · Looking at the Data", SEC, pv.head(5), [2.7, 2.7, 2.7, 2.7], [
    "Power follows irradiance almost perfectly: correlation **0.996**.",
    "Module temperature also correlates (0.84) – but only because hot modules occur when the sun is strong.",
    "Ambient temperature alone has almost no correlation (−0.002).",
], fig="caseA_fig1.png")
code("A · Load and Describe the Data", SEC, "A", 15, 18, [
    ("L15", "Import `LinearRegression` – ordinary least-squares regression."),
    ("L17", "`pd.read_csv` loads the 500 rows into the DataFrame `pv`."),
    ("L18", "`describe()` gives count, mean, standard deviation, minimum, quartiles and maximum of every column; "
            "`round(2)` keeps the table readable."),
], band="Always look at ranges and units before building a model")
code("A · Plot the Data and Check Correlation", SEC, "A", 20, 26, [
    ("L20", "One figure with two side-by-side axes (1 row × 2 columns), 11 × 4 inches."),
    ("L21", "Left plot: irradiance vs AC power; `s=8` makes small dots."),
    ("L22", "Axis labels with units."),
    ("L23–24", "Right plot: module temperature vs AC power, in orange, with its labels."),
    ("L25", "`tight_layout()` stops labels overlapping; `show()` displays the figure."),
    ("L26", "`corr()` – Pearson correlation of every pair of columns (−1 … +1)."),
])
code("A · Split the Data and Train Two Models", SEC, "A", 28, 31, [
    ("L28", "Inputs X = all columns except the target (`drop`); target y = `AC_Power_kW`. 20 % of rows become the test "
            "set (400 train / 100 test); `random_state=42` gives the same split every time."),
    ("L30", "Model 1 uses **irradiance only**. Double brackets `[['…']]` keep X two-dimensional, as scikit-learn requires."),
    ("L31", "Model 2 uses **all three inputs**. `fit()` finds the coefficients that minimise the squared error."),
], band="Comparing a simple and a full model shows what the temperatures add")
code("A · Evaluate Both Models", SEC, "A", 33, 39, [
    ("L33", "Helper function: takes a name, a trained model and the test inputs."),
    ("L34", "Predict the AC power of the 100 test samples."),
    ("L35", "**R²** – fraction of the variance explained (1 = perfect). **MAE** – average absolute error in kW."),
    ("L36", "**RMSE** – square root of the mean squared error; penalises large errors more."),
    ("L38–39", "Build a table with one row per model and print it."),
], band="Result: R² 0.9930 (irradiance only) → 0.9951 (all inputs)")
code("A · Interpret the Model and Predict", SEC, "A", 41, 48, [
    ("L41", "Learned coefficients: +0.00458 kW per W/m², +0.0061 kW per °C ambient, **−0.0164 kW per °C** module."),
    ("L42", "Intercept b0 – the value when all inputs are zero."),
    ("L43", "Predictions for the test set."),
    ("L44", "Actual vs predicted scatter; the red dashed line y = x marks a perfect prediction."),
    ("L45", "Labels and title, then show."),
    ("L47", "A new operating point as a one-row DataFrame – the column names must match the training data."),
    ("L48", "Predicted output for 800 W/m², 32 °C air, 57 °C module: **3.34 kW**."),
])
fig_slide("A · Results", SEC, "caseA_fig2.png", [
    "Points lie on the y = x line – almost perfect fit.",
    "Adding temperatures cuts RMSE by about 16 %.",
    "The module-temperature coefficient is **negative**, as PV physics predicts.",
    "Ambient temperature gets a small positive weight: its heating effect is already captured by the module temperature "
    "(the inputs are correlated).",
], band="The coefficients make engineering sense – the model learned the PV physics", fig_w=5.2,
    table=([["Model", "R²", "MAE (kW)", "RMSE (kW)"],
            ["Irradiance only", "0.9930", "0.080", "0.095"],
            ["All features", "0.9951", "0.064", "0.080"]], [1.75, 0.95, 1.1, 1.15], 11.5))

# =====================================================================================================================
# CASE B  Transformer DGA - Decision Tree
# =====================================================================================================================
SEC = "B  Transformer DGA"
deck.divider("Case Study B\nTransformer Fault Diagnosis", "Decision Tree  ·  transformer_dga.csv", "art_B.png", SEC)
data_slide("B · Problem and Dataset", SEC, [
    "Faults inside an oil-filled transformer break down the oil and release gases – **Dissolved Gas Analysis (DGA)**.",
    "IEC 60599 key gases: **H₂** → partial discharge, **C₂H₄ / CH₄** → overheating, **C₂H₂** → arcing.",
    "**Task:** diagnose the fault type from five gas levels – a **4-class classification**.",
], [["Column", "Meaning"],
    ["H2_ppm", "Hydrogen (ppm)"],
    ["CH4_ppm", "Methane (ppm)"],
    ["C2H6_ppm", "Ethane (ppm)"],
    ["C2H4_ppm", "Ethylene (ppm)"],
    ["C2H2_ppm", "Acetylene (ppm)"],
    ["Fault_Type", "Normal / Partial Discharge / Thermal / Arcing"]],
    [1.75, 4.1], "A tree learns if-then rules on gas thresholds – just like a DGA standard", size_note="400 oil samples")
code("B · How the DGA Data Is Generated (1/2)", SEC, None, 39, 50, [
    ("L39–41", "`_lognormal` draws **log-uniform** values: gas levels spread over decades (1 ppm to 2000 ppm), as in "
               "real DGA results."),
    ("L44", "Function that builds the DGA dataset."),
    ("L45–50", "For each class: number of samples and the (low, high) ppm range of each gas. Arcing has acetylene up to "
               "450 ppm; normal oil below 3 ppm. Ranges **overlap** on purpose (incipient faults look almost normal)."),
], gen=True)
code("B · How the DGA Data Is Generated (2/2)", SEC, None, 51, 60, [
    ("L51", "Empty list to collect one DataFrame per class."),
    ("L52", "Loop over classes; `*ranges` collects the five gas ranges."),
    ("L53", "One column of random values per gas."),
    ("L54", "Put the five columns in a DataFrame with gas names."),
    ("L55", "Add the class label column."),
    ("L57", "Stack the four classes into one table."),
    ("L58–59", "Multiply by ~N(1, 0.05): **±5 % laboratory measurement error**; round to 0.1 ppm."),
    ("L60", "`sample(frac=1)` shuffles the rows; `reset_index` renumbers them."),
], gen=True)
dga = csv("transformer_dga.csv")
med = dga.groupby("Fault_Type").median().round(1).reset_index()
s = deck.frame("B · Looking at the Data", SEC)
deck.text(s, 2.04, 1.2, 10.8, 0.35, "Median gas level of each fault type (ppm)", 14, PRIMARY, bold=True)
deck.df_table(s, med, 2.04, 1.6, [2.6, 1.6, 1.6, 1.6, 1.6, 1.6], size=12, row_h=0.38)
deck.bullets(s, 2.04, 3.85, 10.8, 2.2, [
    "**Partial discharge:** very high H₂, almost no C₂H₄ or C₂H₂.",
    "**Thermal fault:** highest C₂H₄ and CH₄.",
    "**Arcing:** the only class with high C₂H₂ (acetylene).",
    "Classes are imbalanced: Normal 160, Thermal 100, Arcing 80, Partial discharge 60.",
], size=14.5, gap=6)
deck.band(s, "Each fault has a fingerprint gas – the tree should find it")
code("B · Load and Explore", SEC, "B", 15, 19, [
    ("L15", "Import the classifier and `plot_tree` for drawing it."),
    ("L17", "Read the 400 oil samples."),
    ("L18", "`value_counts()` – number of samples of each fault type (checks class balance)."),
    ("L19", "`groupby('Fault_Type').median()` – typical gas levels per class (table on the previous slide)."),
], band="Decision trees need no scaling: each split compares one feature with a threshold")
code("B · Train and Evaluate the Tree", SEC, "B", 21, 26, [
    ("L21", "X = the five gas columns; y = text labels (trees accept strings directly)."),
    ("L22", "75 / 25 split; `stratify=y` keeps the same class proportions in training and test sets."),
    ("L23", "`criterion='entropy'` chooses splits by information gain; `max_depth=4` limits the tree to four levels "
            "to avoid overfitting; `fit` grows the tree."),
    ("L24", "Predict the 100 test samples."),
    ("L25", "Accuracy = correct / total → **0.930**."),
    ("L26", "Precision, recall and F1-score for each fault type."),
])
code("B · Visualise, Interpret and Diagnose", SEC, "B", 27, 35, [
    ("L27", "Confusion matrix straight from the predictions; x labels rotated 30°."),
    ("L29", "A large figure so the tree is readable."),
    ("L30", "Draw every split; `filled=True` colours each box by its majority class."),
    ("L31", "Show the tree."),
    ("L32", "Feature importances: **C₂H₄ 0.50, C₂H₂ 0.25, H₂ 0.23** – the IEC key gases."),
    ("L34", "A new oil sample as a one-row DataFrame."),
    ("L35", "Diagnosis: **Arcing** (acetylene 150 ppm)."),
])
fig_slide("B · The Learned Decision Tree", SEC, "caseB_fig2.png", [], fig_w=10.8,
          band="Read the tree from the root: each box is a gas threshold test")
fig_slide("B · Results", SEC, "caseB_fig1.png", [
    "93 % of test samples diagnosed correctly.",
    "Normal oil is never missed (recall 1.00).",
    "Most errors are between Arcing and Partial discharge – both produce hydrogen.",
    "Depth 3 → 90 %, depth 4 → 93 %, unlimited → 96 %: deeper trees fit more detail but are harder to explain.",
], band="An interpretable model: the rules can be checked against IEC 60599", fig_w=5.0,
    table=([["Class", "Precision", "Recall"],
            ["Arcing", "0.94", "0.85"], ["Normal", "0.93", "1.00"],
            ["Partial discharge", "0.82", "0.93"], ["Thermal fault", "1.00", "0.88"]], [2.2, 1.35, 1.35], 11.5))

# =====================================================================================================================
# CASE C  Load profiles - K-Means
# =====================================================================================================================
SEC = "C  Load Profiles"
deck.divider("Case Study C\nConsumer Load Profile Grouping", "K-Means Clustering  ·  consumer_load_profiles.csv", "art_C.png", SEC)
data_slide("C · Problem and Dataset", SEC, [
    "Utilities group consumers with similar consumption to design **tariffs** and **demand response**.",
    "Smart meters give a daily summary for each of **300 consumers**.",
    "**Task:** find natural groups **without labels** – unsupervised **clustering**.",
    "`Actual_Category` is given only to check the result afterwards.",
], [["Column", "Meaning"],
    ["Consumer_ID", "C001 … C300"],
    ["Daily_Energy_kWh", "Average daily energy"],
    ["Peak_Demand_kW", "Maximum demand"],
    ["Load_Factor", "Average load / peak load"],
    ["Peak_Hour", "Hour of the daily peak (0–23)"],
    ["Actual_Category", "True type – for verification only"]],
    [2.1, 3.75], "K-Means places K centres and assigns each consumer to the nearest one", size_note="300 consumers")
code("C · How the Load Profiles Are Generated (1/3)", SEC, None, 66, 72, [
    ("L66", "Function building one row per consumer."),
    ("L67", "For each type: number of consumers, daily energy range, load-factor range and peak-hour range."),
    ("L68", "Residential: 5–15 kWh, low load factor 0.28–0.45, evening peak 19–22 h."),
    ("L69", "Commercial: 40–120 kWh, load factor 0.45–0.62, peak at 11–15 h."),
    ("L70", "Industrial: 400–1200 kWh, flat load (0.70–0.90), day-time peak 9–17 h."),
    ("L71", "Night-shift industry: 150–500 kWh, peak after midnight (0–4 h)."),
], gen=True)
code("C · How the Load Profiles Are Generated (2/3)", SEC, None, 73, 77, [
    ("L73", "Empty list to collect one DataFrame per consumer type."),
    ("L74", "Loop over the types; the tuple unpacking names every range (energy, load factor, hour)."),
    ("L75", "Daily energy, log-uniform – small and large consumers are both well represented."),
    ("L76", "Load factor, uniform within the type's range."),
    ("L77", "**Peak = energy / 24 / load factor** – the definition of load factor (average ÷ peak)."),
], gen=True, band="Average demand = daily energy / 24 h, so peak = average / load factor")
code("C · How the Load Profiles Are Generated (3/3)", SEC, None, 78, 83, [
    ("L78", "Peak hour: random integer in the type's range (`+ 1` because the upper limit is excluded)."),
    ("L79–80", "One DataFrame per type, including the true category for checking later."),
    ("L81", "Combine the four types and shuffle the rows."),
    ("L82", "Insert IDs C001 … C300 as the first column (`:03d` pads with zeros)."),
    ("L83", "Return the finished table."),
], gen=True)
lp = csv("consumer_load_profiles.csv")
sample_slide("C · Looking at the Data", SEC, lp.head(5), [1.4, 2.0, 1.9, 1.5, 1.4, 2.6], [
    "Daily energy ranges from **5 kWh to 1138 kWh** – more than 200 times.",
    "Without a transformation, the large industrial values would dominate every distance K-Means computes.",
    "Peak hour separates evening (homes), midday (offices) and night-time (night shifts) consumers.",
], band="Feature scaling matters for distance-based methods such as K-Means")
code("C · Load and Select Features", SEC, "C", 15, 19, [
    ("L15", "Import the `KMeans` algorithm."),
    ("L17", "Read the 300 consumers."),
    ("L18", "The four numerical features used for clustering – ID and category are excluded."),
    ("L19", "Summary statistics of the features."),
])
code("C · Transform, Scale and Choose K", SEC, "C", 21, 29, [
    ("L21", "Comment explaining why a log transform is needed."),
    ("L23", "Copy the features so the original DataFrame stays unchanged."),
    ("L24–25", "`log10` compresses energy (5 … 1138 → 0.7 … 3.1) and demand in the same way."),
    ("L26", "`StandardScaler` gives all four features mean 0 and standard deviation 1 – equal influence on distance."),
    ("L28", "**Elbow method:** fit K = 1 … 9; `inertia_` is the sum of squared distances to the cluster centres (SSE). "
            "`n_init=10` repeats each fit from 10 random starts."),
    ("L29", "Plot SSE against K; look for the 'elbow' where adding clusters stops helping."),
])
code("C · Cluster and Verify", SEC, "C", 31, 37, [
    ("L31", "Final model with **K = 4** (the elbow)."),
    ("L32", "Store each consumer's cluster number."),
    ("L33", "Mean of each feature per cluster – used to name the clusters."),
    ("L35", "Scatter of peak hour vs daily energy, coloured by cluster."),
    ("L36", "Log scale on the energy axis; labels and title."),
    ("L37", "`crosstab` compares clusters with the true categories."),
], band="Result: each cluster contains exactly one consumer type")
s = deck.frame("C · Results", SEC)
deck.fit_picture(s, FIG / "caseC_fig1.png", 2.04, 1.2, 4.6, 3.3, name="Elbow plot")
deck.fit_picture(s, FIG / "caseC_fig2.png", 2.04 + 4.75, 1.2, 4.6, 3.3, name="Cluster plot")
deck.table(s, [["Cluster", "Energy (kWh)", "Load factor", "Peak hour", "Name given"],
               ["0", "307.7", "0.71", "1.6", "Night-shift industry"],
               ["1", "9.4", "0.36", "20.4", "Residential"],
               ["2", "68.7", "0.53", "13.1", "Commercial"],
               ["3", "709.4", "0.79", "13.4", "Industrial"]],
           2.04, 4.62, [1.2, 2.0, 1.8, 1.8, 3.0], size=11.5, row_h=0.28)
deck.band(s, "Clusters are named from their features – labels were only used to confirm")

# =====================================================================================================================
# CASE D  Motor failure - Logistic Regression
# =====================================================================================================================
SEC = "D  Motor Failure"
deck.divider("Case Study D\nInduction Motor Failure Prediction", "Logistic Regression  ·  motor_failure.csv", "art_D.png", SEC)
data_slide("D · Problem and Dataset", SEC, [
    "**Predictive maintenance:** repair motors before they fail and stop a process.",
    "Risk grows with vibration (ISO 10816 alarm ≈ 7.1 mm/s), winding temperature, load and running hours.",
    "**Task:** estimate the **probability** that a motor fails within 30 days – binary classification.",
], [["Column", "Meaning"],
    ["Vibration_mm_s", "Vibration velocity, RMS (mm/s)"],
    ["Winding_Temp_C", "Stator winding temperature (°C)"],
    ["Load_pct", "Load, % of rating"],
    ["Running_Hours", "Hours since last overhaul"],
    ["Failure_30d", "1 = failed within 30 days, 0 = healthy"]],
    [2.0, 3.85], "Logistic regression: P(fail) = 1 / (1 + e^−(b0 + b1x1 + …))", size_note="500 motors")
code("D · How the Motor Data Is Generated (1/2)", SEC, None, 89, 93, [
    ("L89", "Function creating 500 motor records."),
    ("L90", "Vibration from a **gamma** distribution – most motors run smoothly, a few vibrate strongly; clipped 0.3–14 mm/s."),
    ("L91", "Winding temperature, normal around 85 °C (class F insulation limit 155 °C)."),
    ("L92", "Load: 40–120 % of the rating."),
    ("L93", "Running hours since the last overhaul: 0–60,000."),
], gen=True, band="Four condition-monitoring measurements per motor")
code("D · How the Motor Data Is Generated (2/2)", SEC, None, 94, 98, [
    ("L94", "Risk score z – a weighted sum of the four measurements; vibration has the largest weight."),
    ("L95", "Probability = sigmoid(z) = 1 / (1 + e^−z); the motor fails if a random number is below it – labels are "
            "noisy, like real life."),
    ("L96–98", "Collect the columns; `astype(int)` turns True/False into 1/0."),
], gen=True, band="The data follows a logistic model – exactly what logistic regression will try to recover")
mf = csv("motor_failure.csv")
means = mf.groupby("Failure_30d").mean().round(1).reset_index()
means["Failure_30d"] = means["Failure_30d"].map({0: "Healthy (316)", 1: "Failed (184)"})
s = deck.frame("D · Looking at the Data", SEC)
deck.text(s, 2.04, 1.2, 10.8, 0.35, "Average condition of healthy and failed motors", 14, PRIMARY, bold=True)
deck.df_table(s, means, 2.04, 1.6, [2.4, 2.1, 2.1, 1.9, 2.3], size=12, row_h=0.4)
deck.bullets(s, 2.04, 3.1, 10.8, 2.8, [
    "Failed motors vibrate about **twice** as much (5.1 vs 2.6 mm/s) and run 12 °C hotter.",
    "Load and running hours differ much less.",
    "37 % of the motors failed – the classes are moderately imbalanced, so accuracy alone is not enough; also check "
    "recall and ROC AUC.",
], size=14.5, gap=7)
deck.band(s, "Vibration is expected to be the strongest warning sign")
code("D · Load and Explore", SEC, "D", 15, 19, [
    ("L15", "Import `LogisticRegression`."),
    ("L17", "Read the 500 motor records."),
    ("L18", "Count healthy (0) and failed (1) motors."),
    ("L19", "Average of each feature for both groups (table on the previous slide)."),
])
code("D · Scale and Train", SEC, "D", 21, 26, [
    ("L21", "X = the four condition measurements; y = `Failure_30d`."),
    ("L22", "80 / 20 split, stratified so both sets have 37 % failures."),
    ("L23", "Fit the scaler on the **training data only** – no information from the test set leaks into training."),
    ("L24", "Train logistic regression on the scaled training data."),
    ("L25", "Predicted class (fail if probability ≥ 0.5)."),
    ("L26", "`predict_proba(…)[:, 1]` – the probability of class 1 (will fail) for each test motor."),
], band="Scaling makes the coefficients comparable with each other")
code("D · Evaluate, Interpret and Predict", SEC, "D", 27, 37, [
    ("L27", "Precision, recall and F1 with readable class names."),
    ("L28", "**ROC AUC = 0.941** – the chance that a failing motor gets a higher risk than a healthy one."),
    ("L29", "Coefficients on scaled inputs: **vibration 1.79**, temperature 1.20, load 0.45, hours 0.41."),
    ("L31", "Figure with two panels."),
    ("L32", "Confusion matrix (left)."),
    ("L33", "ROC curve: true-positive vs false-positive rate for every threshold (right)."),
    ("L36", "A new motor: 7.5 mm/s, 110 °C, 95 % load, 40,000 h."),
    ("L37", "Scale it with the **same** scaler, then predict: probability of failure **0.99**."),
])
s = deck.frame("D · Results", SEC)
deck.fit_picture(s, FIG / "caseD_fig1.png", 2.04, 1.2, 10.8, 3.45, name="Result figure")
deck.bullets(s, 2.04, 4.85, 10.8, 1.2, [
    "88 % accuracy and ROC AUC 0.94. Recall for failures is 0.81: **7 of the 37 failing test motors were missed**.",
    "In maintenance a missed failure costs more than an extra inspection – lower the 0.5 threshold to catch more.",
], size=14, gap=6)
deck.band(s, "Logistic regression gives a probability – a ready-made maintenance alarm level")

# =====================================================================================================================
# CASE E  Power quality - SVM
# =====================================================================================================================
SEC = "E  Power Quality"
deck.divider("Case Study E\nPower Quality Disturbances", "Support Vector Machine  ·  power_quality_events.csv", "art_E.png", SEC)
data_slide("E · Problem and Dataset", SEC, [
    "Power quality analysers record voltage disturbances that trip sensitive equipment.",
    "Each event = 10 cycles of the 50 Hz voltage, summarised by **five features** computed from the waveform.",
    "**Task:** classify the event – 5 classes, 100 events each.",
], [["Column", "Meaning"],
    ["RMS_Min_pu / RMS_Max_pu", "Lowest / highest one-cycle RMS (pu)"],
    ["THD_pct", "Total harmonic distortion (%)"],
    ["Crest_Factor", "Peak ÷ RMS (1.414 for a pure sine)"],
    ["Event_Duration_cycles", "Cycles outside 0.9–1.1 pu"],
    ["Event", "Normal / Sag / Swell / Harmonics / Interruption"]],
    [2.45, 3.4], "SVM finds the boundary with the widest margin between classes", size_note="500 events")
code("E · Generating Waveforms (1/2)", SEC, None, 104, 117, [
    ("L104–105", "Sampling 3200 Hz, 50 Hz supply, 10 cycles → 64 samples per cycle."),
    ("L108–111", "Time vector of 640 samples (0.2 s); amplitude 0.94–1.06 pu; pure sine wave."),
    ("L112–114", "For sag, swell or interruption choose a depth: sag 0.1–0.9, swell 1.1–1.8, interruption below 0.1 pu."),
    ("L115", "Duration 0.5–8 cycles."),
    ("L116", "Random start sample – events need not begin at a zero crossing."),
    ("L117", "Apply the new amplitude inside that time window."),
], gen=True)
code("E · Generating Waveforms (2/2)", SEC, None, 118, 125, [
    ("L118", "Multiply the sine wave by the amplitude envelope."),
    ("L119–120", "Every real supply has some distortion: 3rd ≤ 3.5 %, 5th ≤ 3 %, 7th ≤ 1.5 %."),
    ("L121–122", "A harmonics event has larger values: 3rd 3–15 %, 5th 2–10 %, 7th up to 5 %."),
    ("L123–124", "Add each harmonic with a random phase angle."),
    ("L125", "Add small measurement noise."),
], gen=True)
code("E · Extracting the Five Features", SEC, None, 128, 136, [
    ("L129", "RMS of each cycle: reshape to 10 × 64, mean of squares, square root."),
    ("L130", "FFT magnitude spectrum of the 10 cycles."),
    ("L131", "Bin spacing is 5 Hz, so the 50 Hz fundamental is bin 10 (= CYCLES)."),
    ("L132", "Bins of the 2nd … 15th harmonics."),
    ("L133", "Lowest and highest cycle RMS, × √2 to express them in per unit."),
    ("L134", "**THD** = √(sum of harmonic²) ÷ fundamental × 100 %."),
    ("L135", "**Crest factor** = peak ÷ RMS."),
    ("L136", "**Duration** = number of cycles with RMS outside 0.9–1.1 pu."),
], gen=True)
code("E · Building the Dataset", SEC, None, 139, 154, [
    ("L139–143", "For each of the 5 event types, create 100 waveforms and extract their features."),
    ("L144", "Round the features and add the label (`|` merges two dictionaries)."),
    ("L145", "Shuffle the 500 rows."),
    ("L148–154", "One example waveform of each type, saved for plotting in the lab."),
], gen=True)
fig_slide("E · Example Waveforms", SEC, "caseE_fig1.png", [
    "**Sag:** voltage drops for a few cycles (faults, motor starting).",
    "**Swell:** voltage rises (sudden load rejection).",
    "**Harmonics:** distorted shape (non-linear loads).",
    "**Interruption:** voltage almost zero.",
], band="The features turn 640 samples into five numbers per event", fig_w=6.0)
code("E · Plot the Example Waveforms", SEC, "E", 15, 21, [
    ("L15", "Import the support vector classifier `SVC`."),
    ("L17", "Read the example waveforms (one column per event type)."),
    ("L18", "Five plots stacked vertically, sharing the time axis."),
    ("L19", "`zip` pairs each axis with an event name."),
    ("L20", "Plot voltage against time in ms; same y-range for every plot."),
    ("L21", "Label the time axis and show."),
])
code("E · Prepare Data and Tune the SVM", SEC, "E", 23, 30, [
    ("L23", "Read the 500 feature rows."),
    ("L24", "Mean feature values of each event type."),
    ("L26", "X = five features; y = event name."),
    ("L27", "75 / 25 stratified split."),
    ("L28", "Fit the scaler on the training data – SVM is distance-based, so scaling is essential."),
    ("L29", "`GridSearchCV`: try C = 0.1 … 100 and gamma = 'scale' … 1 for an **RBF kernel**, each with 5-fold "
            "cross-validation (16 × 5 = 80 fits)."),
    ("L30", "Run the search; the best combination is refitted on all training data."),
], band="C controls how strictly errors are punished; gamma controls how curved the boundary is")
code("E · Evaluate and Classify", SEC, "E", 31, 40, [
    ("L31", "Best parameters found: C = 100, gamma = 'scale'."),
    ("L32–33", "Predict the test events → accuracy **0.952**."),
    ("L34", "Precision / recall per event type."),
    ("L35", "Confusion matrix."),
    ("L37–38", "Compare a **linear** kernel → 0.976: the engineered features already separate the classes almost linearly."),
    ("L39", "A new event: RMS min 0.45 pu, max 1.0, THD 1.5 %, crest factor 1.8, 5 cycles."),
    ("L40", "Predicted: **Sag**."),
])
fig_slide("E · Results", SEC, "caseE_fig2.png", [
    "Normal, Swell and Harmonics are classified perfectly.",
    "The few errors are between **Sag and Interruption** – a very deep sag looks like an interruption.",
    "The tuned RBF kernel (95.2 %) scored slightly below the linear kernel (97.6 %) on this test set: tuning chooses the "
    "best cross-validation score, not the best test score.",
], band="Good features matter more than a complex kernel", fig_w=5.4)

# =====================================================================================================================
# CASE F  Load forecasting - Neural Network
# =====================================================================================================================
SEC = "F  Load Forecast"
deck.divider("Case Study F\nDay-Ahead Load Forecasting", "Neural Network  ·  substation_hourly_load.csv", "art_F.png", SEC)
data_slide("F · Problem and Dataset", SEC, [
    "A distribution utility forecasts **each hour of tomorrow** to buy power and schedule generation.",
    "Load depends on the hour, weekday, holidays and temperature (air-conditioning).",
    "**Task:** predict the hourly load of a 110/11 kV substation – **non-linear regression**.",
], [["Column", "Meaning"],
    ["Datetime", "Date and hour (1 year, 2025)"],
    ["Hour / Day_of_Week / Month", "Calendar (Day_of_Week 0 = Monday)"],
    ["Is_Holiday", "1 = public holiday"],
    ["Temperature_C", "Temperature (°C)"],
    ["Load_MW", "Substation load (target)"]],
    [2.55, 3.3], "A neural network can learn the curved temperature and time-of-day effects", size_note="8,760 hours")
code("F · How the Load Data Is Generated (1/2)", SEC, None, 160, 170, [
    ("L161", "Hourly time stamps for one year."),
    ("L162", "Hour, weekday and day-of-year arrays."),
    ("L163–164", "Temperature: yearly wave (warmest in April–May) + daily wave (warmest mid-afternoon) + noise."),
    ("L165–167", "Daily shape: base 0.75 + **morning peak** at 10 h + **evening peak** at 20 h − night valley at 3:30 h."),
    ("L168", "Weekly effect: Sunday × 0.88, Saturday × 0.95."),
    ("L169–170", "Twelve random public holidays."),
], gen=True)
code("F · How the Load Data Is Generated (2/2)", SEC, None, 171, 179, [
    ("L171–173", "AR(1) noise: each hour keeps 80 % of the previous hour's random deviation – the load wanders slowly."),
    ("L174–175", "Air-conditioning use is highest around 17 h."),
    ("L176", "Cooling load ∝ (T − 26)^1.6 × usage – grows **faster than linearly** with temperature."),
    ("L177", "Total = 55 MW × daily × weekly shape × holiday reduction (15 %) + cooling + noise."),
    ("L178–179", "Collect the columns."),
], gen=True)
ld = csv("substation_hourly_load.csv")
sample_slide("F · Looking at the Data", SEC, ld.head(4), [2.4, 0.9, 1.6, 1.0, 1.3, 1.9, 1.7], [
    "Two daily peaks; lower load at weekends.",
    "Load rises steeply above about 27 °C.",
], fig="caseF_fig1.png", size=10.5)
code("F · Load Data and Create Lag Features", SEC, "F", 16, 26, [
    ("L16", "For tomorrow we know the hour, day, holiday, forecast temperature and past loads."),
    ("L18–20", "Import TensorFlow / Keras; fix the random seed."),
    ("L22", "Read the CSV; `parse_dates` turns the text into real date-times."),
    ("L23", "`shift(24)` – the load at the same hour **yesterday**."),
    ("L24", "`shift(168)` – the load at the same hour **last week**."),
    ("L25", "The first week has no lag values: drop those rows and renumber."),
    ("L26", "Show the first rows."),
])
code("F · Plot the Load", SEC, "F", 28, 31, [
    ("L28", "Figure with two panels."),
    ("L29", "Left: load for two weeks of March, using the date-time index."),
    ("L30", "Right: load against temperature, small transparent dots (8,592 points)."),
    ("L31", "Arrange and show (figure on the previous slide)."),
])
code("F · Time-Based Split and Baseline", SEC, "F", 33, 39, [
    ("L33", "Six inputs known one day ahead."),
    ("L34", "**Train on January–October, test on November–December.** Never shuffle time series – that would let "
            "the model see the future."),
    ("L35", "Fit the scaler on the training period only."),
    ("L36", "Scale training and test inputs."),
    ("L37", "Targets as NumPy arrays."),
    ("L39", "Baseline: Linear Regression with the same inputs."),
], band="A baseline tells you whether the neural network is worth its complexity")
code("F · Build and Train the Neural Network", SEC, "F", 41, 48, [
    ("L41", "`Sequential` stacks layers; `Input` takes the 6 features."),
    ("L42", "Hidden layer 1: 64 neurons with **ReLU** activation."),
    ("L43", "Hidden layer 2: 32 neurons with ReLU."),
    ("L44", "Output: 1 neuron, no activation – the load in MW."),
    ("L45", "Optimiser **Adam**; loss = mean squared error; also report MAE."),
    ("L46", "60 epochs, batches of 64 rows; 10 % of the training data kept for validation."),
    ("L47–48", "Plot training and validation loss per epoch."),
])
code("F · Evaluate and Compare", SEC, "F", 50, 62, [
    ("L50–52", "Helper returning MAE, RMSE and **MAPE** (mean absolute percentage error)."),
    ("L54", "Test predictions of both models; `ravel()` flattens the network's (n, 1) output."),
    ("L55", "Comparison table."),
    ("L57", "The first 168 hours (one week) of the test period."),
    ("L58–61", "Plot actual load and both forecasts."),
    ("L62", "Labels, title and legend."),
])
fig_slide("F · Results", SEC, "caseF_fig3.png", [
    "Both models follow the daily shape; the network follows the evening peaks more closely.",
    "Neural network error ≈ **3.0–3.2 %** vs 3.26 % for Linear Regression (the network's value varies slightly "
    "from run to run).",
    "Yesterday's and last week's loads carry most of the information, so the linear baseline is already strong.",
], band="Always compare a neural network with a simple baseline", fig_w=6.9,
    table=([["Model", "MAE", "MAPE"],
            ["Linear Regression", "1.39 MW", "3.26 %"],
            ["Neural Network", "≈1.3 MW", "≈3.1 %"]], [1.95, 0.95, 0.95], 11.5))

# =====================================================================================================================
# SUMMARY
# =====================================================================================================================
SEC = "Summary"
s = deck.frame("Comparing the Six Models", SEC)
deck.table(s, [
    ["Case", "Problem type", "Model", "Key metric", "Result"],
    ["A  Solar PV", "Regression", "Linear Regression", "R², RMSE", "R² 0.995"],
    ["B  Transformer DGA", "4-class classification", "Decision Tree", "Accuracy", "93 %"],
    ["C  Load profiles", "Clustering (no labels)", "K-Means", "Elbow / SSE", "4 groups, all correct"],
    ["D  Motor failure", "Binary classification", "Logistic Regression", "ROC AUC, recall", "AUC 0.94"],
    ["E  Power quality", "5-class classification", "SVM", "Accuracy", "95–98 %"],
    ["F  Load forecast", "Non-linear regression", "Neural Network", "MAPE", "≈ 3.1 %"],
], 2.04, 1.3, [2.2, 2.4, 2.2, 1.9, 2.1], size=12, row_h=0.5)
deck.band(s, "Match the model to the question: a number, a class, a group or a probability")

s = deck.frame("How to Choose a Model", SEC)
guide = [("Linear Regression", "Predict a number when the relationship is close to linear. Fast and easy to explain."),
         ("Decision Tree", "Classes with if-then rules an engineer can check. No scaling needed."),
         ("K-Means", "Find groups when there are no labels. Scale the features first."),
         ("Logistic Regression", "Yes/no outcome with a probability – risk scores and alarms."),
         ("SVM", "Clear class boundaries from good features; tune C and gamma."),
         ("Neural Network", "Complex non-linear patterns with plenty of data – compare with a baseline.")]
for i, (m, d) in enumerate(guide):
    x, y = 2.04 + (i % 2) * 5.5, 1.3 + (i // 2) * 1.55
    deck.rect(s, x, y, 5.25, 1.35, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Guide {m}")
    c = deck.rect(s, x + 0.2, y + 0.38, 0.6, 0.6, PRIMARY, shape=MSO_SHAPE.OVAL, name=f"Guide {m} icon")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, "ABCDEF"[i], 18, "FFFFFF", bold=True)
    deck.text(s, x + 1.0, y + 0.15, 4.1, 0.35, m, 15, PRIMARY, bold=True)
    deck.text(s, x + 1.0, y + 0.52, 4.1, 0.8, d, 12.5, TEXT)
deck.band(s, "Start simple, measure on test data, add complexity only when it helps")

s = deck.frame("Practice Exercises", SEC)
exercises = [
    "Remove `Ambient_Temp_C` from the inputs. Does R² change? Explain with the correlation matrix.",
    "Train trees with `max_depth` = 2, 3, 4, 6 and None. Plot training and test accuracy against depth.",
    "Run K-Means **without** the log transform. How do the clusters change?",
    "Lower the decision threshold from 0.5 to 0.3. How do precision and recall of 'Will fail' change?",
    "Train a `DecisionTreeClassifier` on the PQ features and compare it with the SVM.",
    "Add `Month` as an input and retrain. Why can this hurt when the test months never appear in training?"]
for i, ex in enumerate(exercises):
    x, y = 2.04 + (i % 2) * 5.5, 1.3 + (i // 2) * 1.55
    deck.rect(s, x, y, 5.25, 1.35, TINT, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08, name=f"Exercise {i + 1}")
    c = deck.rect(s, x + 0.2, y + 0.38, 0.6, 0.6, ACCENT, shape=MSO_SHAPE.OVAL, name=f"Exercise {i + 1} badge")
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    deck.rich(p, "ABCDEF"[i], 18, "2B2B2B", bold=True)
    deck.text(s, x + 1.0, y + 0.12, 4.1, 1.15, ex, 13.5, TEXT, anchor=MSO_ANCHOR.MIDDLE)
deck.band(s, "Submit one notebook with all six cases, outputs and short answers")

s = deck.new_slide()
deck.rect(s, 0, 0, 13.333, 7.5, PRIMARY, name="Closing background")
deck.fit_picture(s, D / "assets" / "art_overview.png", 7.6, 1.0, 5.0, 4.8, name="Closing illustration")
deck.text(s, 0.55, 2.2, 7.0, 1.2, "Questions?", 44, "FFFFFF", bold=True, anchor=MSO_ANCHOR.BOTTOM)
deck.rect(s, 0.55, 3.55, 1.20, 0.06, "FFFFFF", name="Closing rule")
deck.text(s, 0.55, 3.75, 7.0, 1.6, ["Lab 6: Machine Learning for Electrical Engineering",
                                    "Datasets, scripts and the solution notebook are on Microsoft Teams"], 18, SUBTLE)
deck.fit_picture(s, D / "assets" / "logo_white.png", 0.55, 5.8, 3.0, 0.9, name="Amrita logo")

out = D / "Lab 6 ML Case Studies - Code Walkthrough.pptx"
deck.save(out)
print("saved", out.name, "slides:", deck.n)
for w in deck.warnings:
    print("WARNING", w)
