"""
25PR602 Lab 6 - Case Study E: Power Quality Disturbance Classification – SVM

Keep the CSV files in the same folder as this script.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)

from sklearn.svm import SVC

wf = pd.read_csv('power_quality_example_waveforms.csv')
fig, axs = plt.subplots(5, 1, figsize=(10, 9), sharex=True)
for a, col in zip(axs, ['Normal', 'Sag', 'Swell', 'Harmonics', 'Interruption']):
    a.plot(wf.Time_s * 1000, wf[col]); a.set_ylabel(col); a.set_ylim(-2, 2); a.grid(True)
axs[-1].set_xlabel('Time (ms)'); plt.tight_layout(); plt.show()

pq = pd.read_csv('power_quality_events.csv')
print(pq.groupby('Event').mean().round(3))

X = pq.drop(columns='Event'); y = pq.Event
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
sc_pq = StandardScaler().fit(X_tr)
grid = GridSearchCV(SVC(kernel='rbf'), {'C': [0.1, 1, 10, 100], 'gamma': ['scale', 0.01, 0.1, 1]}, cv=5)
grid.fit(sc_pq.transform(X_tr), y_tr)
print('Best parameters:', grid.best_params_)
y_pred = grid.predict(sc_pq.transform(X_te))
print('Test accuracy: %.3f' % accuracy_score(y_te, y_pred))
print(classification_report(y_te, y_pred))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, xticks_rotation=30); plt.show()

lin = SVC(kernel='linear').fit(sc_pq.transform(X_tr), y_tr)
print('Linear-kernel test accuracy: %.3f' % lin.score(sc_pq.transform(X_te), y_te))
new_event = pd.DataFrame({'RMS_Min_pu': [0.45], 'RMS_Max_pu': [1.0], 'THD_pct': [1.5], 'Crest_Factor': [1.8], 'Event_Duration_cycles': [5]})
print('Predicted event:', grid.predict(sc_pq.transform(new_event))[0])
