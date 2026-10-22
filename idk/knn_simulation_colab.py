"""
Mô phỏng thuật toán k-NN cho Google Colab
==========================================
- 100 điểm dữ liệu, 3 nhãn (A / B / C)
- Hoạt họa từng bước: vẽ đường nối → vòng tròn bán kính → kết quả
- Diễn giải kết quả bằng biểu đồ cột bỏ phiếu + bảng k hàng xóm
- Tương thích với Google Colab (sử dụng %matplotlib widget)

Cách chạy trên Google Colab:
1. Chạy cell cài đặt: !pip install ipympl
2. Chạy cell: %matplotlib widget
3. Chạy toàn bộ code này
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.lines as mlines
from matplotlib.animation import FuncAnimation
from matplotlib.widgets import Slider, Button
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings("ignore")

# ── Hằng số màu (palette đã validate CVD-safe) ──────────────────────────────
COLORS  = ["#d94f4f", "#4a7fd4", "#1a8c52"]   # A=đỏ, B=xanh dương, C=xanh lá
LABELS  = ["A", "B", "C"]
QUERY_C = "#8b5cf6"                             # Tím cho điểm truy vấn
N       = 100

# ── Tạo dữ liệu 3 cụm ────────────────────────────────────────────────────────
def generate_data(seed=None):
    rng = np.random.default_rng(seed)
    centres = np.array([[0.3, 0.3], [0.7, 0.3], [0.5, 0.78]])
    X, y = [], []
    for i in range(N):
        cls = i % 3
        cx, cy = centres[cls]
        x = np.clip(cx + rng.normal(0, 0.14), 0.03, 0.97)
        y_val = np.clip(cy + rng.normal(0, 0.14), 0.03, 0.97)
        X.append([x, y_val])
        y.append(cls)
    return np.array(X), np.array(y)

# ── Khoảng cách Euclid ───────────────────────────────────────────────────────
def euclidean(a, b):
    return np.sqrt(np.sum((a - b) ** 2, axis=-1))

# ── k-NN ─────────────────────────────────────────────────────────────────────
def knn_classify(X_train, y_train, query, k):
    dists   = euclidean(X_train, query)
    indices = np.argsort(dists)[:k]
    return indices, dists[indices]

# ═══════════════════════════════════════════════════════════════════════════════
#  Lớp ứng dụng chính (tối ưu cho Colab)
# ═══════════════════════════════════════════════════════════════════════════════
class KNNDemo:
    def __init__(self):
        self.X, self.y = generate_data(42)
        self.k         = 5
        self.query     = None
        self.neigh_idx = None
        self.neigh_d   = None
        self._anim     = None
        self._sweep_mode = False
        self._sweep_k_values = [3, 5, 7]
        self._sweep_idx = 0
        self._build_ui()

    # ── Xây dựng giao diện ─────────────────────────────────────────────────
    def _build_ui(self):
        self.fig = plt.figure(figsize=(14, 8), facecolor="#f5f5f3")
        try:
            self.fig.canvas.manager.set_window_title("Mô phỏng k-NN")
        except:
            pass  # Colab không hỗ trợ set_window_title

        gs = GridSpec(
            3, 3,
            figure=self.fig,
            left=0.06, right=0.97,
            top=0.93,  bottom=0.12,
            hspace=0.45, wspace=0.35,
        )

        # ── Biểu đồ chính (2 cột trái, 3 hàng) ──────────────────────────
        self.ax_main = self.fig.add_subplot(gs[:, :2])
        self.ax_main.set_facecolor("#fcfcfb")
        self.ax_main.set_xlim(0, 1); self.ax_main.set_ylim(0, 1)
        self.ax_main.set_xlabel("Đặc trưng 1", fontsize=10, color="#4a4a46")
        self.ax_main.set_ylabel("Đặc trưng 2", fontsize=10, color="#4a4a46")
        self.ax_main.set_title("Không gian đặc trưng — Nhấp để chọn điểm truy vấn",
                                fontsize=11, fontweight="bold", pad=10)
        for sp in self.ax_main.spines.values():
            sp.set_color("#e0e0dc")
        self.ax_main.tick_params(colors="#8a8a84", labelsize=8)
        self.ax_main.grid(True, color="#e8e8e4", linewidth=0.8, zorder=0)

        # ── Biểu đồ bỏ phiếu (cột phải, hàng 0) ─────────────────────────
        self.ax_vote = self.fig.add_subplot(gs[0, 2])
        self.ax_vote.set_facecolor("#fcfcfb")
        self.ax_vote.set_title("Kết quả bỏ phiếu", fontsize=9.5,
                                fontweight="bold", color="#1a1a18")
        for sp in self.ax_vote.spines.values():
            sp.set_color("#e0e0dc")
        self.ax_vote.tick_params(colors="#8a8a84", labelsize=8)

        # ── Bảng khoảng cách (cột phải, hàng 1+2) ────────────────────────
        self.ax_tbl = self.fig.add_subplot(gs[1:, 2])
        self.ax_tbl.axis("off")
        self.ax_tbl.set_title("k Hàng xóm gần nhất", fontsize=9.5,
                               fontweight="bold", color="#1a1a18", pad=6)

        # ── Hộp diễn giải ─────────────────────────────────────────────────
        self.ax_info = self.fig.add_axes([0.06, 0.02, 0.60, 0.075])
        self.ax_info.axis("off")
        self.info_txt = self.ax_info.text(
            0, 0.5,
            "💡  Nhấp vào biểu đồ để chọn điểm truy vấn x*. "
            "k-NN sẽ tìm k điểm gần nhất và bỏ phiếu nhãn.",
            va="center", ha="left", fontsize=9.5, color="#4a4a46",
            wrap=True,
            bbox=dict(boxstyle="round,pad=.5", facecolor="#eef2ff",
                      edgecolor="#c7d2fe", linewidth=1),
        )

        # ── Thanh slider k ─────────────────────────────────────────────────
        ax_slider = self.fig.add_axes([0.70, 0.025, 0.18, 0.035])
        self.slider = Slider(ax_slider, "k", 1, 15, valinit=5, valstep=1,
                             color="#4a7fd4")
        self.slider.on_changed(self._on_k_change)

        # ── Nút Tạo mới ────────────────────────────────────────────────────
        ax_btn = self.fig.add_axes([0.895, 0.02, 0.09, 0.05])
        self.btn_regen = Button(ax_btn, "↺ Tạo mới",
                                color="#f2f2f0", hovercolor="#e0e0dc")
        self.btn_regen.label.set_fontsize(9)
        self.btn_regen.on_clicked(self._on_regen)

        # ── Nút Quét k ─────────────────────────────────────────────────────
        ax_btn_sweep = self.fig.add_axes([0.70, 0.08, 0.13, 0.05])
        self.btn_sweep = Button(ax_btn_sweep, "🔍 Quét k=3,5,7",
                                color="#eef2ff", hovercolor="#c7d2fe")
        self.btn_sweep.label.set_fontsize(9)
        self.btn_sweep.on_clicked(self._on_sweep)

        # ── Chú thích ─────────────────────────────────────────────────────
        legend_elements = [
            mpatches.Patch(facecolor=COLORS[i], edgecolor="white",
                           linewidth=1, label=f"Nhãn {LABELS[i]}")
            for i in range(3)
        ] + [
            mlines.Line2D([0], [0], marker="^", color="w",
                          markerfacecolor=QUERY_C, markersize=10,
                          label="Điểm truy vấn x*"),
            mlines.Line2D([0], [0], linestyle="--", color="#8b5cf6",
                          linewidth=1.5, label="Đường nối hàng xóm"),
        ]
        self.ax_main.legend(handles=legend_elements, loc="upper right",
                            fontsize=8, framealpha=0.9,
                            edgecolor="#e0e0dc", facecolor="#fcfcfb")

        # ── Bản vẽ tĩnh ban đầu ───────────────────────────────────────────
        self._draw_static()

        # ── Kết nối sự kiện chuột ─────────────────────────────────────────
        self.fig.canvas.mpl_connect("button_press_event", self._on_click)

        plt.show()

    # ── Vẽ các điểm huấn luyện ─────────────────────────────────────────────
    def _draw_static(self):
        self.ax_main.cla()
        self.ax_main.set_facecolor("#fcfcfb")
        self.ax_main.set_xlim(0, 1); self.ax_main.set_ylim(0, 1)
        self.ax_main.set_xlabel("Đặc trưng 1", fontsize=10, color="#4a4a46")
        self.ax_main.set_ylabel("Đặc trưng 2", fontsize=10, color="#4a4a46")
        self.ax_main.set_title(
            f"Không gian đặc trưng  (k = {self.k}) — Nhấp để chọn điểm truy vấn",
            fontsize=11, fontweight="bold", pad=10)
        for sp in self.ax_main.spines.values():
            sp.set_color("#e0e0dc")
        self.ax_main.tick_params(colors="#8a8a84", labelsize=8)
        self.ax_main.grid(True, color="#e8e8e4", linewidth=0.8, zorder=0)

        for cls in range(3):
            mask = self.y == cls
            self.ax_main.scatter(
                self.X[mask, 0], self.X[mask, 1],
                c=COLORS[cls], s=55, edgecolors="white",
                linewidths=1.2, zorder=3, alpha=0.92,
            )
        self._rebuild_legend()

    def _rebuild_legend(self):
        legend_elements = [
            mpatches.Patch(facecolor=COLORS[i], edgecolor="white",
                           linewidth=1, label=f"Nhãn {LABELS[i]}")
            for i in range(3)
        ] + [
            mlines.Line2D([0], [0], marker="^", color="w",
                          markerfacecolor=QUERY_C, markersize=10,
                          label="Điểm truy vấn x*"),
            mlines.Line2D([0], [0], linestyle="--", color="#8b5cf6",
                          linewidth=1.5, label="Đường nối hàng xóm"),
        ]
        self.ax_main.legend(handles=legend_elements, loc="upper right",
                            fontsize=8, framealpha=0.9,
                            edgecolor="#e0e0dc", facecolor="#fcfcfb")

    # ── Sự kiện ────────────────────────────────────────────────────────────
    def _on_k_change(self, val):
        self.k = int(val)
        if self.query is not None and not self._sweep_mode:
            self._run_query(self.query)

    def _on_regen(self, event):
        if self._anim is not None:
            self._anim.event_source.stop()
            self._anim = None
        self._sweep_mode = False
        self.X, self.y = generate_data(seed=None)
        self.query = None
        self._draw_static()
        self._clear_side_panels()
        self.info_txt.set_text(
            "💡  Dữ liệu mới đã tạo. Nhấp vào biểu đồ để phân loại điểm truy vấn."
        )
        self.fig.canvas.draw_idle()

    def _on_sweep(self, event):
        """Quét qua các giá trị k = 3, 5, 7"""
        if self.query is None:
            self.info_txt.set_text(
                "⚠️  Vui lòng chọn điểm truy vấn x* trước khi quét k!"
            )
            self.fig.canvas.draw_idle()
            return

        self._sweep_mode = True
        self._sweep_idx = 0
        self._run_sweep_step()

    def _run_sweep_step(self):
        """Chạy một bước trong chuỗi quét k"""
        if self._sweep_idx >= len(self._sweep_k_values):
            self._sweep_mode = False
            self.info_txt.set_text(
                "✅  Hoàn thành quét k=3,5,7. Nhấp lại để chọn điểm mới."
            )
            self.fig.canvas.draw_idle()
            return

        k_val = self._sweep_k_values[self._sweep_idx]
        self.k = k_val
        self.slider.set_val(k_val)
        self._sweep_idx += 1

        # Chạy animation với k hiện tại
        self._run_query(self.query, on_complete=self._on_sweep_complete)

    def _on_sweep_complete(self):
        """Callback khi animation hoàn thành trong chế độ quét"""
        if self._sweep_mode:
            # Đợi 1.5 giây rồi chuyển sang k tiếp theo
            timer = self.fig.canvas.new_timer(interval=1500)
            timer.add_callback(self._run_sweep_step)
            timer.single_shot = True
            timer.start()

    def _on_click(self, event):
        if event.inaxes != self.ax_main:
            return
        self._sweep_mode = False
        qx = np.clip(event.xdata, 0.01, 0.99)
        qy = np.clip(event.ydata, 0.01, 0.99)
        self._run_query(np.array([qx, qy]))

    # ── Chạy k-NN và khởi động hoạt họa ───────────────────────────────────
    def _run_query(self, q, on_complete=None):
        if self._anim is not None:
            self._anim.event_source.stop()
            self._anim = None

        self.query     = q
        self.neigh_idx, self.neigh_d = knn_classify(self.X, self.y, q, self.k)
        self._animate(on_complete=on_complete)

    # ══════════════════════════════════════════════════════════════════════
    #  Hoạt họa từng bước
    # ══════════════════════════════════════════════════════════════════════
    def _animate(self, on_complete=None):
        self._on_complete_callback = on_complete
        """
        Phase 0–k-1  : lần lượt vẽ từng đường nối đến hàng xóm
        Phase k      : vẽ vòng tròn bán kính
        Phase k+1    : hiển thị kết quả + diễn giải
        """
        total_frames = self.k + 20   # k frames đường nối + 20 frames circle

        # Xoá canvas và vẽ lại điểm tĩnh
        self._draw_static()
        qx, qy = self.query

        # --- Vẽ sẵn điểm truy vấn ---
        self.q_marker, = self.ax_main.plot(
            qx, qy, "^", color=QUERY_C, markersize=12,
            markeredgecolor="white", markeredgewidth=1.5, zorder=6
        )
        self.ax_main.text(
            qx + 0.015, qy + 0.015, "x*",
            color=QUERY_C, fontsize=10, fontweight="bold", zorder=7
        )

        # --- Khởi tạo các artist động ---
        self._line_artists = []
        for _ in range(self.k):
            ln, = self.ax_main.plot([], [], "--", color="#8b5cf6",
                                    linewidth=1.3, alpha=0.0, zorder=2)
            self._line_artists.append(ln)

        self._circle_patch = mpatches.Circle(
            (qx, qy), 0,
            fill=True, facecolor="rgba(139,92,246,0.06)",
            edgecolor="#8b5cf6", linestyle="--",
            linewidth=1.8, zorder=1, alpha=0.0
        )
        self.ax_main.add_patch(self._circle_patch)

        # --- Láng giềng highlight (vẽ sau circle) ---
        self._neigh_scatters = []
        for i in self.neigh_idx:
            sc = self.ax_main.scatter(
                self.X[i, 0], self.X[i, 1],
                s=180, facecolors="none",
                edgecolors=COLORS[self.y[i]], linewidths=2.5,
                zorder=4, alpha=0.0
            )
            self._neigh_scatters.append(sc)

        self._anim = FuncAnimation(
            self.fig, self._step,
            frames=total_frames,
            interval=80,
            repeat=False,
            blit=False  # Colab yêu cầu blit=False
        )
        self.fig.canvas.draw_idle()

    def _step(self, frame):
        qx, qy = self.query
        k = self.k

        # ── Phase 1: Vẽ đường nối từng hàng xóm ──────────────────────────
        if frame < k:
            i   = self.neigh_idx[frame]
            tx, ty = self.X[i]
            ln  = self._line_artists[frame]
            ln.set_data([qx, tx], [qy, ty])
            ln.set_alpha(0.65)

            self.info_txt.set_text(
                f"📐  Bước 3 — Tính khoảng cách: d(x*, x_{frame+1}) = "
                f"√(({qx:.2f}−{tx:.2f})² + ({qy:.2f}−{ty:.2f})²) = "
                f"{self.neigh_d[frame]:.4f}"
            )

        # ── Phase 2: Hiện vòng tròn bán kính + highlight hàng xóm ────────
        elif frame < k + 10:
            t = (frame - k) / 9          # 0→1
            r_final = self.neigh_d[-1]
            self._circle_patch.set_radius(r_final * t)
            self._circle_patch.set_alpha(1.0)

            for sc in self._neigh_scatters:
                sc.set_alpha(min(1.0, t * 2))

            if frame == k:
                self.info_txt.set_text(
                    f"🔵  Bước 4 — Chọn k={k} điểm gần nhất. "
                    f"Vòng tròn bán kính = {r_final:.4f} bao quanh các hàng xóm."
                )

        # ── Phase 3: Tổng hợp kết quả ────────────────────────────────────
        elif frame == k + 10:
            self._show_results()

        # ── Phase 4: Kết thúc animation ───────────────────────────────────
        elif frame == k + 11:
            if self._on_complete_callback:
                self._on_complete_callback()

    # ── Hiển thị kết quả và side panel ────────────────────────────────────
    def _show_results(self):
        k        = self.k
        votes    = np.bincount(self.y[self.neigh_idx], minlength=3)
        pred_cls = int(np.argmax(votes))
        pct      = votes[pred_cls] / k * 100

        # ---- Biểu đồ bỏ phiếu ----
        self.ax_vote.cla()
        self.ax_vote.set_facecolor("#fcfcfb")
        bars = self.ax_vote.bar(LABELS, votes, color=COLORS,
                                edgecolor="white", linewidth=1.2,
                                width=0.55, zorder=3)
        for bar, v in zip(bars, votes):
            if v > 0:
                self.ax_vote.text(
                    bar.get_x() + bar.get_width()/2,
                    v + 0.08, str(int(v)),
                    ha="center", va="bottom", fontsize=10,
                    fontweight="bold", color="#1a1a18"
                )
        self.ax_vote.set_ylim(0, k + 1)
        self.ax_vote.set_title("Kết quả bỏ phiếu", fontsize=9.5,
                                fontweight="bold", color="#1a1a18")
        self.ax_vote.set_ylabel("Số phiếu", fontsize=8, color="#8a8a84")
        self.ax_vote.tick_params(colors="#8a8a84", labelsize=8)
        self.ax_vote.axhline(y=k/2, color="#e0e0dc", linewidth=1,
                              linestyle="--", zorder=1)
        for sp in self.ax_vote.spines.values():
            sp.set_color("#e0e0dc")
        self.ax_vote.grid(axis="y", color="#e8e8e4", linewidth=0.7, zorder=0)
        # Highlight cột thắng
        bars[pred_cls].set_edgecolor(COLORS[pred_cls])
        bars[pred_cls].set_linewidth(2.5)

        # ---- Bảng hàng xóm ----
        self.ax_tbl.cla()
        self.ax_tbl.axis("off")
        self.ax_tbl.set_title("k Hàng xóm gần nhất", fontsize=9.5,
                               fontweight="bold", color="#1a1a18", pad=6)

        col_labels = ["#", "Nhãn", "Khoảng cách", "Phiếu"]
        table_data = []
        for rank, (idx, d) in enumerate(zip(self.neigh_idx, self.neigh_d)):
            table_data.append([
                str(rank + 1),
                f"Nhãn {LABELS[self.y[idx]]}",
                f"{d:.4f}",
                "★" if self.y[idx] == pred_cls else "·",
            ])

        tbl = self.ax_tbl.table(
            cellText=table_data,
            colLabels=col_labels,
            cellLoc="center",
            loc="upper center",
            bbox=[0.0, -0.02, 1.0, 1.0],
        )
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(8.5)

        # Header style
        for j in range(len(col_labels)):
            cell = tbl[0, j]
            cell.set_facecolor("#f2f2f0")
            cell.set_text_props(color="#4a4a46", fontweight="bold")
            cell.set_edgecolor("#e0e0dc")

        # Row style — tô màu theo nhãn
        for row_i, (idx, _) in enumerate(zip(self.neigh_idx, self.neigh_d)):
            cls   = self.y[idx]
            alpha = 0.18 if cls == pred_cls else 0.07
            color = plt.matplotlib.colors.to_rgba(COLORS[cls], alpha=alpha)
            for j in range(len(col_labels)):
                cell = tbl[row_i + 1, j]
                cell.set_facecolor(color)
                cell.set_edgecolor("#e0e0dc")

        # ---- Diễn giải văn bản ----
        win_votes = int(votes[pred_cls])
        confidence = "Quyết định rõ ràng ✅" if pct == 100 else \
                     "Đa số rõ ↗" if pct >= 60 else \
                     "Ranh giới mờ ⚠ — thử thay đổi k"

        self.info_txt.set_text(
            f"🏆  Bước 5→6 — Bỏ phiếu: Nhãn {LABELS[pred_cls]} nhận được "
            f"{win_votes}/{k} phiếu ({pct:.0f}%).  "
            f"Kết luận: x* thuộc  Nhãn {LABELS[pred_cls]}.  [{confidence}]"
        )

        # ---- Vẽ gam màu dự đoán lên điểm truy vấn ----
        qx, qy = self.query
        self.ax_main.scatter(
            qx, qy, s=380, marker="^",
            facecolors=COLORS[pred_cls], edgecolors="white",
            linewidths=2, zorder=8, alpha=0.35,
        )

        self.fig.canvas.draw_idle()

    # ── Xoá side panel ────────────────────────────────────────────────────
    def _clear_side_panels(self):
        self.ax_vote.cla()
        self.ax_vote.set_facecolor("#fcfcfb")
        self.ax_vote.set_title("Kết quả bỏ phiếu", fontsize=9.5,
                                fontweight="bold", color="#1a1a18")
        for sp in self.ax_vote.spines.values():
            sp.set_color("#e0e0dc")

        self.ax_tbl.cla()
        self.ax_tbl.axis("off")
        self.ax_tbl.set_title("k Hàng xóm gần nhất", fontsize=9.5,
                               fontweight="bold", color="#1a1a18", pad=6)
        self.info_txt.set_text(
            "💡  Nhấp vào biểu đồ để chọn điểm truy vấn x*. "
            "k-NN sẽ tìm k điểm gần nhất và bỏ phiếu nhãn."
        )


# ═══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    # Cấu hình matplotlib cho giao diện đẹp
    plt.rcParams.update({
        "figure.facecolor":  "#f5f5f3",
        "axes.facecolor":    "#fcfcfb",
        "axes.edgecolor":    "#e0e0dc",
        "grid.color":        "#e8e8e4",
        "text.color":        "#1a1a18",
        "xtick.color":       "#8a8a84",
        "ytick.color":       "#8a8a84",
        "font.family":       "sans-serif",
        "axes.titleweight":  "bold",
    })

    print("🚀 Khởi động Mô phỏng k-NN...")
    print("📍 Nhấp vào biểu đồ để chọn điểm truy vấn")
    print("🔍 Sử dụng nút 'Quét k=3,5,7' để so sánh các giá trị k")

    KNNDemo()
