# Regularised logistic regression, Andrew Ng's Exercise 2 part 2 in Python:
# accept or reject microchips from two quality-test results (ex2data2.txt)
import numpy as np
from scipy.optimize import minimize

data = np.loadtxt("ex2data2.txt", delimiter=",")
x1, x2, y = data[:, 0], data[:, 1], data[:, 2]      # test 1, test 2; 1 = accepted


def map_feature(x1, x2, degree=6):
    """All terms x1^a * x2^b with a + b <= 6: 2 features become 28."""
    cols = [np.ones_like(x1)]
    for i in range(1, degree + 1):
        for j in range(i + 1):
            cols.append(x1 ** (i - j) * x2 ** j)
    return np.column_stack(cols)


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def cost_reg(theta, X, y, lam):
    h = np.clip(sigmoid(X @ theta), 1e-12, 1 - 1e-12)
    penalty = lam / (2 * len(y)) * np.sum(theta[1:] ** 2)          # theta_0 is not penalised
    return -np.mean(y * np.log(h) + (1 - y) * np.log(1 - h)) + penalty


def grad_reg(theta, X, y, lam):
    g = X.T @ (sigmoid(X @ theta) - y) / len(y)
    g[1:] += lam / len(y) * theta[1:]
    return g


X = map_feature(x1, x2)
print("examples:", len(y), " features after mapping:", X.shape[1])
print("cost at theta = 0, lambda = 1:", round(cost_reg(np.zeros(X.shape[1]), X, y, 1), 4))

for lam in (0, 1, 100):
    res = minimize(cost_reg, np.zeros(X.shape[1]), args=(X, y, lam), jac=grad_reg, method="BFGS",
                   options={"maxiter": 3000})
    theta = res.x
    acc = np.mean((sigmoid(X @ theta) >= 0.5) == y) * 100
    print(f"lambda = {lam:3d}: training accuracy {acc:.1f}%, largest |theta| = {np.abs(theta).max():.1f}")
    np.save(f"theta_lambda_{lam}.npy", theta)
