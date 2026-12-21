# Naive Bayes demo: a tiny spam filter (Multinomial) and the Iris flowers (Gaussian)
from sklearn.datasets import load_iris
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import GaussianNB, MultinomialNB

# ---- Part A: spam filter
texts = ["win free money now", "free prize win",
         "cheap money offer", "meeting at noon",
         "project meeting notes", "lunch tomorrow?"]
labels = ["spam"] * 3 + ["ham"] * 3

vec = CountVectorizer()               # turns each text into word counts
counts = vec.fit_transform(texts)
clf = MultinomialNB(alpha=1.0)        # alpha = 1 is Laplace (add-one) smoothing
clf.fit(counts, labels)

for msg in ["free money", "meeting tomorrow", "win a free lunch"]:
    p = clf.predict_proba(vec.transform([msg]))[0]
    print(f"{msg!r:22s} -> {clf.predict(vec.transform([msg]))[0]:4s}  P(ham)={p[0]:.2f}  P(spam)={p[1]:.2f}")

# ---- Part B: Gaussian Naive Bayes on Iris (continuous features)
X, y = load_iris(return_X_y=True)
X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.3, random_state=0)
gnb = GaussianNB().fit(X_tr, y_tr)
print(f"GaussianNB on Iris: test accuracy = {gnb.score(X_te, y_te):.3f}")
print("class means (petal length):", gnb.theta_[:, 2].round(2))
