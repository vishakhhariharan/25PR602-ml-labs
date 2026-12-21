"""
25PR602 Lab 6 - Case Study C: Consumer Load Profile Clustering – K-Means

Keep the CSV files in the same folder as this script.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (mean_absolute_error, mean_squared_error, r2_score, accuracy_score,
                             classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, RocCurveDisplay)

from sklearn.cluster import KMeans

lp = pd.read_csv('consumer_load_profiles.csv')
features = ['Daily_Energy_kWh', 'Peak_Demand_kW', 'Load_Factor', 'Peak_Hour']
print(lp[features].describe().round(2))

# Energy and demand vary from a few kWh to over 1000 kWh, so they are log-transformed before scaling.

Xc = lp[features].copy()
Xc['Daily_Energy_kWh'] = np.log10(Xc['Daily_Energy_kWh'])
Xc['Peak_Demand_kW'] = np.log10(Xc['Peak_Demand_kW'])
Xc_s = StandardScaler().fit_transform(Xc)

sse = [KMeans(n_clusters=k, n_init=10, random_state=0).fit(Xc_s).inertia_ for k in range(1, 10)]
plt.plot(range(1, 10), sse, 'o-'); plt.xlabel('K'); plt.ylabel('SSE'); plt.title('Elbow method'); plt.show()

km = KMeans(n_clusters=4, n_init=10, random_state=0).fit(Xc_s)
lp['Cluster'] = km.labels_
print(lp.groupby('Cluster')[features].mean().round(2))

plt.scatter(lp.Peak_Hour, lp.Daily_Energy_kWh, c=lp.Cluster, cmap='tab10', s=15)
plt.yscale('log'); plt.xlabel('Peak hour'); plt.ylabel('Daily energy (kWh, log)'); plt.title('Consumer clusters'); plt.show()
print(pd.crosstab(lp.Cluster, lp.Actual_Category))
