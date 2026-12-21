# PCA demo: the 10-point example by hand with NumPy, then PCA on the Iris data with scikit-learn
import numpy as np
from sklearn.datasets import load_iris
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

# ---- Part A: ten points, two features, done step by step
x = np.array([2.5, 0.5, 2.2, 1.9, 3.1, 2.3, 2.0, 1.0, 1.5, 1.1])
y = np.array([2.4, 0.7, 2.9, 2.2, 3.0, 2.7, 1.6, 1.1, 1.6, 0.9])
X = np.column_stack([x, y])

mean = X.mean(axis=0)                 # step 1: centre the data
Xc = X - mean
C = np.cov(Xc, rowvar=False)          # step 2: covariance matrix (divides by n - 1)
vals, vecs = np.linalg.eigh(C)        # step 3: eigenvalues and eigenvectors
order = np.argsort(vals)[::-1]        # step 4: largest eigenvalue first
vals, vecs = vals[order], vecs[:, order]
pc1 = vecs[:, 0] * np.sign(vecs[0, 0])

print("mean       :", mean.round(3))
print("covariance :", C.round(4).tolist())
print("eigenvalues:", vals.round(4))
print("PC1        :", pc1.round(3))
print("explained  :", (vals / vals.sum()).round(4))

z = Xc @ pc1                          # step 5: project onto PC1 (one number per point)
X_back = np.outer(z, pc1) + mean      # rebuild 2-D points from that one number
for i in range(10):
    print(f"point {i + 1:2d}: centred {Xc[i].round(2)}  z = {z[i]:6.3f}  rebuilt {X_back[i].round(2)}")
print("mean squared reconstruction error:", np.mean(np.sum((X - X_back) ** 2, axis=1)).round(4))

# ---- Part B: Iris, 4 features -> 2 components
X_iris, species = load_iris(return_X_y=True)
X_std = StandardScaler().fit_transform(X_iris)
pca = PCA(n_components=4).fit(X_std)
print("Iris eigenvalues   :", pca.explained_variance_.round(3))
print("Iris explained     :", pca.explained_variance_ratio_.round(3))
print("Iris cumulative    :", np.cumsum(pca.explained_variance_ratio_).round(3))
print("PC1 loadings       :", pca.components_[0].round(3))
print("PC2 loadings       :", pca.components_[1].round(3))
