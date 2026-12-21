# Ensemble demo: one decision tree against bagging, random forest, AdaBoost, gradient boosting and soft voting
import numpy as np
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (AdaBoostClassifier, BaggingClassifier, GradientBoostingClassifier,
                              RandomForestClassifier, VotingClassifier)
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

data = load_breast_cancer()
X, y = data.data, data.target
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.25, random_state=0)

models = {
    "Single tree": DecisionTreeClassifier(random_state=0),
    "Bagging (200 trees)": BaggingClassifier(DecisionTreeClassifier(), n_estimators=200, random_state=0),
    "Random forest": RandomForestClassifier(n_estimators=200, oob_score=True, random_state=0),
    "AdaBoost": AdaBoostClassifier(n_estimators=200, random_state=0),
    "Gradient boosting": GradientBoostingClassifier(random_state=0),
}
models["Soft voting"] = VotingClassifier(
    [("lr", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
     ("rf", RandomForestClassifier(n_estimators=200, random_state=0)),
     ("gb", GradientBoostingClassifier(random_state=0))], voting="soft")

for name, m in models.items():
    m.fit(X_tr, y_tr)
    print(f"{name:20s} test accuracy = {m.score(X_te, y_te):.3f}")

rf = models["Random forest"]
print(f"Random forest out-of-bag score = {rf.oob_score_:.3f}")
top = np.argsort(rf.feature_importances_)[::-1][:6]
for i in top:
    print(f"  {data.feature_names[i]:22s} {rf.feature_importances_[i]:.3f}")

# Bootstrap check: fraction of rows never drawn when sampling n rows with replacement
rng = np.random.default_rng(0)
n = 1000
left_out = [1 - len(np.unique(rng.integers(0, n, n))) / n for _ in range(200)]
print(f"rows left out of a bootstrap sample: {np.mean(left_out):.3f}  (theory 1/e = {np.exp(-1):.3f})")
