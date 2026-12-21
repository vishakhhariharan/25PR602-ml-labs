"""Write the Lab 6 (ML case studies) solution notebook."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("<h1 align='center' style='color:purple'>Experiment 6: Machine Learning for Electrical Engineering – Case Studies</h1>\n\n"
   "Solutions for the six case studies. Keep all CSV files in the same folder as this notebook.")
code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)""")

# ---------------- A ----------------
md("<h2 style='color:purple'>Case Study A: Solar PV Power Prediction – Linear Regression</h2>")
code("""from sklearn.linear_model import LinearRegression

pv = pd.read_csv('solar_pv_power.csv')
pv.describe().round(2)""")
code("""fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].scatter(pv.Irradiance_Wm2, pv.AC_Power_kW, s=8)
ax[0].set_xlabel('Irradiance (W/m²)'); ax[0].set_ylabel('AC power (kW)')
ax[1].scatter(pv.Module_Temp_C, pv.AC_Power_kW, s=8, color='tab:orange')
ax[1].set_xlabel('Module temperature (°C)'); ax[1].set_ylabel('AC power (kW)')
plt.tight_layout(); plt.show()
pv.corr().round(3)""")
code("""X_tr, X_te, y_tr, y_te = train_test_split(pv.drop(columns='AC_Power_kW'), pv.AC_Power_kW, test_size=0.2, random_state=42)

simple = LinearRegression().fit(X_tr[['Irradiance_Wm2']], y_tr)
multi = LinearRegression().fit(X_tr, y_tr)

def reg_metrics(name, model, X):
    p = model.predict(X)
    return {'Model': name, 'R2': r2_score(y_te, p), 'MAE (kW)': mean_absolute_error(y_te, p),
            'RMSE (kW)': mean_squared_error(y_te, p) ** 0.5}

pd.DataFrame([reg_metrics('Irradiance only', simple, X_te[['Irradiance_Wm2']]),
              reg_metrics('All features', multi, X_te)]).round(4)""")
code("""print('Coefficients:', dict(zip(X_tr.columns, multi.coef_.round(5))))
print('Intercept   :', round(multi.intercept_, 4))
p = multi.predict(X_te)
plt.scatter(y_te, p, s=10); plt.plot([0, 5], [0, 5], 'r--')
plt.xlabel('Actual power (kW)'); plt.ylabel('Predicted power (kW)'); plt.title('Actual vs predicted'); plt.show()""")
code("""new_pv = pd.DataFrame({'Irradiance_Wm2': [800], 'Ambient_Temp_C': [32], 'Module_Temp_C': [57]})
print('Predicted AC power: %.2f kW' % multi.predict(new_pv)[0])""")

# ---------------- B ----------------
md("<h2 style='color:purple'>Case Study B: Transformer Fault Diagnosis (DGA) – Decision Tree</h2>")
code("""from sklearn.tree import DecisionTreeClassifier, plot_tree

dga = pd.read_csv('transformer_dga.csv')
print(dga.Fault_Type.value_counts())
dga.groupby('Fault_Type').median().round(1)""")
code("""X = dga.drop(columns='Fault_Type'); y = dga.Fault_Type
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
tree = DecisionTreeClassifier(criterion='entropy', max_depth=4, random_state=42).fit(X_tr, y_tr)
y_pred = tree.predict(X_te)
print('Accuracy: %.3f' % accuracy_score(y_te, y_pred))
print(classification_report(y_te, y_pred))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, xticks_rotation=30); plt.show()""")
code("""plt.figure(figsize=(16, 7))
plot_tree(tree, feature_names=X.columns, class_names=tree.classes_, filled=True, fontsize=8)
plt.show()
pd.Series(tree.feature_importances_, index=X.columns).sort_values(ascending=False).round(3)""")
code("""new_gas = pd.DataFrame({'H2_ppm': [450], 'CH4_ppm': [180], 'C2H6_ppm': [40], 'C2H4_ppm': [220], 'C2H2_ppm': [150]})
print('Diagnosed fault:', tree.predict(new_gas)[0])""")

# ---------------- C ----------------
md("<h2 style='color:purple'>Case Study C: Consumer Load Profile Clustering – K-Means</h2>")
code("""from sklearn.cluster import KMeans

lp = pd.read_csv('consumer_load_profiles.csv')
features = ['Daily_Energy_kWh', 'Peak_Demand_kW', 'Load_Factor', 'Peak_Hour']
lp[features].describe().round(2)""")
md("Energy and demand vary from a few kWh to over 1000 kWh, so they are log-transformed before scaling.")
code("""Xc = lp[features].copy()
Xc['Daily_Energy_kWh'] = np.log10(Xc['Daily_Energy_kWh'])
Xc['Peak_Demand_kW'] = np.log10(Xc['Peak_Demand_kW'])
Xc_s = StandardScaler().fit_transform(Xc)

sse = [KMeans(n_clusters=k, n_init=10, random_state=0).fit(Xc_s).inertia_ for k in range(1, 10)]
plt.plot(range(1, 10), sse, 'o-'); plt.xlabel('K'); plt.ylabel('SSE'); plt.title('Elbow method'); plt.show()""")
code("""km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(Xc_s)
lp['Cluster'] = km.labels_
lp.groupby('Cluster')[features].mean().round(2)""")
code("""plt.scatter(lp.Peak_Hour, lp.Daily_Energy_kWh, c=lp.Cluster, cmap='tab10', s=15)
plt.yscale('log'); plt.xlabel('Peak hour'); plt.ylabel('Daily energy (kWh, log)'); plt.title('Consumer clusters'); plt.show()
pd.crosstab(lp.Cluster, lp.Actual_Category)""")

# ---------------- D ----------------
md("<h2 style='color:purple'>Case Study D: Induction Motor Failure Prediction – Logistic Regression</h2>")
code("""from sklearn.linear_model import LogisticRegression

mf = pd.read_csv('motor_failure.csv')
print(mf.Failure_30d.value_counts())
mf.groupby('Failure_30d').mean().round(1)""")
code("""X = mf.drop(columns='Failure_30d'); y = mf.Failure_30d
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
sc = StandardScaler().fit(X_tr)
logm = LogisticRegression().fit(sc.transform(X_tr), y_tr)
y_pred = logm.predict(sc.transform(X_te))
y_prob = logm.predict_proba(sc.transform(X_te))[:, 1]
print(classification_report(y_te, y_pred, target_names=['Healthy', 'Will fail']))
print('ROC AUC: %.3f' % roc_auc_score(y_te, y_prob))
pd.Series(logm.coef_[0], index=X.columns).round(3)""")
code("""fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, display_labels=['Healthy', 'Will fail'], ax=ax[0])
RocCurveDisplay.from_predictions(y_te, y_prob, ax=ax[1])
plt.tight_layout(); plt.show()""")
code("""new_motor = pd.DataFrame({'Vibration_mm_s': [7.5], 'Winding_Temp_C': [110], 'Load_pct': [95], 'Running_Hours': [40000]})
print('Probability of failure within 30 days: %.2f' % logm.predict_proba(sc.transform(new_motor))[0, 1])""")

# ---------------- E ----------------
md("<h2 style='color:purple'>Case Study E: Power Quality Disturbance Classification – SVM</h2>")
code("""from sklearn.svm import SVC

wf = pd.read_csv('power_quality_example_waveforms.csv')
fig, axs = plt.subplots(5, 1, figsize=(10, 9), sharex=True)
for a, col in zip(axs, ['Normal', 'Sag', 'Swell', 'Harmonics', 'Interruption']):
    a.plot(wf.Time_s * 1000, wf[col]); a.set_ylabel(col); a.set_ylim(-2, 2); a.grid(True)
axs[-1].set_xlabel('Time (ms)'); plt.tight_layout(); plt.show()""")
code("""pq = pd.read_csv('power_quality_events.csv')
pq.groupby('Event').mean().round(3)""")
code("""X = pq.drop(columns='Event'); y = pq.Event
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
sc_pq = StandardScaler().fit(X_tr)
grid = GridSearchCV(SVC(kernel='rbf'), {'C': [0.1, 1, 10, 100], 'gamma': ['scale', 0.01, 0.1, 1]}, cv=5)
grid.fit(sc_pq.transform(X_tr), y_tr)
print('Best parameters:', grid.best_params_)
y_pred = grid.predict(sc_pq.transform(X_te))
print('Test accuracy: %.3f' % accuracy_score(y_te, y_pred))
print(classification_report(y_te, y_pred))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, xticks_rotation=30); plt.show()""")
code("""lin = SVC(kernel='linear').fit(sc_pq.transform(X_tr), y_tr)
print('Linear-kernel test accuracy: %.3f' % lin.score(sc_pq.transform(X_te), y_te))
new_event = pd.DataFrame({'RMS_Min_pu': [0.45], 'RMS_Max_pu': [1.0], 'THD_pct': [1.5], 'Crest_Factor': [1.8], 'Event_Duration_cycles': [5]})
print('Predicted event:', grid.predict(sc_pq.transform(new_event))[0])""")

# ---------------- F ----------------
md("<h2 style='color:purple'>Case Study F: Day-Ahead Hourly Load Forecasting – Neural Network</h2>\n"
   "For the next day we know the hour, day, holiday and forecast temperature, plus the load measured "
   "yesterday and last week at the same hour.")
code("""import tensorflow as tf
from tensorflow import keras
tf.random.set_seed(42)

ld = pd.read_csv('substation_hourly_load.csv', parse_dates=['Datetime'])
ld['Load_lag24'] = ld.Load_MW.shift(24)     # load at the same hour yesterday
ld['Load_lag168'] = ld.Load_MW.shift(168)   # load at the same hour last week
ld = ld.dropna().reset_index(drop=True)
ld.head()""")
code("""fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ld.set_index('Datetime').Load_MW['2025-03-03':'2025-03-16'].plot(ax=ax[0], title='Two weeks of load')
ax[1].scatter(ld.Temperature_C, ld.Load_MW, s=2, alpha=0.3); ax[1].set_xlabel('Temperature (°C)'); ax[1].set_ylabel('Load (MW)')
plt.tight_layout(); plt.show()""")
code("""feat = ['Hour', 'Day_of_Week', 'Is_Holiday', 'Temperature_C', 'Load_lag24', 'Load_lag168']
train = ld[ld.Datetime < '2025-11-01']; test = ld[ld.Datetime >= '2025-11-01']   # time-based split
sc_f = StandardScaler().fit(train[feat])
Xtr, Xte = sc_f.transform(train[feat]), sc_f.transform(test[feat])
ytr, yte = train.Load_MW.values, test.Load_MW.values

lr_f = LinearRegression().fit(Xtr, ytr)

nn = keras.Sequential([keras.Input(shape=(len(feat),)),
                       keras.layers.Dense(64, activation='relu'),
                       keras.layers.Dense(32, activation='relu'),
                       keras.layers.Dense(1)])
nn.compile(optimizer='adam', loss='mse', metrics=['mae'])
hist = nn.fit(Xtr, ytr, epochs=60, batch_size=64, validation_split=0.1, verbose=0)
plt.plot(hist.history['loss'], label='Training'); plt.plot(hist.history['val_loss'], label='Validation')
plt.xlabel('Epoch'); plt.ylabel('MSE'); plt.legend(); plt.show()""")
code("""def fc_metrics(name, p):
    return {'Model': name, 'MAE (MW)': mean_absolute_error(yte, p),
            'RMSE (MW)': mean_squared_error(yte, p) ** 0.5, 'MAPE (%)': 100 * np.mean(np.abs((yte - p) / yte))}

p_lr = lr_f.predict(Xte); p_nn = nn.predict(Xte, verbose=0).ravel()
pd.DataFrame([fc_metrics('Linear Regression', p_lr), fc_metrics('Neural Network', p_nn)]).round(3)""")
code("""week = slice(0, 168)
plt.figure(figsize=(12, 4))
plt.plot(test.Datetime.values[week], yte[week], label='Actual', lw=2)
plt.plot(test.Datetime.values[week], p_nn[week], label='Neural network')
plt.plot(test.Datetime.values[week], p_lr[week], label='Linear regression', alpha=0.7)
plt.ylabel('Load (MW)'); plt.title('First week of November – forecast vs actual'); plt.legend(); plt.show()""")

md("<h2 style='color:purple'>Summary</h2>\n\n"
   "| Case | Problem type | Model | Key metric |\n|---|---|---|---|\n"
   "| A Solar PV | Regression | Linear Regression | R², RMSE |\n"
   "| B Transformer DGA | Multi-class classification | Decision Tree | Accuracy, confusion matrix |\n"
   "| C Load profiles | Clustering (unsupervised) | K-Means | Elbow / SSE |\n"
   "| D Motor failure | Binary classification (probability) | Logistic Regression | Recall, ROC AUC |\n"
   "| E Power quality | Multi-class, non-linear boundaries | SVM (RBF) | Accuracy |\n"
   "| F Day-ahead load forecasting | Non-linear regression / time series | Neural Network | MAE, MAPE |")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
