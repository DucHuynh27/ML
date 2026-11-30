# KỊCH BẢN THUYẾT TRÌNH
## Phân tích & Dự báo Huỷ đặt phòng khách sạn
*Thời lượng: ~12–14 phút · 3 người trình bày (Chia theo phần, nhưng ai cũng nắm toàn bộ)*

> **Nguyên tắc xuyên suốt (theo yêu cầu thầy):** Mình KHÔNG trình bày "bài tập machine learning".
> Mình đóng vai **nhóm phân tích dữ liệu của một chuỗi khách sạn**, kể câu chuyện từ **dữ liệu → thông tin → hiểu biết → chiến lược kinh doanh**, và kết thúc bằng **một giao diện (GUI) ra quyết định**. Mô hình chỉ là công cụ hỗ trợ.

---

## SLIDE 1 — Mở đầu & Bối cảnh (Người 1 · 1 phút)
**Nói:**
> "Xin chào thầy/cô và các bạn. Nhóm em đóng vai **nhóm phân tích dữ liệu của một chuỗi khách sạn** gồm 2 cơ sở: **City Hotel** và **Resort Hotel**.
> Trong giai đoạn 2015–2017, chuỗi ghi nhận một vấn đề rất đau đầu: **gần 37% lượt đặt phòng bị huỷ** — mỗi đơn huỷ là một phòng trống, một khoản doanh thu mất đi và chi phí vận hành phát sinh.
> Câu hỏi kinh doanh của nhóm em rất cụ thể: **Ai huỷ? Khi nào huỷ? Vì sao huỷ? Và làm sao để giảm?**"

**Chiếu:** Slide tiêu đề + con số **37%** nổi bật.

---

## SLIDE 2 — Dữ liệu mình có gì (Người 1 · 1 phút)
**Nói:**
> "Dữ liệu là **nhật ký đặt phòng**: **119.390 dòng × 32 cột**, mỗi dòng là **một lượt đặt**.
> Trong đó có cả biến định lượng (`lead_time` = đặt trước bao nhiêu ngày, `adr` = giá phòng/đêm, số đêm lưu trú…) và định tính (`market_segment` = kênh đặt, `deposit_type` = hình thức cọc, loại khách…).
> Biến mục tiêu là **`is_canceled`**: 1 là huỷ, 0 là không huỷ."

**Chiếu:** Bảng glossary (ý nghĩa 32 cột) — nói gọn, không đọc hết.

---

## SLIDE 3 — Làm sạch dữ liệu (Người 1 · 1 phút)
**Nói:**
> "Trước khi phân tích, nhóm làm sạch dữ liệu. Ba điểm đáng chú ý:
> 1. **Thiếu dữ liệu**: `company` thiếu tới 94%, `agent` thiếu 14% — vì đó là thông tin 'không bắt buộc', nên điền giá trị 'không có' (0 / Unknown).
> 2. **Bỏ rò rỉ (leakage)**: hai cột `reservation_status` và `reservation_status_date` **ghi lại kết cục cuối cùng** của đơn. Nếu giữ, mô hình 'nhìn thấy đáp án' trước khi dự đoán — giống như cho học sinh xem đáp án rồi mới làm bài. Vì vậy nhóm **loại bỏ**.
> 3. **Trùng lặp**: nhóm quyết định **giữ lại** các dòng giống nhau (không xoá), vì mỗi dòng là một lượt đặt thực; xoá đi sẽ làm sai lệch tỷ lệ huỷ (từ 37% xuống 27%). Sau làm sạch còn **119.208 dòng**."

**Chiếu:** Bảng "trước → sau" làm sạch.

---

## SLIDE 4 — Phân tích ĐƠN BIẾN (Người 1 · 1 phút)
**Nói:**
> "Phân tích **đơn biến** = nhìn từng biến riêng lẻ.
> - Tỷ lệ huỷ **37%**.
> - `lead_time` (đặt trước bao lâu) **lệch phải mạnh**: nhiều khách đặt sát ngày, một nhóm đặt trước rất lâu.
> - `adr` (giá phòng) tập trung 70–150 EUR."

**Chiếu:** 3 biểu đồ đơn biến (phân phối huỷ, lead_time, adr).

---

## SLIDE 5 — Phân tích NHỊ BIẾN (Người 1 · 1.5 phút) ⭐
**Nói:**
> "Phân tích **nhị biến** = xem quan hệ giữa 2 biến. Đây là chỗ ra **thông tin** quan trọng nhất:
> - **Hình thức cọc là yếu tố số 1**: đơn `Non Refund` (không hoàn tiền) có tỷ lệ huỷ **99,4%** — cực bất thường, cần điều tra; `No Deposit` huỷ **28,4%**.
> - **Kênh đặt phòng**: nhóm `Groups` và `Online TA` huỷ cao hơn hẳn `Direct` và `Corporate`.
> - **Đặt trước càng lâu càng dễ huỷ**: nhóm đặt trước > 180 ngày huỷ cao nhất.
> - **Khách có yêu cầu đặc biệt thì ít huỷ**: 21,8% so với 47,8% ở nhóm không có yêu cầu."

**Chiếu:** biểu đồ huỷ theo deposit_type, market_segment, lead_time_group.

---

## SLIDE 6 — Phân tích ĐA BIẾN (Người 1 · 1 phút)
**Nói:**
> "Phân tích **đa biến** = nhiều biến cùng lúc (heatmap tương quan, biểu đồ tương tác).
> Kết quả: `lead_time` tương quan **dương** với huỷ, `total_of_special_requests` tương quan **âm**, `adr` ảnh hưởng yếu.
> → Tổng hợp lại: **cọc + thời gian đặt trước + yêu cầu đặc biệt** là 3 tín hiệu mạnh nhất."

**Chiếu:** heatmap + scatter đa biến.

---

## SLIDE 7 — Feature Engineering: từ Thông tin → Hiểu biết (Người 2 · 1 phút)
**Nói:**
> "Từ insight trên, nhóm **tạo thêm biến nghiệp vụ** để 'xào nấu' thông tin thành hiểu biết:
> - `expected_revenue` = giá × số đêm → biết **mỗi đơn huỷ đáng giá bao nhiêu tiền**.
> - `lead_time_group` = nhóm thời gian đặt trước.
> - `arrival_season` = mùa → phát hiện yếu tố mùa vụ.
> - `is_room_changed`, `total_guests`, `has_special_requests`…"

**Chiếu:** bảng các biến mới + ý nghĩa kinh doanh.

---

## SLIDE 8 — Mô hình dự báo: chỉ là CÔNG CỤ (Người 2 · 1.5 phút)
**Nói:**
> "Nhóm xây dựng một pipeline chuẩn và thử **5 mô hình** (Logistic Regression, Decision Tree, Random Forest, KNN, Gradient Boosting).
> Vì mục tiêu là **không bỏ sót đơn có nguy cơ huỷ**, nhóm ưu tiên chỉ số **F1 và ROC-AUC** hơn là độ chính xác.
> Kết quả tốt nhất: **Random Forest** — F1 ≈ **0.76**, ROC-AUC ≈ **0.91**.
> Quan trọng hơn: mô hình **xác nhận lại** insight — 3 biến quan trọng nhất đúng là **`deposit_type`, `country`, `lead_time`**."

**Chiếu:** bảng metric 5 mô hình + ROC + feature importance.
*Nhấn mạnh: "Mô hình không phải đích đến, nó chỉ là công cụ để lượng hoá mức rủi ro."*

---

## SLIDE 9 — CHIẾN LƯỢC KINH DOANH: từ Hiểu biết → Ra quyết định (Người 3 · 2.5 phút) ⭐⭐
**Nói:**
> "Đây là phần quan trọng nhất — **hiểu biết dữ liệu chuyển thành chiến lược**:
>
> **1. Chính sách đặt cọc theo thời gian đặt trước**
> - Đặt trước > 60 ngày mà chưa cọc (`No Deposit`) → yêu cầu **cọc 20–30%**.
> - Đặt trước > 120 ngày → cọc 50% hoặc thẻ đảm bảo.
>
> **2. Overbooking thông minh**
> - Dùng xác suất huỷ từ mô hình để tính **hệ số overbooking an toàn (5–10%)** vào mùa cao điểm — vừa không bán thiếu phòng, vừa không bỏ phí phòng trống.
>
> **3. Tối ưu kênh & marketing**
> - Ưu đãi cho khách đặt **trực tiếp (Direct)** vì tỷ lệ giữ phòng cao hơn `Online TA`/`Groups`.
> - **Khuyến khích khách nhập yêu cầu đặc biệt** — nhóm này huỷ ít hơn rõ rệt (21,8% vs 47,8%).
>
> **4. Cảnh báo sớm**
> - Chạy mô hình lên danh sách đơn sắp check-in (trước 14 & 7 ngày); đơn rủi ro cao → CSKH gọi xác nhận."

**Chiếu:** slide 4 đề xuất + con số chống lưng.

---

## SLIDE 10 — DEMO GUI (Người 3 · 2 phút) ⭐⭐⭐
> **Đây là phần gây ấn tượng — mở app Streamlit (KHÔNG dùng Colab).**

**Thao tác demo:**
1. Mở dashboard → chỉ **KPI**: tổng lượt đặt, **tỷ lệ huỷ 37%**, **thất thoát do huỷ (€)**.
2. Chỉ biểu đồ EDA: huỷ theo cọc / phân khúc / thời gian đặt trước.
3. Sang tab **"Dự báo 1 đơn"**: nhập thử
   - Đặt trước **90 ngày**, **No Deposit**, **0 yêu cầu đặc biệt**, City Hotel
   → app báo **xác suất huỷ cao** + **đề xuất hành động** (yêu cầu cọc, gọi xác nhận).
4. Sang tab **"Chiến lược"**: tóm tắt 4 đề xuất.

**Nói khi demo:**
> "Giao diện này là nơi nhân viên **sử dụng thật** — nhập một đơn, ra ngay mức rủi ro và việc cần làm. Đây chính là 'hỗ trợ ra quyết định' mà môn học hướng tới."

---

## SLIDE 11 — Kết luận (Người 3 · 30 giây)
**Nói:**
> "Tóm lại: nhóm đã đi từ **dữ liệu thô** → **thông tin** (EDA) → **hiểu biết** (feature engineering + mô hình) → **chiến lược** (giảm huỷ) → và **công cụ ra quyết định** (GUI).
> Giá trị cốt lõi không nằm ở mô hình, mà ở việc **hiểu khách hàng và đề xuất hành động cụ thể**.
> *Hạn chế:* do giữ các dòng trùng lặp, một đơn có thể xuất hiện ở cả tập huấn luyện lẫn kiểm thử, nên kết quả mô hình có thể lạc quan hơn thực tế — nhóm ghi nhận để cải thiện."

---

# PHỤ LỤC A — Chia việc trình bày (gợi ý)
| Người | Slide | Nội dung |
|---|---|---|
| **Người 1** | 1–6 | Bối cảnh, dữ liệu, làm sạch, EDA (đơn/nhị/đa biến) |
| **Người 2** | 7–8 | Feature Engineering, Mô hình (công cụ) |
| **Người 3** | 9–11 + Demo | Chiến lược, GUI, Kết luận |

*Ai cũng phải trả lời được câu hỏi về toàn bộ 8 phần.*

# PHỤ LỤC B — Câu hỏi thầy có thể hỏi & trả lời gợi ý
- **"Vì sao bỏ `reservation_status`?"** → Vì nó là rò rỉ dữ liệu: nó ghi trạng thái cuối cùng (Check-Out/Canceled), tức đã biết trước đáp án.
- **"Vì sao giữ dòng trùng lặp?"** → Mỗi dòng là 1 lượt đặt thực; xoá sẽ làm tỷ lệ huỷ sai lệch (37% → 27,5%). Đã nêu rõ là hạn chế khi đánh giá.
- **"Vì sao chọn Random Forest?"** → Cân bằng tốt nhất giữa F1/ROC-AUC — không bỏ sót nhiều đơn huỷ mà vẫn ít báo động sai.
- **"Mô hình có giá trị gì?"** → Là công cụ **lượng hoá rủi ro từng đơn** để ra chiến lược, không phải mục tiêu cuối.
- **"Đơn vị tiền là gì?"** → `adr` (giá phòng/đêm) theo EUR.
