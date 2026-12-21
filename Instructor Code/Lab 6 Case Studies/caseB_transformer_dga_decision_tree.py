"""
25PR602 Lab 6 - Case Study B: Transformer Fault Diagnosis (DGA) – Decision Tree

Keep the CSV files in the same folder as this script.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)

from sklearn.tree import DecisionTreeClassifier, plot_tree

dga = pd.read_csv('transformer_dga.csv')
print(dga.Fault_Type.value_counts())
print(dga.groupby('Fault_Type').median().round(1))

X = dga.drop(columns='Fault_Type'); y = dga.Fault_Type
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
tree = DecisionTreeClassifier(criterion='entropy', max_depth=4, random_state=42).fit(X_tr, y_tr)
y_pred = tree.predict(X_te)
print('Accuracy: %.3f' % accuracy_score(y_te, y_pred))
print(classification_report(y_te, y_pred))
ConfusionMatrixDisplay.from_predictions(y_te, y_pred, xticks_rotation=30); plt.show()

plt.figure(figsize=(16, 7))
plot_tree(tree, feature_names=X.columns, class_names=tree.classes_, filled=True, fontsize=8)
plt.show()
print(pd.Series(tree.feature_importances_, index=X.columns).sort_values(ascending=False).round(3))

new_gas = pd.DataFrame({'H2_ppm': [450], 'CH4_ppm': [180], 'C2H6_ppm': [40], 'C2H4_ppm': [220], 'C2H2_ppm': [150]})
print('Diagnosed fault:', tree.predict(new_gas)[0])
