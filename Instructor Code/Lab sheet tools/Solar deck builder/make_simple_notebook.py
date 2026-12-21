"""Write Solar_PV_Beginner.ipynb - a very simple, heavily explained notebook for first-time Python / ML students."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("""# Predicting Solar Power with Machine Learning

Our college has a **10 kW solar PV plant** on the roof. Every hour of 2025 we recorded:

* the **sunlight** falling on the panels (irradiance, W/m²)
* the **air temperature** (°C)
* the **power** produced by the plant (kW)

**Goal:** teach the computer the link between sunlight, temperature and power, and then use it to
**predict tomorrow's solar power** from tomorrow's weather forecast.

> How to run: click on a grey code box and press **Shift + Enter**. Run the boxes one by one, from top to bottom.""")

md("""## Step 1 – Open the toolbox
Python has ready-made *libraries* (toolboxes).
* **pandas** – works with tables, like Excel
* **matplotlib** – draws graphs""")
code("""import pandas as pd                  # pd is a short nickname for pandas
import matplotlib.pyplot as plt      # plt is a short nickname for the plotting tool""")

md("""## Step 2 – Read the data file
`read_csv` opens a CSV file (a table that Excel can also open) and stores it in a variable called `data`.""")
code("""data = pd.read_csv("solar_pv_hourly.csv")""")
code("""data.head()      # show the first 5 rows of the table""")
code("""len(data)        # how many rows (hours) are in the table?""")

md("""## Step 3 – Look at the data with graphs
Before any machine learning, always **look** at the data.""")
code("""# Graph 1: one day of the plant (1 January 2025)
one_day = data[data["Date"] == "2025-01-01"]      # keep only the rows of 1 January

plt.plot(one_day["Time_Hour"], one_day["PV_Power_kW"], marker="o")
plt.xlabel("Hour of the day")
plt.ylabel("PV power (kW)")
plt.title("Solar power on 1 January 2025")
plt.show()""")
code("""# Graph 2: sunlight vs power, for every hour of the year
plt.scatter(data["Irradiance_W_m2"], data["PV_Power_kW"], s=2)
plt.xlabel("Sunlight (W/m²)")
plt.ylabel("PV power (kW)")
plt.title("More sunlight gives more power")
plt.show()""")

md("""## Step 4 – Choose the inputs and the output
* **Inputs (X):** what we know – the hour, the sunlight and the temperature
* **Output (y):** what we want to predict – the PV power""")
code("""inputs = ["Time_Hour", "Irradiance_W_m2", "Temperature_C"]

X = data[inputs]           # the input columns
y = data["PV_Power_kW"]    # the output column""")

md("""## Step 5 – Keep some data aside for testing
Like a student who studies with some questions and is **tested with new questions**,
we train the model with 80 % of the rows and test it with the other 20 %.""")
code("""from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=1)""")
code("""print("Rows for training:", len(X_train))
print("Rows for testing :", len(X_test))""")

md("""## Step 6 – Create the model and train it
**Linear Regression** finds the best straight-line rule:

  power = a × hour + b × sunlight + c × temperature + d

`fit` means *learn the numbers a, b, c and d from the training data*.""")
code("""from sklearn.linear_model import LinearRegression

model = LinearRegression()      # an empty model
model.fit(X_train, y_train)     # the model learns from the training rows""")

md("""## Step 7 – Test the model on new rows
The model has never seen the test rows. We ask it to predict their power and compare with the real power.""")
code("""predicted = model.predict(X_test)      # predictions for the test rows""")
code("""comparison = pd.DataFrame({"Real power (kW)": y_test.values, "Predicted power (kW)": predicted})
comparison.head(10).round(2)""")
code("""from sklearn.metrics import mean_absolute_error

error = mean_absolute_error(y_test, predicted)
print("On average the prediction is wrong by", round(error, 2), "kW")""")
code("""plt.scatter(y_test, predicted, s=4)
plt.plot([0, 10], [0, 10], color="red")       # the red line = perfect prediction
plt.xlabel("Real power (kW)")
plt.ylabel("Predicted power (kW)")
plt.title("Predicted vs real power")
plt.show()""")

md("""## Step 8 – What did the model learn?
Each input gets a number (a coefficient). It tells how much the power changes when that input goes up by 1.""")
code("""print("Hour       :", round(model.coef_[0], 4), "kW for 1 hour later")
print("Sunlight   :", round(model.coef_[1], 4), "kW for 1 W/m² more")
print("Temperature:", round(model.coef_[2], 4), "kW for 1 °C hotter")""")

md("""## Step 9 – Predict one hour yourself
What power do we expect at 12:00 with 800 W/m² of sunlight and 30 °C?""")
code("""one_hour = pd.DataFrame({"Time_Hour": [12], "Irradiance_W_m2": [800], "Temperature_C": [30]})

model.predict(one_hour)""")

md("""## Step 10 – Predict tomorrow's solar power
The weather department gives a **forecast** for tomorrow (31 December 2025): sunlight and temperature for every hour.
We give these to the model and it predicts the power for every hour.""")
code("""tomorrow = pd.read_csv("tomorrow_weather.csv")
tomorrow[["Time_Hour", "Irradiance_W_m2", "Temperature_C"]]""")
code("""tomorrow["Predicted_Power_kW"] = model.predict(tomorrow[inputs])

# no sunlight means no power (the straight line can give small negative numbers at night)
tomorrow.loc[tomorrow["Irradiance_W_m2"] == 0, "Predicted_Power_kW"] = 0

tomorrow[["Time_Hour", "Predicted_Power_kW"]].round(2)""")
code("""plt.bar(tomorrow["Time_Hour"], tomorrow["Predicted_Power_kW"], color="orange")
plt.xlabel("Hour of the day")
plt.ylabel("Predicted power (kW)")
plt.title("Forecast of tomorrow's solar power")
plt.show()""")
code("""# each value lasts one hour, so energy (kWh) = sum of the hourly power (kW)
energy = tomorrow["Predicted_Power_kW"].sum()
print("Tomorrow the plant should produce about", round(energy, 1), "kWh")""")

md("""## Step 11 – Was the forecast right?
The day after, we can compare the forecast with what the plant really produced (`tomorrow_actual.csv`).""")
code("""actual = pd.read_csv("tomorrow_actual.csv")

plt.plot(tomorrow["Time_Hour"], actual["PV_Power_kW"], marker="o", label="Real")
plt.plot(tomorrow["Time_Hour"], tomorrow["Predicted_Power_kW"], marker="s", label="Forecast")
plt.xlabel("Hour of the day")
plt.ylabel("PV power (kW)")
plt.legend()
plt.show()

print("Forecast:", round(energy, 1), "kWh    Real:", round(actual["PV_Power_kW"].sum(), 1), "kWh")""")

md("""## Try it yourself
1. Change the sunlight in Step 9 to 400 W/m². What happens to the power?
2. In Step 4, use only `"Irradiance_W_m2"` as the input. Is the error bigger or smaller?
3. Draw the graph of Step 3 for another day, for example `"2025-07-15"` (a monsoon day).
4. Make tomorrow cloudy: multiply tomorrow's sunlight by 0.5 before Step 10. How much energy now?""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
