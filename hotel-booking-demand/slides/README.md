# Slide thuyết trình (Slidev)

Bộ slide cho đề tài **Phân tích & Dự báo Huỷ đặt phòng Khách sạn**, dựng bằng [Slidev](https://sli.dev).
Nội dung bám đúng mạch thầy yêu cầu: **dữ liệu → thông tin → hiểu biết → chiến lược → GUI**.

Giao diện: **shadcn-ui / Vercel aesthetic — Light Mode** (nền trắng, viền 2px, mono label,
radius 8px). Bộ design token đầy đủ (kèm bảng Dark Mode): `~/Documents/PPTX/README.md`.

## Cài đặt

```bash
cd slides
pnpm install            # hoặc: npm install
pnpm exec playwright install chromium   # cho việc xuất PDF/PPTX
```

## Xem slide (có animation, kèm speaker notes)

```bash
pnpm slides             # mở http://localhost:3030
```

Phím tắt: `→/Space` chuyển slide · `o` xem tổng quan · `p` presenter mode (có notes) · `d` dark.

## Xuất file

```bash
pnpm export:pdf         # → export/Hotel_Booking_Analysis_Slides.pdf  (nét nhất)
pnpm export:pptx        # → export/Hotel_Booking_Analysis_Slides.pptx (đúng 25 slide, giữ speaker notes)
pnpm export:pptx-edit   # .pptx sửa được chữ (một số thành phần thành ảnh)
pnpm export:png         # mỗi slide 1 file PNG → export/png/
pnpm notes              # PDF chỉ chứa lời thoại → export/…_Notes.pdf
pnpm build              # build web tĩnh vào dist/ để host online
```

Toàn bộ file xuất nằm trong `export/` (đã `.gitignore`) — đây là chỗ lấy file đi nộp.

> Lưu ý: mặc định `slidev export --format pptx` tách **mỗi bước click thành 1 slide** (dễ thành 100+ slide).
> Hai lệnh trên đã thêm `--with-clicks false` để file PowerPoint đúng bằng số slide của deck.

Nếu Chromium của Playwright không chạy được (thiếu thư viện hệ thống), trỏ sang trình duyệt có sẵn:

```bash
EXE="$(command -v brave || command -v google-chrome)"
pnpm exec slidev export --with-toc --output export/Hotel_Booking_Analysis_Slides \
  --executable-path "$EXE" --timeout 120000 --wait 2400
```

> Trên máy soạn deck này dùng: `--executable-path /nix/store/adc650hxq7kvclhrm5fqiivyfqmbhjs4-brave-1.100.59/bin/brave`
> và `--wait 2400` để font Inter/JetBrains Mono kịp tải trước khi chụp.

## Cấu trúc

```
slides/
├─ slides.md                  # toàn bộ nội dung 25 slide + speaker notes
├─ style.css                  # design token shadcn/Vercel Light: #FFFFFF · #FAFAFA · #E4E4E7 · #09090B · #0070F3
├─ global-bottom.vue          # footer: tên đề tài + số trang
├─ data/risk_grid.js          # lưới xác suất cho slide tương tác (sinh bởi script)
├─ components/
│  ├─ KpiCard.vue             # thẻ số liệu
│  ├─ StrategyCard.vue        # thẻ chiến lược (4 đề xuất)
│  ├─ LiveApp.vue             # ⭐ slide 21 — app full-bleed / tự hiện ảnh chụp
│  └─ RiskSimulator.vue       # ⭐ slide 22 — kéo trượt, ra xác suất huỷ
├─ setup/shortcuts.ts         # phím tắt: p = presenter, d = bút vẽ
├─ public/charts/             # biểu đồ xuất từ notebook + ảnh GUI
├─ public/qr-repo.png         # QR mã nguồn cho slide kết luận (segno, offline)
├─ export/                    # ⭐ file đi nộp: PDF + PPTX (sinh bởi pnpm export:*)
└─ scripts/
   ├─ screenshot-gui.mjs      # chụp ảnh app Streamlit (cần app đang chạy)
   ├─ build_risk_grid.py      # sinh lại data/risk_grid.js từ best_model.pkl
   └─ rebuild_charts.py       # ⭐ sinh lại 8 biểu đồ theo palette shadcn/Vercel
```

## Quy ước thiết kế (giữ được sự nhất quán)

| Quy ước | Áp dụng trong deck |
|---|---|
| **Action title** — tiêu đề là một câu khẳng định có thông điệp, không phải danh từ chung | Cả 17 tiêu đề nội dung (vd. “Đặt trước càng lâu, khách càng dễ đổi ý”, “Năm mô hình, chọn theo F1 chứ không theo accuracy”) |
| **Agenda dạng card ngang**, không bullet dọc | Slide 2 — 4 bước hiện đủ ngay, không cần click |
| **Grid 12 cột** cho bố cục lệch | `.grid-12` + `.c3 .c4 .c5 .c6 .c7 .c8` trong `style.css` (dùng ở slide 3 và slide 11) |
| **Token màu** (`style.css`): nền `#FFFFFF` · card `#FAFAFA` · viền `#E4E4E7` · chữ `#09090B` · muted `#71717A` · accent `#0070F3` · ok `#059669` · bad `#DC2626` | Toàn deck; màu chỉ dùng theo nghĩa (huỷ / giữ phòng / thông tin) |
| **Font**: Inter (mọi cấp) · JetBrains Mono (số liệu, nhãn, code) | Khai báo trong frontmatter `fonts:` của `slides.md` |
| **Hình khối**: radius 8px · viền 2px · shadow `0 1px 3px rgba(0,0,0,.05)` | Card, bảng, figure plate |
| **Closing**: 1 takeaway + Q&A + liên hệ có QR | Slide 23 — QR trỏ `github.com/DucHuynh27/ML` |

> QR sinh offline bằng `segno` (không cần mạng, không gọi API):
> `python -c "import segno; segno.make('https://github.com/DucHuynh27/ML').save('public/qr-repo.png', scale=10, border=1, dark='#09090b', light='#ffffff')"`

## Nội dung 25 slide

| # | Slide | # | Slide |
|---|---|---|---|
| 1 | Cover — 37,08% | 14 | Modeling — 5 mô hình |
| 2 | Nội dung (4 bước) | 15 | Feature importance & ROC |
| 3 | Vấn đề: lỗ kép | 16 | Divider: Hiểu biết → Quyết định |
| 4 | Bốn câu hỏi kinh doanh | 17 | 4 chiến lược |
| 5 | Dữ liệu | 18 | Bằng chứng & tác động |
| 6 | Làm sạch dữ liệu | 19 | GUI — 4 tab |
| 7 | Divider: Dữ liệu → Thông tin | 20 | Demo: dự báo 1 đơn |
| 8 | EDA đơn biến | **21** | **Dùng thử app thật (nhúng app / tự hiện ảnh)** |
| 9 | EDA nhị biến — cọc | 22 | Thử ngay — mô phỏng tương tác |
| 10 | EDA nhị biến — thời gian & yêu cầu | 23 | Kết luận + Q&A |
| 11 | EDA đa biến | 24 | Phụ lục A — metric 5 mô hình |
| 12 | Divider: Thông tin → Hiểu biết | 25 | Phụ lục B — câu hỏi thường gặp |
| 13 | Feature Engineering | | |

> Deck có **25 slide**, và PDF/PPTX cũng đúng 25 trang — slide 21 **không bao giờ trắng**
> (không có app thì nó tự hiện ảnh chụp giao diện, xem mục bên dưới).
> Lời thoại từng slide nằm trong `<!-- notes -->` của `slides.md` (bản đầy đủ ở `../KICH_BAN_THUYET_TRINH.md`).

## Tương tác & hiệu ứng (Slidev mạnh ở đây)

| Cách dùng | Ở đâu trong deck |
|---|---|
| `v-click` — hiện dần từng mục khi bấm | slide 2, 4, 6, 9, 10, 11, 13, 14, 15, 17, 18, 22 |
| `v-motion` — số liệu trượt vào | slide 3 (`37,08%`) |
| **Component Vue tương tác** | slide 23 — `components/RiskSimulator.vue`: kéo thanh trượt lead time / số yêu cầu, đổi hình thức cọc → **xác suất huỷ tính bằng chính mô hình RandomForest** (lưới xác suất sinh sẵn trong `data/risk_grid.js`) |
| **Nhúng app Streamlit vào slide (iframe)** | slide 21 — `layout: iframe` + `url: http://localhost:8501`. Xem mục dưới |

### Phím tắt (đã tuỳ chỉnh cho dễ dùng)

Slidev v53 mặc định: `d` = **dark mode**, không có phím nào cho vẽ/presenter. Deck này gán lại trong `setup/shortcuts.ts`:

| Phím | Tác dụng |
|---|---|
| `→` / `Space` | slide kế tiếp (bấm tiếp để chạy các bước `v-click`) |
| **`p`** | vào **chế độ presenter** (slide + ghi chú + slide kế tiếp) |
| **`Shift + p`** | thoát chế độ presenter |
| **`d`** | bật/tắt **bút vẽ** trực tiếp lên slide |
| `Shift + d` | bật/tắt dark mode |
| `o` | xem tổng quan toàn deck (bấm `Enter` để vào slide đang chọn) |
| `g` | nhảy nhanh tới số slide |
| `f` | toàn màn hình |

> ⚠️ **Nếu bấm phím mà không ăn**: kiểm tra xem con trỏ có đang nằm trong iframe/ô nhập liệu không
> (slide 21 nhúng app, slide 22 có thanh trượt) — bấm ra vùng trống của slide rồi bấm phím lại.

### Slide 21 — nhúng thẳng app Streamlit (tự nhận biết app có đang chạy)

Component `components/LiveApp.vue` thử kết nối `http://localhost:8501`:

| Tình huống | Slide 21 hiển thị |
|---|---|
| Đang mở slide trong trình duyệt (`pnpm slides`) **và** app đang chạy (`streamlit run app.py`) | **iframe = app thật**, chiếm trọn slide (không tiêu đề, không nhãn, không nút), bấm/lọc/kéo được ngay trên slide |
| App không chạy (kể cả khi **xuất PDF/PPTX**) | **ảnh chụp toàn bộ giao diện app** (`public/charts/gui_full.png`, có cả sidebar) — cùng khung full-bleed |

→ Nhờ vậy **không bao giờ có trang trắng** trong file nộp, mà khi demo trực tiếp thì vẫn là app sống.
Slide 21 dùng `layout: default` + class `live-slide` với `padding: 0`; footer tự ẩn bằng `:has()`.
Đổi cổng khác thì sửa hằng `url` trong `components/LiveApp.vue`.

> Khi **xuất file để nộp**, nên tắt app Streamlit trước: lúc đó slide 21 lấy ảnh chụp
> `gui_full.png` (đủ số liệu). Nếu app đang chạy, slide 21 nhúng iframe → Streamlit bị thu hẹp
> nên vài con số KPI bị cắt kiểu `€42,708,…`.

> Hai bản giao diện thử trước đây (Material You, Vercel Dark) đã xoá để thư mục gọn.
> Bảng token Dark Mode vẫn còn trong `~/Documents/PPTX/README.md` nếu cần dựng lại.

> Mẹo nhỏ: Streamlit 1.67 có popup “Help agents write better apps / Install” — bấm **“Don't show again”** một lần
> là nó không hiện lại trong lúc demo (và ảnh chụp sẽ sạch hơn).

> Ghi chú kỹ thuật 1: Slidev v53 **không còn tác dụng** với `--range` (flag được khai báo nhưng không dùng),
> nên đừng dựa vào nó để bỏ slide.
>
> Ghi chú kỹ thuật 2: nếu bạn `SIGSTOP` app rồi mới export, Playwright sẽ **timeout** khi chờ `networkidle`
> (kết nối treo). Muốn export lúc app đang chạy thì để app chạy bình thường, đừng treo nó.

Sinh lại lưới xác suất cho slide tương tác (khi đổi mô hình):

```bash
# chạy từ hotel-booking-demand/
../.venv/bin/python slides/scripts/build_risk_grid.py
```

## Sinh lại biểu đồ (palette shadcn/Vercel)

8 biểu đồ trong `public/charts/` nền trắng, chữ `#09090B`, lưới `#F0F0F2`, accent `#0070F3`,
đỏ `#DC2626` (huỷ) — xanh `#059669` (không huỷ). Không invert ảnh để "hợp dark mode".

```bash
# chạy từ hotel-booking-demand/
../.venv/bin/python slides/scripts/rebuild_charts.py
```

Script đọc `hotel_clean.csv` + `model_metrics.csv` + `roc_data.json`; confusion matrix của 5 mô hình
được tái dựng từ metric (test set 23.842 dòng, 8.840 đơn huỷ — stratify, `random_state=42`) nên
**không cần huấn luyện lại**. Muốn đổi màu: sửa khối `palette` ở đầu script rồi chạy lại.

## Làm mới ảnh GUI

`app.py` dùng cùng palette shadcn/Vercel (accent `#0070F3`, huỷ `#DC2626`, lưới `#F0F0F2`,
font Inter/Arial) + `.streamlit/config.toml` để widget ăn màu accent.

```bash
# 1) chạy app
cd .. && ../.venv/bin/streamlit run app.py --server.port 8501 &
# 2) chụp lại 3 ảnh: gui_dashboard · gui_full · gui_predict
cd slides && GUI_URL=http://localhost:8501 CHROME_PATH=$(command -v brave) pnpm screenshot:gui
```
