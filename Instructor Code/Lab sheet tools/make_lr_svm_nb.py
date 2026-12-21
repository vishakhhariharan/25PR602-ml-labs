"""Write the Lab 4 (Logistic Regression + SVM) solution notebook."""
import sys

import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s))
code = lambda s: cells.append(nbf.v4.new_code_cell(s))

md("<h1 align='center' style='color:purple'>Experiment 4: Fault Detection in a Distribution Feeder using "
   "Logistic Regression and SVM</h1>\n\n"
   "Dataset: `line_fault_data.csv` – phase-A RMS voltage and current measured by the relay at the head of a "
   "400 V (230 V phase-to-neutral) distribution feeder, simulated in **OpenDSS** with `generate_line_fault_data.py`. "
   "Labels: **0 = Normal** (normal load, overload) and **1 = Fault** (short circuit, open conductor).")

code("""import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             confusion_matrix, ConfusionMatrixDisplay, classification_report)""")

md("<h4 style='color:purple'>Load and explore the dataset</h4>")
code("""df = pd.read_csv("line_fault_data.csv")
print(df.shape)
df.head()""")
code("""df.describe()""")
code("""df["Fault"].value_counts()""")
code("""df.groupby('Condition')[['Voltage_V', 'Current_A']].agg(['min', 'mean', 'max']).round(1)""")
md("Fault currents reach a few kA while an open conductor gives almost zero current, so the current axis "
   "is drawn on a **log scale** (currents below 1 A are shown at 1 A).")
code("""colors = {'Normal': 'green', 'Overload': 'orange', 'Short circuit': 'red', 'Open conductor': 'purple'}
for cond, grp in df.groupby('Condition'):
    plt.scatter(grp.Voltage_V, grp.Current_A.clip(lower=1), s=12, color=colors[cond], label=cond)
plt.yscale('log')
plt.xlabel('RMS Voltage (V)')
plt.ylabel('RMS Current (A, log scale)')
plt.title('Relay measurements from OpenDSS')
plt.legend()
plt.show()

normal, fault = df[df.Fault == 0], df[df.Fault == 1]""")

md("<h4 style='color:purple'>Train / test split and feature scaling</h4>")
code("""X = df[['Voltage_V', 'Current_A']].values
y = df['Fault'].values
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)
print(X_train_s.shape, X_test_s.shape)""")

md("<h4 style='color:purple'>Helper functions</h4>")
code("""def evaluate(name, model):
    y_pred = model.predict(X_test_s)
    return {'Model': name,
            'Accuracy': accuracy_score(y_test, y_pred),
            'Precision': precision_score(y_test, y_pred),
            'Recall': recall_score(y_test, y_pred),
            'F1-Score': f1_score(y_test, y_pred)}


def plot_boundary(model, title):
    v = df.Voltage_V
    xx, yy = np.meshgrid(np.linspace(v.min() - 5, v.max() + 5, 300),
                         np.geomspace(1, df.Current_A.max() * 1.2, 300))
    grid = scaler.transform(np.c_[xx.ravel(), yy.ravel()])
    zz = model.predict(grid).reshape(xx.shape)
    plt.contourf(xx, yy, zz, alpha=0.25, cmap='RdYlGn_r')
    plt.scatter(normal.Voltage_V, normal.Current_A.clip(lower=1), s=10, color='green', label='Normal')
    plt.scatter(fault.Voltage_V, fault.Current_A.clip(lower=1), s=10, color='red', label='Fault')
    if hasattr(model, 'support_'):
        sv = scaler.inverse_transform(model.support_vectors_)
        plt.scatter(sv[:, 0], sv[:, 1].clip(1), s=40, facecolors='none', edgecolors='k', label='Support vectors')
    plt.yscale('log')
    plt.xlabel('RMS Voltage (V)')
    plt.ylabel('RMS Current (A, log scale)')
    plt.title(title)
    plt.legend()
    plt.show()""")

md("<h3 style='color:purple'>Part A: Logistic Regression</h3>")
code("""log_reg = LogisticRegression()
log_reg.fit(X_train_s, y_train)
print('Weights  :', log_reg.coef_)
print('Intercept:', log_reg.intercept_)""")
code("""y_pred_lr = log_reg.predict(X_test_s)
print(classification_report(y_test, y_pred_lr, target_names=['Normal', 'Fault']))
ConfusionMatrixDisplay(confusion_matrix(y_test, y_pred_lr), display_labels=['Normal', 'Fault']).plot()
plt.title('Logistic Regression')
plt.show()""")
code("""plot_boundary(log_reg, 'Logistic Regression decision boundary')""")
md("Probability of fault predicted by the sigmoid for the first five test samples:")
code("""pd.DataFrame({'Voltage_V': X_test[:5, 0], 'Current_A': X_test[:5, 1],
              'P(Fault)': log_reg.predict_proba(X_test_s[:5])[:, 1].round(3),
              'Actual': y_test[:5]})""")

md("<h3 style='color:purple'>Part B: Support Vector Machine – Linear Kernel</h3>")
code("""svm_lin = SVC(kernel='linear', C=1.0)
svm_lin.fit(X_train_s, y_train)
print('Number of support vectors per class:', svm_lin.n_support_)
print(classification_report(y_test, svm_lin.predict(X_test_s), target_names=['Normal', 'Fault']))
plot_boundary(svm_lin, 'SVM (linear kernel)')""")

md("<h3 style='color:purple'>Part C: SVM with Non-linear Kernels</h3>")
code("""svm_rbf = SVC(kernel='rbf', C=1.0, gamma='scale')
svm_rbf.fit(X_train_s, y_train)
print(classification_report(y_test, svm_rbf.predict(X_test_s), target_names=['Normal', 'Fault']))
ConfusionMatrixDisplay(confusion_matrix(y_test, svm_rbf.predict(X_test_s)), display_labels=['Normal', 'Fault']).plot()
plt.title('SVM (RBF kernel)')
plt.show()
plot_boundary(svm_rbf, 'SVM (RBF kernel)')""")
code("""svm_poly = SVC(kernel='poly', degree=3, C=1.0)
svm_poly.fit(X_train_s, y_train)
plot_boundary(svm_poly, 'SVM (polynomial kernel, degree 3)')""")

md("<h4 style='color:purple'>Effect of C and gamma (RBF kernel)</h4>")
code("""rows = []
for C in [0.1, 1, 10, 100]:
    for gamma in [0.1, 1, 10]:
        m = SVC(kernel='rbf', C=C, gamma=gamma).fit(X_train_s, y_train)
        rows.append({'C': C, 'gamma': gamma,
                     'Train accuracy': m.score(X_train_s, y_train),
                     'Test accuracy': m.score(X_test_s, y_test),
                     'Support vectors': m.n_support_.sum()})
pd.DataFrame(rows)""")
code("""fig_models = [(SVC(kernel='rbf', C=1, gamma=0.1), 'C=1, gamma=0.1 (smooth)'),
              (SVC(kernel='rbf', C=100, gamma=10), 'C=100, gamma=10 (overfit)')]
for m, t in fig_models:
    plot_boundary(m.fit(X_train_s, y_train), t)""")

md("<h4 style='color:purple'>Hyper-parameter tuning with GridSearchCV</h4>")
code("""grid = GridSearchCV(SVC(kernel='rbf'), {'C': [0.1, 1, 10, 100], 'gamma': [0.01, 0.1, 1, 10]}, cv=5)
grid.fit(X_train_s, y_train)
print('Best parameters:', grid.best_params_)
print('Best CV accuracy: %.3f' % grid.best_score_)
best_svm = grid.best_estimator_""")

md("<h3 style='color:purple'>Part D: Comparison of Models</h3>")
code("""results = pd.DataFrame([evaluate('Logistic Regression', log_reg),
                        evaluate('SVM - Linear', svm_lin),
                        evaluate('SVM - RBF', svm_rbf),
                        evaluate('SVM - Polynomial', svm_poly),
                        evaluate('SVM - RBF (tuned)', best_svm)]).round(3)
results""")

md("<h3 style='color:purple'>Prediction of New Measurements</h3>")
code("""new = np.array([[229.0, 150.0],   # healthy, normal load
                [222.0, 470.0],   # overload
                [205.0, 1800.0],  # short circuit: voltage sag with very high current
                [233.0, 0.5]])    # open conductor: almost no current, slight voltage rise
new_s = scaler.transform(new)
pd.DataFrame({'Voltage_V': new[:, 0], 'Current_A': new[:, 1],
              'LogReg': log_reg.predict(new_s),
              'LogReg P(Fault)': log_reg.predict_proba(new_s)[:, 1].round(3),
              'SVM (tuned)': best_svm.predict(new_s)})""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
nbf.write(nb, sys.argv[1])
print("wrote", sys.argv[1])
