"""
Sinh lại toàn bộ biểu đồ của deck theo palette shadcn/Vercel (light mode).

Chạy từ thư mục hotel-booking-demand/:
    ../.venv/bin/python slides/scripts/rebuild_charts.py

Đầu vào : hotel_clean.csv · model_metrics.csv · roc_data.json
Đầu ra  : slides/public/charts/*.png  (8 biểu đồ)
"""

from pathlib import Path
import json

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap
from sklearn.model_selection import train_test_split

# ------------------------------------------------------------------ paths
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "slides" / "public" / "charts"
OUT.mkdir(parents=True, exist_ok=True)

# ------------------------------------------------------------------ palette
ACCENT = "#0070F3"
INK = "#09090B"
MUTED = "#71717A"
SOFT = "#A1A1AA"
GRID = "#E4E4E7"
RED = "#DC2626"
GREEN = "#059669"
AMBER = "#D97706"

BLUE_SEQ = ["#003E8A", "#0070F3", "#66A8FF", "#B9D6FF"]
DIVERGING = LinearSegmentedColormap.from_list("div", ["#0059C9", "#FFFFFF", "#B91C1C"])
BLUE_RAMP = LinearSegmentedColormap.from_list("ramp", ["#F4F4F5", ACCENT])

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Arial", "DejaVu Sans"],
    "font.size": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": GRID,
    "axes.labelcolor": MUTED,
    "axes.titlecolor": INK,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
    "axes.titlepad": 10,
    "axes.labelsize": 8.5,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "text.color": INK,
    "axes.grid": True,
    "grid.color": "#F0F0F2",
    "grid.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "legend.frameon": False,
    "legend.fontsize": 7.5,
    "savefig.dpi": 150,
    "savefig.bbox": "tight",
    "figure.autolayout": False,
})


def style(ax, grid_axis="y"):
    ax.grid(axis=grid_axis, color="#F0F0F2", lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def save(fig, name):
    fig.savefig(OUT / name, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("  ✓", name)


def pct_labels(ax, bars, values, fmt="{:.1f}%"):
    for b, v in zip(bars, values):
        ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=8, color=INK, xytext=(0, 3),
                    textcoords="offset points")


# ------------------------------------------------------------------ data
df = pd.read_csv(ROOT / "hotel_clean.csv")
metrics = pd.read_csv(ROOT / "model_metrics.csv")
roc = json.load(open(ROOT / "roc_data.json", encoding="utf-8"))

GROUP_ORDER = ["0-7 ngày", "8-30 ngày", "31-90 ngày", "91-180 ngày", ">180 ngày"]


def lead_group(x):
    return ("0-7 ngày" if x <= 7 else "8-30 ngày" if x <= 30 else
            "31-90 ngày" if x <= 90 else "91-180 ngày" if x <= 180 else ">180 ngày")


df["lead_time_group"] = df["lead_time"].map(lead_group)

# ================================================================== 1. EDA đơn biến
fig, axes = plt.subplots(1, 3, figsize=(16, 4.5))

vc = df["is_canceled"].value_counts().reindex([0, 1])
vals = [vc[0], vc[1]]
bars = axes[0].bar(["Không huỷ", "Huỷ"], vals, color=[GREEN, RED], width=0.55)
for b, v in zip(bars, vals):
    axes[0].annotate(f"{v:,} ({v / len(df) * 100:.1f}%)",
                     (b.get_x() + b.get_width() / 2, v), ha="center", va="bottom",
                     fontsize=8.5, color=INK, xytext=(0, 4), textcoords="offset points")
axes[0].set_title("1A. Phân phối biến mục tiêu")
axes[0].set_ylabel("Số lượt đặt")
axes[0].set_ylim(0, max(vals) * 1.18)
style(axes[0])

sns.histplot(df["lead_time"], bins=30, kde=True, ax=axes[1], color=ACCENT,
             edgecolor="white", linewidth=0.4, alpha=0.85)
axes[1].lines[-1].set_color(ACCENT)
axes[1].lines[-1].set_linewidth(1.6)
axes[1].set_title("1B. Phân phối Lead Time (ngày)")
axes[1].set_xlabel("Số ngày đặt trước")
axes[1].set_ylabel("Số lượt đặt")
style(axes[1])

sns.histplot(df["adr"], bins=25, kde=True, ax=axes[2], color=MUTED,
             edgecolor="white", linewidth=0.4, alpha=0.8)
axes[2].lines[-1].set_color(MUTED)
axes[2].lines[-1].set_linewidth(1.6)
axes[2].set_title("1C. Phân phối ADR (EUR)")
axes[2].set_xlabel("Giá mỗi đêm (EUR)")
axes[2].set_ylabel("Số lượt đặt")
style(axes[2])

fig.tight_layout()
save(fig, "eda_1_donbien.png")

# ================================================================== 2. EDA nhị biến
fig, axes = plt.subplots(1, 3, figsize=(16, 5))

seg = (df.groupby("market_segment")["is_canceled"].mean() * 100).sort_values()
bars = axes[0].barh(seg.index, seg.values, color=ACCENT, height=0.6)
for b, v in zip(bars, seg.values):
    axes[0].annotate(f"{v:.1f}%", (v, b.get_y() + b.get_height() / 2),
                     va="center", fontsize=7.5, color=MUTED, xytext=(3, 0),
                     textcoords="offset points")
axes[0].set_title("2A. Tỷ lệ huỷ theo Market Segment")
axes[0].set_xlabel("Tỷ lệ huỷ (%)")
axes[0].set_xlim(0, seg.max() * 1.2)
style(axes[0], "x")

dep = (df.groupby("deposit_type")["is_canceled"].mean() * 100).sort_values()
bars = axes[1].barh(dep.index, dep.values, color=[SOFT, ACCENT, RED], height=0.5)
for b, v in zip(bars, dep.values):
    axes[1].annotate(f"{v:.1f}%", (v, b.get_y() + b.get_height() / 2),
                     va="center", fontsize=8, color=INK, xytext=(3, 0),
                     textcoords="offset points")
axes[1].set_title("2B. Tỷ lệ huỷ theo Deposit Type")
axes[1].set_xlabel("Tỷ lệ huỷ (%)")
axes[1].set_xlim(0, 112)
style(axes[1], "x")

sns.boxplot(data=df, x="is_canceled", y="lead_time", ax=axes[2], width=0.45,
            showfliers=False, palette={0: GREEN, 1: RED}, hue="is_canceled",
            legend=False, linewidth=1.1)
axes[2].set_xticks([0, 1])
axes[2].set_xticklabels(["Không huỷ", "Huỷ"])
axes[2].set_title("2C. Lead Time theo trạng thái huỷ")
axes[2].set_xlabel("")
axes[2].set_ylabel("Số ngày đặt trước")
style(axes[2])

fig.tight_layout()
save(fig, "eda_2_nhibien.png")

# ================================================================== 3. EDA đa biến
num_key = ["is_canceled", "lead_time", "stays_in_weekend_nights", "stays_in_week_nights",
           "adults", "children", "booking_changes", "adr", "total_of_special_requests"]

fig, axes = plt.subplots(1, 2, figsize=(16, 6), gridspec_kw={"width_ratios": [1, 1.1]})
corr = df[num_key].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap=DIVERGING, center=0, vmin=-1, vmax=1,
            ax=axes[0], linewidths=1.2, linecolor="white",
            annot_kws={"fontsize": 7}, cbar_kws={"shrink": 0.7})
axes[0].set_title("3A. Ma trận tương quan")
axes[0].grid(False)
axes[0].tick_params(axis="x", rotation=45)
for lbl in axes[0].get_xticklabels():
    lbl.set_ha("right")

sub = df.sample(min(len(df), 9000), random_state=42)
for flag, color, label in [(0, GREEN, "Không huỷ"), (1, RED, "Huỷ")]:
    d = sub[sub["is_canceled"] == flag]
    axes[1].scatter(d["lead_time"], d["adr"], s=7, alpha=0.32, color=color,
                    label=label, linewidths=0, rasterized=True)
axes[1].set_title("3B. Lead Time × ADR theo trạng thái huỷ")
axes[1].set_xlabel("Số ngày đặt trước")
axes[1].set_ylabel("Giá mỗi đêm (EUR)")
axes[1].legend(loc="upper right", markerscale=2.4, handletextpad=0.4)
axes[1].set_xlim(0, 500)
axes[1].set_ylim(0, 400)
style(axes[1])

fig.tight_layout()
save(fig, "eda_3_dabien.png")

# ================================================================== 4. So sánh mô hình
metric_cols = ["Test Recall", "Test ROC-AUC", "Test F1", "Test Accuracy"]
labels = ["Recall", "ROC-AUC", "F1", "Accuracy"]
m = metrics.sort_values("Test F1", ascending=False).reset_index(drop=True)

x = np.arange(len(m))
width = 0.19
fig, ax = plt.subplots(figsize=(11, 5))
for i, (col, lab) in enumerate(zip(metric_cols, labels)):
    off = (i - 1.5) * width
    ax.bar(x + off, m[col], width, label=lab, color=BLUE_SEQ[i],
           edgecolor="white", linewidth=0.6)
ax.set_xticks(x)
ax.set_xticklabels(m["Model"], rotation=10, ha="right")
ax.set_ylim(0, 1.05)
ax.set_ylabel("Điểm số (tập Test)")
ax.set_title("So sánh 5 mô hình trên tập Test")
ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.02))
ax.grid(axis="y", color="#F0F0F2", lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
fig.tight_layout()
save(fig, "model_comparison.png")

# ================================================================== 5. ROC
fig, ax = plt.subplots(figsize=(8, 6))
roc_colors = {
    "RandomForestClassifier": ACCENT,
    "GradientBoostingClassifier": "#003E8A",
    "DecisionTreeClassifier": AMBER,
    "KNeighborsClassifier": GREEN,
    "LogisticRegression": MUTED,
}
for name, d in roc.items():
    ax.plot(d["fpr"], d["tpr"], lw=2 if name == "RandomForestClassifier" else 1.6,
            color=roc_colors.get(name, SOFT), label=f"{name} (AUC={d['auc']:.4f})")
ax.plot([0, 1], [0, 1], "--", color=SOFT, lw=1.2, label="Ngẫu nhiên")
ax.set_xlabel("False Positive Rate")
ax.set_ylabel("True Positive Rate (Recall)")
ax.set_title("Đường cong ROC-AUC")
ax.set_xlim(0, 1)
ax.set_ylim(0, 1.02)
ax.legend(loc="lower right", fontsize=7)
ax.grid(color="#F0F0F2", lw=0.8)
ax.set_axisbelow(True)
ax.tick_params(length=0)
fig.tight_layout()
save(fig, "roc_curves.png")

# ================================================================== 6. Confusion matrices
# Số liệu lấy từ model_metrics.csv + kích thước test set (stratify, random_state=42)
y = df["is_canceled"].astype(int)
_, _, _, y_test = train_test_split(np.zeros(len(y)), y, test_size=0.2, random_state=42, stratify=y)
N, P = len(y_test), int(y_test.sum())

cms = {}
for _, r in metrics.iterrows():
    acc, prec, rec = r["Test Accuracy"], r["Test Precision"], r["Test Recall"]
    found = None
    for tp in range(int(rec * P) - 8, int(rec * P) + 9):
        for fp in range(int(tp / prec) - tp - 8, int(tp / prec) - tp + 9):
            fn, tn = P - tp, N - tp - fp - (P - tp)
            if tn < 0:
                continue
            a = (tp + tn) / N
            p = tp / (tp + fp) if tp + fp else 0
            rr = tp / P
            f1 = 2 * p * rr / (p + rr) if p + rr else 0
            if (round(a, 4) == acc and round(p, 4) == prec
                    and round(rr, 4) == rec and round(f1, 4) == r["Test F1"]):
                found = np.array([[tn, fp], [fn, tp]])
                break
        if found is not None:
            break
    if found is None:
        raise RuntimeError(f"Không dựng lại được confusion matrix cho {r['Model']}")
    cms[r["Model"]] = found

fig, axes = plt.subplots(1, len(cms), figsize=(4 * len(cms), 3.6))
for ax, (name, cm) in zip(axes, cms.items()):
    sns.heatmap(cm, annot=True, fmt="d", cmap=BLUE_RAMP, cbar=False, ax=ax,
                xticklabels=["Không huỷ", "Huỷ"], yticklabels=["Không huỷ", "Huỷ"],
                linewidths=1.2, linecolor="white",
                annot_kws={"fontsize": 9, "color": INK})
    for txt, val in zip(ax.texts, cm.flatten()):
        if val > cm.max() * 0.55:
            txt.set_color("white")
    ax.set_title(name, fontsize=9.5, fontweight="bold")
    ax.set_xlabel("Dự báo")
    ax.set_ylabel("Thực tế")
    ax.grid(False)
fig.tight_layout()
save(fig, "confusion_matrices.png")

# ================================================================== 7. Đa biến (bản slide)
fig, axes = plt.subplots(1, 2, figsize=(16, 6.66), gridspec_kw={"width_ratios": [1, 1.15]})
corr2 = df[num_key].corr()
sns.heatmap(corr2, annot=True, fmt=".2f", cmap=DIVERGING, center=0, vmin=-1, vmax=1,
            ax=axes[0], linewidths=1.2, linecolor="white",
            annot_kws={"fontsize": 7}, cbar_kws={"shrink": 0.7})
axes[0].set_title("Tương quan giữa các biến số")
axes[0].grid(False)
axes[0].tick_params(axis="x", rotation=45)
for lbl in axes[0].get_xticklabels():
    lbl.set_ha("right")

sub = df.sample(min(len(df), 12000), random_state=7)
for flag, color, label in [(0, GREEN, "Không huỷ"), (1, RED, "Huỷ")]:
    d = sub[sub["is_canceled"] == flag]
    axes[1].scatter(d["lead_time"], d["adr"], s=7, alpha=0.3, color=color,
                    label=label, linewidths=0, rasterized=True)
axes[1].set_title("Lead Time × ADR — hai nhóm tách dần theo thời gian đặt trước")
axes[1].set_xlabel("Số ngày đặt trước")
axes[1].set_ylabel("Giá mỗi đêm (EUR)")
axes[1].legend(loc="upper right", markerscale=2.4, handletextpad=0.4)
axes[1].set_xlim(0, 500)
axes[1].set_ylim(0, 400)
style(axes[1])
fig.tight_layout()
save(fig, "multivariate.png")

# ================================================================== 8. Lead time & yêu cầu đặc biệt
fig, axes = plt.subplots(1, 2, figsize=(16, 5.8), gridspec_kw={"width_ratios": [1.25, 0.75]})

rates = (df.groupby("lead_time_group")["is_canceled"].mean() * 100).reindex(GROUP_ORDER)
bars = axes[0].bar(rates.index, rates.values, color=ACCENT, width=0.55)
pct_labels(axes[0], bars, rates.values)
axes[0].set_title("Tỷ lệ huỷ theo thời gian đặt trước")
axes[0].set_ylabel("Tỷ lệ huỷ (%)")
axes[0].set_xlabel("")
axes[0].set_ylim(0, rates.max() * 1.2)
style(axes[0])

req = (df.groupby(df["total_of_special_requests"] > 0)["is_canceled"].mean() * 100)
vals = [req[False], req[True]]
bars = axes[1].bar(["Không yêu cầu", "Có yêu cầu"], vals, color=[RED, GREEN], width=0.5)
pct_labels(axes[1], bars, vals)
axes[1].set_title("Tỷ lệ huỷ theo yêu cầu đặc biệt")
axes[1].set_ylabel("Tỷ lệ huỷ (%)")
axes[1].set_ylim(0, max(vals) * 1.22)
style(axes[1])

fig.tight_layout()
save(fig, "leadtime_requests.png")

print("\nXong. 8 biểu đồ đã ghi vào", OUT)
