# Logistic regression, Andrew Ng's Exercise 2 part 1 in Python:
# predict university admission from two exam scores (ex2data1.txt)
import numpy as np
from scipy.optimize import minimize
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score, f1_score

data = np.loadtxt("ex2data1.txt", delimiter=",")
X_raw, y = data[:, :2], data[:, 2]                  # exam 1, exam 2 scores; 1 = admitted
m = len(y)
X = np.column_stack([np.ones(m), X_raw])            # add x0 = 1 for the intercept


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def cost(theta, X, y):
    h = np.clip(sigmoid(X @ theta), 1e-12, 1 - 1e-12)   # keep log() away from 0
    return -np.mean(y * np.log(h) + (1 - y) * np.log(1 - h))


def gradient(theta, X, y):
    h = sigmoid(X @ theta)
    return X.T @ (h - y) / len(y)


theta0 = np.zeros(3)
print(f"examples: {m}, admitted: {int(y.sum())}")
print("cost at theta = 0     :", round(cost(theta0, X, y), 4))
print("gradient at theta = 0 :", gradient(theta0, X, y).round(4))

# ---- optimise with BFGS (Python's version of MATLAB's fminunc)
res = minimize(cost, theta0, args=(X, y), jac=gradient, method="BFGS")
theta = res.x
print("theta found           :", theta.round(3))
print("cost at theta found   :", round(res.fun, 4))

p = sigmoid(np.array([1, 45, 85]) @ theta)
print(f"P(admit | 45, 85)     : {p:.3f}")

pred = (sigmoid(X @ theta) >= 0.5).astype(int)
print(f"training accuracy     : {np.mean(pred == y) * 100:.1f}%")

# ---- plain gradient descent on standardised scores
mu, sd = X_raw.mean(0), X_raw.std(0)
Xs = np.column_stack([np.ones(m), (X_raw - mu) / sd])
th, alpha, history = np.zeros(3), 1.0, []
for it in range(400):
    th = th - alpha * gradient(th, Xs, y)            # simultaneous update of all theta_j
    history.append(cost(th, Xs, y))
print("gradient descent cost after 1, 10, 100, 400 steps:",
      [round(float(history[k]), 4) for k in (0, 9, 99, 399)])
np.save("gd_history.npy", np.array(history))

# ---- the same model in scikit-learn (C large = almost no regularisation)
clf = LogisticRegression(C=1e6, max_iter=10000).fit(X_raw, y)
print("sklearn theta         :", np.r_[clf.intercept_, clf.coef_[0]].round(3))
print(f"sklearn P(admit|45,85): {clf.predict_proba([[45, 85]])[0, 1]:.3f}")

# ---- how good is it?
print("confusion matrix [[TN FP] [FN TP]]:", confusion_matrix(y, pred).tolist())
print(f"precision {precision_score(y, pred):.3f}  recall {recall_score(y, pred):.3f}  F1 {f1_score(y, pred):.3f}")
np.save("theta_part1.npy", theta)
