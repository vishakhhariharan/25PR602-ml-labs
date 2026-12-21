"""
25PR602 Lab 6 - Case Study F: Day-Ahead Hourly Load Forecasting – Neural Network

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

# For the next day we know the hour, day, holiday and forecast temperature, plus the load measured yesterday and last week at the same hour.

import tensorflow as tf
from tensorflow import keras
tf.random.set_seed(42)

ld = pd.read_csv('substation_hourly_load.csv', parse_dates=['Datetime'])
ld['Load_lag24'] = ld.Load_MW.shift(24)     # load at the same hour yesterday
ld['Load_lag168'] = ld.Load_MW.shift(168)   # load at the same hour last week
ld = ld.dropna().reset_index(drop=True)
print(ld.head())

fig, ax = plt.subplots(1, 2, figsize=(12, 4))
ld.set_index('Datetime').Load_MW['2025-03-03':'2025-03-16'].plot(ax=ax[0], title='Two weeks of load')
ax[1].scatter(ld.Temperature_C, ld.Load_MW, s=2, alpha=0.3); ax[1].set_xlabel('Temperature (°C)'); ax[1].set_ylabel('Load (MW)')
plt.tight_layout(); plt.show()

feat = ['Hour', 'Day_of_Week', 'Is_Holiday', 'Temperature_C', 'Load_lag24', 'Load_lag168']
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
plt.xlabel('Epoch'); plt.ylabel('MSE'); plt.legend(); plt.show()

def fc_metrics(name, p):
    return {'Model': name, 'MAE (MW)': mean_absolute_error(yte, p),
            'RMSE (MW)': mean_squared_error(yte, p) ** 0.5, 'MAPE (%)': 100 * np.mean(np.abs((yte - p) / yte))}

p_lr = lr_f.predict(Xte); p_nn = nn.predict(Xte, verbose=0).ravel()
print(pd.DataFrame([fc_metrics('Linear Regression', p_lr), fc_metrics('Neural Network', p_nn)]).round(3))

week = slice(0, 168)
plt.figure(figsize=(12, 4))
plt.plot(test.Datetime.values[week], yte[week], label='Actual', lw=2)
plt.plot(test.Datetime.values[week], p_nn[week], label='Neural network')
plt.plot(test.Datetime.values[week], p_lr[week], label='Linear regression', alpha=0.7)
plt.ylabel('Load (MW)'); plt.title('First week of November – forecast vs actual'); plt.legend(); plt.show()
