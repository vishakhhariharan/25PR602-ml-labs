"""
25PR602 Lab 6 - Case Study A: Solar PV Power Prediction – Linear Regression

Keep the CSV files in the same folder as this script.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)

from sklearn.linear_model import LinearRegression

pv = pd.read_csv('solar_pv_power.csv')
print(pv.describe().round(2))

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].scatter(pv.Irradiance_Wm2, pv.AC_Power_kW, s=8)
ax[0].set_xlabel('Irradiance (W/m²)'); ax[0].set_ylabel('AC power (kW)')
ax[1].scatter(pv.Module_Temp_C, pv.AC_Power_kW, s=8, color='tab:orange')
ax[1].set_xlabel('Module temperature (°C)'); ax[1].set_ylabel('AC power (kW)')
plt.tight_layout(); plt.show()
print(pv.corr().round(3))

X_tr, X_te, y_tr, y_te = train_test_split(pv.drop(columns='AC_Power_kW'), pv.AC_Power_kW, test_size=0.2, random_state=42)

simple = LinearRegression().fit(X_tr[['Irradiance_Wm2']], y_tr)
multi = LinearRegression().fit(X_tr, y_tr)

def reg_metrics(name, model, X):
    p = model.predict(X)
    return {'Model': name, 'R2': r2_score(y_te, p), 'MAE (kW)': mean_absolute_error(y_te, p),
            'RMSE (kW)': mean_squared_error(y_te, p) ** 0.5}

print(pd.DataFrame([reg_metrics('Irradiance only', simple, X_te[['Irradiance_Wm2']]),
              reg_metrics('All features', multi, X_te)]).round(4))

print('Coefficients:', dict(zip(X_tr.columns, multi.coef_.round(5))))
print('Intercept   :', round(multi.intercept_, 4))
p = multi.predict(X_te)
plt.scatter(y_te, p, s=10); plt.plot([0, 5], [0, 5], 'r--')
plt.xlabel('Actual power (kW)'); plt.ylabel('Predicted power (kW)'); plt.title('Actual vs predicted'); plt.show()

new_pv = pd.DataFrame({'Irradiance_Wm2': [800], 'Ambient_Temp_C': [32], 'Module_Temp_C': [57]})
print('Predicted AC power: %.2f kW' % multi.predict(new_pv)[0])
