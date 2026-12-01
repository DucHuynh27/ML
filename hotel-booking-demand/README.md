# Hotel Booking — Phân tích & Dự báo Huỷ đặt phòng

## Chạy nhanh (đã có `.venv` ở gốc repo `ML/`)
```bash
cd hotel-booking-demand

# 1) GUI Streamlit  → http://localhost:8501
../.venv/bin/streamlit run app.py --server.port 8501

# 2) Slide Slidev   → http://localhost:3030
cd slides && pnpm install
pnpm slides
```
> Lần đầu chưa có `best_model.pkl` thì phải chạy notebook trước (mục dưới).
> File đi nộp (PDF/PPTX) nằm ở `slides/export/`, sinh bằng `pnpm export:pdf` / `pnpm export:pptx`.

## Yêu cầu
- Python 3.11+
- (Tuỳ chọn) Nix: `nix develop` để tạo sẵn môi trường ảo `.venv`

## Cài đặt (khuyên dùng venv)
```bash
cd hotel-booking-demand
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Chạy notebook (Phần 1–9)
```bash
jupyter lab
# hoặc: python -m ipykernel install --user --name hotel-ml --display-name "Python (hotel-ml)"
```
Mở `Hotel_Booking_Analysis.ipynb` → chọn kernel `hotel-ml` → **Run All**.

Chạy lại toàn bộ notebook không cần mở giao diện (khoảng 1 phút, ghi đè output + artifact):

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=1800 Hotel_Booking_Analysis.ipynb
```

> Notebook tự phát hiện môi trường: chạy **local** dùng thư mục dự án; chạy trên **Colab** thì mount Drive.

## Chạy GUI (Streamlit)
```bash
../.venv/bin/streamlit run app.py --server.port 8501   # hoặc: streamlit run app.py
```
Mở `http://localhost:8501`. Cần `best_model.pkl` (chạy notebook ít nhất 1 lần).

## Dữ liệu & kết quả
- `dataset/hotel_bookings.csv` — dữ liệu thô.
- `hotel_clean.csv` — dữ liệu sạch chuẩn (119.208 dòng, tỷ lệ huỷ ~37,08%).
- `best_model.pkl`, `model_metrics.csv`, `feature_importance.csv`, `roc_data.json`, `model_artifacts/` — kết quả sinh ra khi chạy notebook.

## Cấu trúc
```
hotel-booking-demand/
├─ Hotel_Booking_Analysis.ipynb   # notebook gộp Phần 1–9
├─ app.py                              # GUI Streamlit (Phần 8)
├─ prepare_clean_data.py               # quy tắc làm sạch chuẩn
├─ features.py                         # ⭐ feature engineering dùng chung (app.py + script lưới)
├─ requirements.txt · README.md
├─ dataset/hotel_bookings.csv          # dữ liệu thô (16.8 MB)
├─ hotel_clean.csv                     # sinh ra khi chạy notebook (119.208 dòng)
├─ best_model.pkl · model_metrics.csv · feature_importance.csv · roc_data.json
├─ model_artifacts/                    # roc_curves.png + confusion_matrices.png (app dùng)
└─ slides/                             # deck Slidev (xem slides/README.md)
   ├─ slides.md · style.css · components/ · public/ · scripts/
   └─ export/                          # ⭐ file đi nộp: PDF + PPTX
```

## Lưu ý
- Cần chạy notebook **ít nhất 1 lần** trước khi mở GUI (để có `best_model.pkl`).
- `hotel_clean.csv` là **một bản chuẩn duy nhất** (119.208 dòng) — dùng chung cho cả nhóm.
- `features.py` là **bản chuẩn feature engineering**; phải khớp **cell 22** của notebook
  (notebook giữ bản sao riêng để chạy được trên Colab). Sửa feature thì sửa cả hai chỗ.
- `is_room_changed` đã bị **bỏ** vì rò rỉ dữ liệu (phòng chỉ được gán khi khách tới).

## Slide thuyết trình (Slidev)
```bash
cd slides
pnpm install
pnpm slides        # xem slide (http://localhost:3030)
pnpm export:pdf    # → slides/export/Hotel_Booking_Analysis_Slides.pdf
pnpm export:pptx   # → slides/export/Hotel_Booking_Analysis_Slides.pptx
```
Chi tiết xem `slides/README.md`. Lời thoại từng slide nằm trong `<!-- notes -->` của `slides.md`.
