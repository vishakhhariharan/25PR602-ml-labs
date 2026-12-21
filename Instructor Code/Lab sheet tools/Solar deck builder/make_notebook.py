"""Write Solar_PV_Forecast.ipynb in the style of Untitled3.ipynb, plus a tomorrow-forecast section."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("# Solar PV Power Prediction and Tomorrow's Forecast\n"
   "Hourly data of a 10 kW rooftop PV plant for 2025 (`solar_pv_hourly.csv`). We train models to predict the PV power "
   "and then forecast every hour of **tomorrow** (31 Dec 2025) from the weather forecast in `tomorrow_weather.csv`.")

md("## 1. Load and explore the data")
code("import pandas as pd")
code("import matplotlib.pyplot as plt")
code('df = pd.read_csv("solar_pv_hourly.csv")')
code("df")
code("df.head()")
code("df.info()")
code("df.describe()")
code("""plt.scatter(df["Time_Hour"], df["PV_Power_kW"], s=5)
plt.xlabel("Hour of the day")
plt.ylabel("PV Power (kW)")
plt.title("PV power at each hour of the day")
plt.show()""")
code("""# one week of data (15 readings per day, 5:00 - 19:00)
week = df.head(15 * 7)
plt.figure(figsize=(10, 4))
plt.plot(week["PV_Power_kW"].values, marker=".")
plt.xlabel("Reading number (first week of January)")
plt.ylabel("PV Power (kW)")
plt.title("PV power - first week")
plt.show()""")
code("""import seaborn as sns
corr = df.corr(numeric_only=True)
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm")
plt.show()""")

md("## 2. Inputs and output")
code("""X = df[["Time_Hour",
        "Irradiance_W_m2",
        "Temperature_C",
        "Humidity_percent",
        "Wind_Speed_m_s",
        "Day_of_Year",
        "Previous_Hour_PV_Power_kW"]]""")
code('y = df["PV_Power_kW"]')
code("""from sklearn.model_selection import train_test_split

X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.2,
    random_state=42
)""")

md("## 3. Decision Tree")
code("""from sklearn.tree import DecisionTreeRegressor

dt = DecisionTreeRegressor(random_state=42)

dt.fit(X_train, y_train)

y_pred_dt = dt.predict(X_test)""")
code("""from sklearn.metrics import mean_absolute_error, r2_score

mae = mean_absolute_error(y_test, y_pred_dt)
print("MAE:", mae)
print("R2 :", r2_score(y_test, y_pred_dt))""")
code("""plt.figure(figsize=(8,5))

plt.plot(y_test.values[:100], label="Actual")
plt.plot(y_pred_dt[:100], label="Predicted")

plt.xlabel("Sample")
plt.ylabel("PV Power (kW)")
plt.title("Actual vs Predicted PV Power - Decision Tree")
plt.legend()
plt.show()""")

md("## 4. Linear Regression")
code("""from sklearn.linear_model import LinearRegression

lr = LinearRegression()
lr.fit(X_train, y_train)

y_pred_lr = lr.predict(X_test)
print("MAE:", mean_absolute_error(y_test, y_pred_lr))
print("R2 :", r2_score(y_test, y_pred_lr))""")
code("""plt.figure(figsize=(8,5))

plt.plot(y_test.values[:100], label="Actual")
plt.plot(y_pred_lr[:100], label="Predicted")

plt.xlabel("Sample")
plt.ylabel("PV Power (kW)")
plt.title("Actual vs Predicted PV Power - Linear Regression")
plt.legend()
plt.show()""")

md("## 5. Random Forest (many trees averaged)")
code("""from sklearn.ensemble import RandomForestRegressor

rf = RandomForestRegressor(n_estimators=200, random_state=42)
rf.fit(X_train, y_train)

y_pred_rf = rf.predict(X_test)""")
code("""results = pd.DataFrame({
    "Model": ["Decision Tree", "Linear Regression", "Random Forest"],
    "MAE (kW)": [mean_absolute_error(y_test, y_pred_dt),
                 mean_absolute_error(y_test, y_pred_lr),
                 mean_absolute_error(y_test, y_pred_rf)],
    "R2": [r2_score(y_test, y_pred_dt), r2_score(y_test, y_pred_lr), r2_score(y_test, y_pred_rf)]
})
results.round(3)""")

md("## 6. Forecast tomorrow's solar power\n"
   "Tomorrow's weather forecast gives the irradiance, temperature, humidity and wind for every hour. "
   "The only input we do **not** know is `Previous_Hour_PV_Power_kW`, so we predict hour by hour: "
   "at 5:00 the previous hour is night (0 kW), and each predicted hour becomes the *previous hour* of the next one.")
code("""tomorrow = pd.read_csv("tomorrow_weather.csv")
tomorrow""")
code("""def forecast_day(model, weather):
    previous = 0.0                                  # 4:00 is night - no PV power
    predictions = []
    for _, row in weather.iterrows():
        inputs = pd.DataFrame([{
            "Time_Hour": row["Time_Hour"],
            "Irradiance_W_m2": row["Irradiance_W_m2"],
            "Temperature_C": row["Temperature_C"],
            "Humidity_percent": row["Humidity_percent"],
            "Wind_Speed_m_s": row["Wind_Speed_m_s"],
            "Day_of_Year": row["Day_of_Year"],
            "Previous_Hour_PV_Power_kW": previous}])
        p = model.predict(inputs)[0]
        p = min(max(p, 0), 10)                      # between 0 and the 10 kW rating
        if row["Irradiance_W_m2"] == 0:
            p = 0.0                                 # no sun, no power
        predictions.append(p)
        previous = p                                # feeds the next hour
    return predictions

tomorrow["Forecast_LR_kW"] = forecast_day(lr, tomorrow)
tomorrow["Forecast_RF_kW"] = forecast_day(rf, tomorrow)
tomorrow[["Time_Hour", "Irradiance_W_m2", "Temperature_C", "Forecast_LR_kW", "Forecast_RF_kW"]].round(2)""")
code("""print("Tomorrow's energy forecast - Linear Regression: %.1f kWh" % tomorrow["Forecast_LR_kW"].sum())
print("Tomorrow's energy forecast - Random Forest    : %.1f kWh" % tomorrow["Forecast_RF_kW"].sum())

plt.figure(figsize=(9,5))
plt.bar(tomorrow["Time_Hour"], tomorrow["Forecast_RF_kW"], color="orange", label="Random Forest forecast")
plt.plot(tomorrow["Time_Hour"], tomorrow["Forecast_LR_kW"], "o-", color="tab:blue", label="Linear Regression forecast")
plt.xlabel("Hour of the day")
plt.ylabel("PV Power (kW)")
plt.title("Forecast of tomorrow's solar power (31 Dec 2025)")
plt.legend()
plt.show()""")

md("## 7. How good was the forecast?\n`tomorrow_actual.csv` contains the power that was really produced tomorrow.")
code("""actual = pd.read_csv("tomorrow_actual.csv")
tomorrow["Actual_kW"] = actual["PV_Power_kW"]

for name in ["Forecast_LR_kW", "Forecast_RF_kW"]:
    print(name, " MAE = %.3f kW" % mean_absolute_error(tomorrow["Actual_kW"], tomorrow[name]),
          "  energy error = %.1f kWh" % (tomorrow[name].sum() - tomorrow["Actual_kW"].sum()))
print("Actual energy produced: %.1f kWh" % tomorrow["Actual_kW"].sum())

plt.figure(figsize=(9,5))
plt.plot(tomorrow["Time_Hour"], tomorrow["Actual_kW"], "k-", lw=3, label="Actual")
plt.plot(tomorrow["Time_Hour"], tomorrow["Forecast_LR_kW"], "o--", label="Linear Regression")
plt.plot(tomorrow["Time_Hour"], tomorrow["Forecast_RF_kW"], "s--", label="Random Forest")
plt.xlabel("Hour of the day")
plt.ylabel("PV Power (kW)")
plt.title("Tomorrow: forecast vs actual")
plt.legend()
plt.show()""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3 (ipykernel)", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
