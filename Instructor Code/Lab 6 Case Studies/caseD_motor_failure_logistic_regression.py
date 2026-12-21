"""
25PR602 Lab 6 - Case Study D: Induction Motor Failure Prediction – Logistic Regression

Keep the CSV files in the same folder as this script.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)

from sklearn.linear_model import LogisticRegression

mf = pd.read_csv('motor_failure.csv')
print(mf.Failure_30d.value_counts())
print(mf.groupby('Failure_30d').mean().round(1))

X = mf.drop(columns='Failure_30d'); y = mf.Failure_30d
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
sc = StandardScaler().fit(X_tr)
logm = LogisticRegression().fit(sc.transform(X_tr), y_tr)
y_pred = logm.predict(sc.transform(X_te))
y_prob = logm.predict_proba(sc.transform(X_te))[:, 1]
print(classification_report(y_te, y_pred, target_names=['Healthy', 'Will fail']))
print('ROC AUC: %.3f' % roc_auc_score(y_te, y_prob))
print(pd.Series(logm.coef_[0], index=X.columns).round(3))

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, display_labels=['Healthy', 'Will fail'], ax=ax[0])
RocCurveDisplay.from_predictions(y_te, y_prob, ax=ax[1])
plt.tight_layout(); plt.show()

new_motor = pd.DataFrame({'Vibration_mm_s': [7.5], 'Winding_Temp_C': [110], 'Load_pct': [95], 'Running_Hours': [40000]})
print('Probability of failure within 30 days: %.2f' % logm.predict_proba(sc.transform(new_motor))[0, 1])
