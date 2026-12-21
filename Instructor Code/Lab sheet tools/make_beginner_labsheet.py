"""Beginner lab sheet: Predicting Solar Power using Machine Learning (same format as Labs 1-6)."""
import sys
from pathlib import Path

template, out_dir, line_fig = sys.argv[1], sys.argv[2], sys.argv[3]
sys.argv = [sys.argv[0], template, out_dir]          # build_labs reads its paths from sys.argv
sys.path.insert(0, str(Path(__file__).parent))
from build_labs import LabSheet  # noqa: E402

s = LabSheet(1, "Predicting Solar Power using Machine Learning")

s.heading("Objectives")
s.numbered([
    "To understand the basic idea of **Machine Learning** – learning a rule from examples.",
    "To read and explore a dataset in Python using **pandas** and **matplotlib**.",
    "To train a **Linear Regression** model using the **scikit-learn** library.",
    "To test the model and measure its error.",
    "To predict **tomorrow's solar power** of a rooftop PV plant from the weather forecast.",
])

s.heading("Introduction")
s.para("In normal programming we write the rules ourselves. In **Machine Learning (ML)** we give the computer many "
       "examples with their answers, and the computer finds the rule by itself. The learned rule is called a "
       "**model**. Once the model is trained, it can give answers for new cases it has never seen.")
s.para("The college has a **10 kW solar PV plant** on its roof. Its power changes every hour with the **sunlight "
       "(irradiance)** and the **temperature**. Engineers need to know tomorrow's solar power to plan the use of grid "
       "power, batteries and diesel generators. In this experiment the computer learns the link between the weather "
       "and the PV power from one year of recorded data, and then predicts tomorrow's power.")
s.para("**Linear Regression** is the simplest ML model. It finds the straight line (or flat surface) that is closest "
       "to all the recorded points. With three inputs the rule is:")
s.equation("Power = a × Hour + b × Sunlight + c × Temperature + d")
s.para("where:")
s.bullets([
    "**Power** = predicted PV power (kW) – the **output (y)**",
    "**Hour, Sunlight, Temperature** = the **inputs (X)**",
    "**a, b, c, d** = numbers found by the model during **training**",
])
s.picture(line_fig, "Figure 1: Linear regression draws the best straight line through the recorded points (one input shown)",
          width_in=5.0)
s.para("To check whether the model has really learned, we keep some rows aside. The model **trains** on 80 % of the "
       "rows and is **tested** on the remaining 20 % – just like a student who studies with some questions and is "
       "examined with new ones.")

s.heading("Dataset Description")
s.para("The file **solar_pv_hourly.csv** contains the readings of the rooftop PV plant for every hour from 5:00 to "
       "19:00 of the year 2025 (**5,460 rows**). The columns used in this experiment are:")
s.table([
    ["Column", "Description"],
    ["Date", "Date of the reading"],
    ["Time_Hour", "Hour of the day (5 – 19)"],
    ["Irradiance_W_m2", "Sunlight falling on the panels (0 – 1050 W/m²)"],
    ["Temperature_C", "Air temperature (°C)"],
    ["PV_Power_kW", "Power produced by the plant (0 – 10 kW) – the output"],
])
s.para("Two more files are given for the last part of the experiment:")
s.bullets([
    "**tomorrow_weather.csv** – the weather forecast (hour, sunlight, temperature) for tomorrow, 31 December 2025",
    "**tomorrow_actual.csv** – the power the plant really produced on that day (to check the forecast)",
])

s.subheading("Software Required")
s.bullets([
    "Python 3 with **Jupyter Notebook** (for example, the Anaconda distribution)",
    "Libraries: **pandas**, **matplotlib**, **scikit-learn**",
])

s.subheading("Procedure")
s.numbered([
    "Open Jupyter Notebook and create a new notebook in the folder that contains the three CSV files.",
    "Import the libraries pandas and matplotlib.",
    "Read the dataset using **pd.read_csv()** and display the first rows using **head()**.",
    "Draw graphs to understand the data.",
    "Select the inputs (X) and the output (y).",
    "Split the data into training (80 %) and testing (20 %) sets.",
    "Create a Linear Regression model and train it using **fit()**.",
    "Predict the test rows using **predict()** and calculate the error.",
    "Read tomorrow's weather forecast and predict tomorrow's power for every hour.",
    "Calculate tomorrow's energy and compare it with the actual value.",
])
s.para("Run each code cell by pressing **Shift + Enter**. Run the cells from top to bottom.")

s.subheading("Part A: Read and Look at the Data")
s.numbered([
    "Import the libraries: **import pandas as pd** and **import matplotlib.pyplot as plt**.",
    "Read the file: **data = pd.read_csv(\"solar_pv_hourly.csv\")**.",
    "Display the first 5 rows using **data.head()** and count the rows using **len(data)**.",
    "Draw a line graph of **PV power vs hour** for 1 January 2025.",
    "Draw a scatter graph of **PV power vs sunlight** for all the rows.",
    "Write what you observe from the two graphs.",
])

s.subheading("Part B: Train and Test the Model")
s.numbered([
    ("Select the inputs and the output:", [
        "inputs = [\"Time_Hour\", \"Irradiance_W_m2\", \"Temperature_C\"]",
        "X = data[inputs]   and   y = data[\"PV_Power_kW\"]",
    ]),
    "Split the data using **train_test_split(X, y, test_size=0.2, random_state=1)**.",
    "Record the number of training rows and testing rows.",
    "Create the model using **model = LinearRegression()** and train it using **model.fit(X_train, y_train)**.",
    "Predict the test rows using **predicted = model.predict(X_test)**.",
    "Display a table of real and predicted power for the first 10 test rows.",
    "Calculate the **mean absolute error (MAE)** using **mean_absolute_error(y_test, predicted)**.",
    "Draw a scatter graph of predicted vs real power with the line y = x.",
])
s.code("from sklearn.linear_model import LinearRegression\nmodel = LinearRegression()\nmodel.fit(X_train, y_train)")

s.subheading("Part C: Understand the Model and Predict One Hour")
s.numbered([
    "Display the learned numbers using **model.coef_** (a, b, c) and **model.intercept_** (d).",
    "Write in words how the power changes when the sunlight increases by 100 W/m².",
    "Predict the power at 12:00 with a sunlight of 800 W/m² and a temperature of 30 °C.",
    "Repeat for a sunlight of 400 W/m² and compare.",
])

s.subheading("Part D: Predict Tomorrow's Solar Power")
s.numbered([
    "Read tomorrow's weather forecast: **tomorrow = pd.read_csv(\"tomorrow_weather.csv\")**.",
    "Predict the power for every hour: **tomorrow[\"Predicted_Power_kW\"] = model.predict(tomorrow[inputs])**.",
    "Set the predicted power to 0 for the hours with no sunlight.",
    "Draw a bar graph of the predicted power for each hour.",
    "Calculate tomorrow's energy: **energy = tomorrow[\"Predicted_Power_kW\"].sum()** (each value lasts 1 hour, so "
    "the sum of the kW values gives kWh).",
    "Read **tomorrow_actual.csv**, plot the real and predicted power on one graph and compare the energy.",
])

s.heading("Observations")
s.table([
    ["Quantity", "Value"],
    ["Number of rows in the dataset", ""],
    ["Number of training rows", ""],
    ["Number of testing rows", ""],
    ["Mean absolute error (kW)", ""],
    ["a (Hour)", ""],
    ["b (Sunlight)", ""],
    ["c (Temperature)", ""],
    ["d (Intercept)", ""],
])
s.table([
    ["Hour", "Sunlight (W/m²)", "Temperature (°C)", "Predicted Power (kW)"],
    ["12", "800", "30", ""],
    ["12", "400", "30", ""],
])
s.para("**Tomorrow's forecast:**")
s.table([["Hour", "Predicted Power (kW)", "Actual Power (kW)"]] + [[str(h), "", ""] for h in range(7, 19)])
s.blank_line("Tomorrow's predicted energy (kWh)")
s.blank_line("Tomorrow's actual energy (kWh)")

s.heading("Questions")
s.numbered([
    "What is the difference between normal programming and machine learning?",
    "Why do we test the model on rows that were not used for training?",
    "Which input has the biggest effect on the PV power? How did you find out?",
    "Why does the predicted power become slightly lower when the temperature increases?",
    "Tomorrow's forecast is not exactly equal to the actual power. Give two reasons.",
])

s.heading("Result")
s.para("A Linear Regression model was trained to predict the power of a 10 kW solar PV plant. The mean absolute error "
       "on the test data was __________ kW, and tomorrow's energy was predicted as __________ kWh against an actual "
       "value of __________ kWh.")
print(s.save("Solar Power Prediction Lab - Beginners.docx"))
