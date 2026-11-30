import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.animation import FuncAnimation
from IPython.display import HTML

# ── Màu CVD-safe (3 slot đầu validated all-pairs) ──────────────────────────
C = ['#2a78d6', '#eb6834', '#1baf7a']   # blue / orange / aqua
C_LIGHT = [c + '33' for c in C]         # ~20% fill cho legend patch
CENTROID_EDGE = '#ffffff'
CENTROID_FILL = '#0b0b0b'

# ── Sinh dữ liệu ────────────────────────────────────────────────────────────
np.random.seed(42)
X = np.vstack([
    np.random.randn(33, 2) + [2,  2],
    np.random.randn(33, 2) + [-2, -2],
    np.random.randn(34, 2) + [2, -2],
])                                       # 100 điểm, 3 cụm thực

# ── K-Means lưu lịch sử ─────────────────────────────────────────────────────
def kmeans_history(X, k=3, max_iters=15, seed=7):
    rng = np.random.default_rng(seed)
    centroids = X[rng.choice(len(X), k, replace=False)].copy()
    history = []

    for _ in range(max_iters):
        dist   = np.linalg.norm(X[:, None] - centroids[None, :], axis=2)
        labels = np.argmin(dist, axis=1)
        history.append((labels.copy(), centroids.copy()))

        new_c = np.array([
            X[labels == j].mean(axis=0) if np.any(labels == j) else centroids[j]
            for j in range(k)
        ])
        if np.linalg.norm(new_c - centroids) < 1e-6:
            centroids = new_c
            history.append((labels.copy(), centroids.copy()))   # trạng thái hội tụ
            break
        centroids = new_c

    return history

history = kmeans_history(X, k=3)
N_FRAMES = len(history)

# ── Giới hạn trục cố định (tránh giật) ──────────────────────────────────────
PAD  = 0.7
XLIM = (X[:, 0].min() - PAD, X[:, 0].max() + PAD)
YLIM = (X[:, 1].min() - PAD, X[:, 1].max() + PAD)

# ── Figure / axes ────────────────────────────────────────────────────────────
plt.rcParams.update({
    'font.family':      'DejaVu Sans',
    'axes.spines.top':  False,
    'axes.spines.right':False,
})

fig, ax = plt.subplots(figsize=(7, 6))
fig.patch.set_facecolor('#fcfcfb')
ax.set_facecolor('#fcfcfb')

# khởi tạo scatter cho mỗi cụm
scatters = [
    ax.scatter([], [], s=45, color=C[j], alpha=0.80,
               linewidths=0.8, edgecolors='#fcfcfb', zorder=3)
    for j in range(3)
]
# scatter cho tâm cụm (★ marker)
cent_sc = ax.scatter([], [], s=260, marker='*',
                     color=CENTROID_FILL, edgecolors=CENTROID_EDGE,
                     linewidths=1.5, zorder=5)

# ── Lưới và trục ─────────────────────────────────────────────────────────────
ax.set_xlim(*XLIM)
ax.set_ylim(*YLIM)
ax.set_xlabel('x₁', fontsize=11, color='#52514e')
ax.set_ylabel('x₂', fontsize=11, color='#52514e')
ax.tick_params(colors='#898781', labelsize=9)
for spine in ax.spines.values():
    spine.set_color('#c3c2b7')
    spine.set_linewidth(0.8)
ax.grid(color='#e1e0d9', linewidth=0.8, linestyle='-', zorder=0)

# ── Legend cố định (luôn hiển thị, không tái tạo mỗi frame) ─────────────────
legend_handles = [
    mpatches.Patch(facecolor=C[j], edgecolor='none', label=f'Cụm {j+1}')
    for j in range(3)
]
legend_handles.append(
    plt.Line2D([0], [0], marker='*', color='none',
               markerfacecolor=CENTROID_FILL, markeredgecolor=CENTROID_EDGE,
               markersize=13, markeredgewidth=1.2, label='Tâm cụm')
)
ax.legend(handles=legend_handles, loc='upper left',
          frameon=True, framealpha=0.92, edgecolor='#e1e0d9',
          fontsize=10, handlelength=1.4)

# tiêu đề (sẽ cập nhật text, không vẽ lại)
title_txt = ax.set_title('', fontsize=13, fontweight='semibold',
                          color='#0b0b0b', pad=10)
step_txt  = ax.text(0.99, 0.97, '', transform=ax.transAxes,
                    ha='right', va='top', fontsize=9.5,
                    color='#52514e',
                    bbox=dict(boxstyle='round,pad=0.3',
                              facecolor='#f9f9f7', edgecolor='#e1e0d9',
                              linewidth=0.8))

# ── Hàm cập nhật mỗi frame ───────────────────────────────────────────────────
def update(frame):
    labels, centroids = history[frame]

    for j, sc in enumerate(scatters):
        mask = labels == j
        sc.set_offsets(X[mask])

    cent_sc.set_offsets(centroids)

    is_last = (frame == N_FRAMES - 1)
    phase   = 'Hội tụ ✓' if is_last else f'Bước {frame + 1}'
    title_txt.set_text(f'K-Means  ·  k = 3  ·  {phase}')
    step_txt.set_text(f'{frame + 1} / {N_FRAMES}')

    return scatters + [cent_sc, title_txt, step_txt]

# ── Animation ────────────────────────────────────────────────────────────────
anim = FuncAnimation(fig, update, frames=N_FRAMES,
                     interval=850, blit=True, repeat=True)

plt.tight_layout()
HTML(anim.to_jshtml())
