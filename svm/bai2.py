"""
Mô phỏng SVM bằng Python (theo slide "Support Vector Machine Algorithm")
Cần: numpy, matplotlib, scikit-learn
    pip install numpy matplotlib scikit-learn
"""

import matplotlib.pyplot as plt
import numpy as np
from sklearn.datasets import make_blobs, make_circles, make_moons
from sklearn.multiclass import OneVsOneClassifier, OneVsRestClassifier
from sklearn.svm import SVC, SVR

RNG = 42


# ---------------------------------------------------------------
# Hàm vẽ: ranh giới quyết định, margin (f=-1, 0, +1), support vectors
# ---------------------------------------------------------------
def plot_svm(ax, model, X, y, title):
    pad = 0.5
    xx, yy = np.meshgrid(
        np.linspace(X[:, 0].min() - pad, X[:, 0].max() + pad, 300),
        np.linspace(X[:, 1].min() - pad, X[:, 1].max() + pad, 300),
    )
    Z = model.decision_function(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
    ax.contourf(xx, yy, Z > 0, alpha=0.12, cmap="coolwarm")
    ax.contour(
        xx,
        yy,
        Z,
        levels=[-1, 0, 1],
        colors="k",
        linestyles=["--", "-", "--"],
        linewidths=[1, 2, 1],
    )
    ax.scatter(X[:, 0], X[:, 1], c=y, cmap="coolwarm", edgecolors="k", s=35)
    ax.scatter(
        model.support_vectors_[:, 0],
        model.support_vectors_[:, 1],
        s=160,
        facecolors="none",
        edgecolors="green",
        linewidths=1.8,
        label="Support vectors",
    )
    ax.set_title(title)
    ax.legend(loc="best", fontsize=8)


# ---------------------------------------------------------------
# 1) SVM tuyến tính: hyperplane tối ưu, margin = 2/||w||
# ---------------------------------------------------------------
def demo_linear():
    X, y = make_blobs(n_samples=60, centers=2, cluster_std=0.9, random_state=6)
    clf = SVC(kernel="linear", C=1e3).fit(X, y)  # C rất lớn ~ hard margin

    w, b = clf.coef_[0], clf.intercept_[0]
    print("=== 1) Linear SVM (hard margin) ===")
    print(f"w = {w}, b = {b:.4f}")
    print(f"Margin = 2/||w|| = {2 / np.linalg.norm(w):.4f}")
    print(f"Số support vectors: {len(clf.support_vectors_)}")

    fig, ax = plt.subplots(figsize=(6, 5))
    plot_svm(ax, clf, X, y, f"Hard-margin SVM  (margin = {2/np.linalg.norm(w):.2f})")
    plt.tight_layout()
    plt.savefig("svm_1_linear.png", dpi=130)


# ---------------------------------------------------------------
# 2) Soft-margin: ảnh hưởng của tham số C (regularization)
# ---------------------------------------------------------------
def demo_soft_margin():
    X, y = make_blobs(n_samples=100, centers=2, cluster_std=2.2, random_state=3)
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    print("\n=== 2) Soft-margin SVM ===")
    for ax, C in zip(axes, [0.01, 1, 100]):
        clf = SVC(kernel="linear", C=C).fit(X, y)
        margin = 2 / np.linalg.norm(clf.coef_[0])
        acc = clf.score(X, y)
        print(
            f"C={C:<6} margin={margin:.3f}  #SV={len(clf.support_vectors_):<3} acc={acc:.2f}"
        )
        plot_svm(ax, clf, X, y, f"C = {C}  (margin={margin:.2f}, acc={acc:.2f})")
    plt.tight_layout()
    plt.savefig("svm_2_soft_margin.png", dpi=130)


# ---------------------------------------------------------------
# 3) Kernel trick: dữ liệu không tuyến tính
# ---------------------------------------------------------------
def demo_kernels():
    datasets = {
        "circles": make_circles(
            n_samples=200, noise=0.08, factor=0.4, random_state=RNG
        ),
        "moons": make_moons(n_samples=200, noise=0.15, random_state=RNG),
    }
    kernels = [
        ("linear", {}),
        ("poly", {"degree": 2}),
        ("poly", {"degree": 3}),
        ("rbf", {"gamma": "scale"}),
        ("sigmoid", {}),
    ]
    fig, axes = plt.subplots(2, len(kernels), figsize=(4 * len(kernels), 8))
    print("\n=== 3) Kernels ===")
    for r, (name, (X, y)) in enumerate(datasets.items()):
        for c, (k, params) in enumerate(kernels):
            clf = SVC(kernel=k, C=1, **params).fit(X, y)
            acc = clf.score(X, y)
            label = f"{k}{params.get('degree', '')}"
            print(f"{name:8s} | {label:8s} | acc = {acc:.2f}")
            plot_svm(axes[r, c], clf, X, y, f"{name} - {label} (acc={acc:.2f})")
    plt.tight_layout()
    plt.savefig("svm_3_kernels.png", dpi=110)


# ---------------------------------------------------------------
# 4) Support Vector Regression (epsilon-tube)
# ---------------------------------------------------------------
def demo_svr():
    rng = np.random.RandomState(RNG)
    X = np.sort(5 * rng.rand(80, 1), axis=0)
    y = np.sin(X).ravel() + rng.normal(0, 0.15, X.shape[0])
    Xt = np.linspace(0, 5, 400).reshape(-1, 1)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))
    print("\n=== 4) SVR ===")
    for ax, eps in zip(axes, [0.02, 0.15, 0.4]):
        svr = SVR(kernel="rbf", C=10, epsilon=eps, gamma=1).fit(X, y)
        pred = svr.predict(Xt)
        ax.scatter(X, y, c="gray", s=20, label="Data")
        ax.plot(Xt, pred, "r", lw=2, label="SVR")
        ax.fill_between(
            Xt.ravel(),
            pred - eps,
            pred + eps,
            color="r",
            alpha=0.15,
            label=r"$\epsilon$-tube",
        )
        ax.scatter(
            X[svr.support_],
            y[svr.support_],
            s=90,
            facecolors="none",
            edgecolors="green",
            label="Support vectors",
        )
        ax.set_title(f"epsilon = {eps}  (#SV = {len(svr.support_)})")
        ax.legend(fontsize=8)
        print(f"epsilon={eps:<5} #SV={len(svr.support_)}")
    plt.tight_layout()
    plt.savefig("svm_4_svr.png", dpi=130)


# ---------------------------------------------------------------
# 5) Multi-class: One-vs-Rest và One-vs-One
# ---------------------------------------------------------------
def demo_multiclass():
    X, y = make_blobs(n_samples=150, centers=3, cluster_std=1.1, random_state=8)
    models = {
        "One versus rest": OneVsRestClassifier(SVC(kernel="linear", C=1)),
        "One versus one": OneVsOneClassifier(SVC(kernel="linear", C=1)),
    }
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
    print("\n=== 5) Multi-class ===")
    xx, yy = np.meshgrid(
        np.linspace(X[:, 0].min() - 1, X[:, 0].max() + 1, 300),
        np.linspace(X[:, 1].min() - 1, X[:, 1].max() + 1, 300),
    )
    for ax, (name, m) in zip(axes, models.items()):
        m.fit(X, y)
        Z = m.predict(np.c_[xx.ravel(), yy.ravel()]).reshape(xx.shape)
        ax.contourf(xx, yy, Z, alpha=0.2, cmap="viridis")
        ax.scatter(X[:, 0], X[:, 1], c=y, cmap="viridis", edgecolors="k")
        ax.set_title(f"{name} (acc={m.score(X, y):.2f})")
        print(f"{name}: acc = {m.score(X, y):.2f}")
    plt.tight_layout()
    plt.savefig("svm_5_multiclass.png", dpi=130)


# ---------------------------------------------------------------
# 6) Tự cài đặt SVM bằng hinge loss + gradient descent
#    (tương ứng Step 1-6 trong slide)
#    Hàm mục tiêu:  J = (lambda/2)||w||^2 + (1/n) * sum max(0, 1 - y_i(w.x_i + b))
# ---------------------------------------------------------------
class LinearSVMScratch:
    def __init__(self, lr=0.01, lam=0.01, epochs=1000):
        self.lr, self.lam, self.epochs = lr, lam, epochs

    def fit(self, X, y):
        y = np.where(y <= 0, -1, 1)  # Step 1: nhãn {-1, +1}
        n, d = X.shape
        self.w, self.b = np.zeros(d), 0.0
        self.loss_history = []
        for _ in range(self.epochs):
            margins = y * (X @ self.w + self.b)
            mis = margins < 1  # điểm vi phạm margin
            # Step 4-5: gradient; chỉ dùng regularization khi phân loại đúng,
            # thêm hinge loss khi phân loại sai / nằm trong margin
            dw = self.lam * self.w - (y[mis, None] * X[mis]).sum(axis=0) / n
            db = -y[mis].sum() / n
            self.w -= self.lr * dw
            self.b -= self.lr * db
            # Step 2-3: hinge loss + regularization
            loss = self.lam / 2 * self.w @ self.w + np.maximum(0, 1 - margins).mean()
            self.loss_history.append(loss)
        return self

    def decision_function(self, X):
        return X @ self.w + self.b

    def predict(self, X):
        return np.where(self.decision_function(X) >= 0, 1, 0)


def demo_scratch():
    X, y = make_blobs(n_samples=100, centers=2, cluster_std=1.0, random_state=6)
    mine = LinearSVMScratch(lr=0.05, lam=0.01, epochs=2000).fit(X, y)
    ref = SVC(kernel="linear", C=100).fit(X, y)
    print("\n=== 6) SVM tự cài đặt (hinge loss + GD) ===")
    print(
        f"Scratch : w={mine.w}, b={mine.b:.3f}, acc={(mine.predict(X) == y).mean():.2f}"
    )
    print(
        f"sklearn : w={ref.coef_[0]}, b={ref.intercept_[0]:.3f}, acc={ref.score(X, y):.2f}"
    )

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].plot(mine.loss_history)
    axes[0].set_title("Hinge loss giảm dần theo epoch")
    axes[0].set_xlabel("epoch")
    axes[0].set_ylabel("loss")

    xs = np.linspace(X[:, 0].min() - 1, X[:, 0].max() + 1, 100)
    axes[1].scatter(X[:, 0], X[:, 1], c=y, cmap="coolwarm", edgecolors="k")
    for off, ls in [(0, "-"), (1, "--"), (-1, "--")]:  # w.x + b = 0, +1, -1
        axes[1].plot(xs, (off - mine.b - mine.w[0] * xs) / mine.w[1], "k", ls=ls)
    axes[1].set_ylim(X[:, 1].min() - 1, X[:, 1].max() + 1)
    axes[1].set_title("Hyperplane & margin (cài đặt từ đầu)")
    plt.tight_layout()
    plt.savefig("svm_6_scratch.png", dpi=130)


if __name__ == "__main__":
    demo_linear()
    demo_soft_margin()
    demo_kernels()
    demo_svr()
    demo_multiclass()
    demo_scratch()
    plt.show()
