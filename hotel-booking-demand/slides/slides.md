---
theme: default
title: Phân tích & Dự báo Huỷ đặt phòng Khách sạn
info: |
  Đề tài cuối kỳ Machine Learning.
  Dữ liệu: Hotel Booking Demand — 119.390 lượt đặt, 2 cơ sở, giai đoạn 2015–2017.
author: Nhóm 3
highlighter: shiki
lineNumbers: false
transition: slide-left
mdc: true
fonts:
  sans: Inter
  serif: Inter
  mono: JetBrains Mono
  provider: google
exportFilename: Hotel_Booking_Analysis_Slides
layout: cover
class: navy
---

<span class="pill">Môn: Machine Learning · Đề tài cuối kỳ</span>

# Phân tích &amp; Dự báo **Huỷ đặt phòng** Khách sạn

Chuỗi khách sạn **City Hotel** &amp; **Resort Hotel** · giai đoạn 2015–2017

<div class="cover-hero">
  <div class="cover-num">37,08%</div>
  <div class="cover-cap">lượt đặt phòng bị huỷ<br/>— bài toán kinh doanh của nhóm</div>
</div>

<div class="mt-6 small">Nhóm 3 · EDA → Feature Engineering &amp; Modeling → Strategy &amp; GUI</div>

<!--
Chào thầy/cô và các bạn. Nhóm em đóng vai nhóm phân tích dữ liệu của một chuỗi khách sạn gồm 2 cơ sở:
City Hotel và Resort Hotel. Giai đoạn 2015–2017, chuỗi ghi nhận gần 37% lượt đặt bị huỷ.
Câu hỏi kinh doanh: Ai huỷ? Khi nào? Vì sao? Và làm sao để giảm?
-->

---
layout: default
---

## Bốn bước: từ dữ liệu thô đến quyết định

<div class="steps mt-8">
  <div class="step">
    <div class="k">BƯỚC 1</div>
    <h4>Dữ liệu</h4>
    <p>Hiểu nghiệp vụ, làm sạch, mô tả dữ liệu</p>
  </div>
  <div class="arrow">›</div>
  <div class="step">
    <div class="k">BƯỚC 2</div>
    <h4>Thông tin</h4>
    <p>EDA đơn biến · nhị biến · đa biến</p>
  </div>
  <div class="arrow">›</div>
  <div class="step">
    <div class="k">BƯỚC 3</div>
    <h4>Hiểu biết</h4>
    <p>Feature Engineering + mô hình dự báo</p>
  </div>
  <div class="arrow">›</div>
  <div class="step">
    <div class="k">BƯỚC 4</div>
    <h4>Chiến lược</h4>
    <p>Đề xuất hành động &amp; GUI ra quyết định</p>
  </div>
</div>

<div class="mt-8 card plain">
  <h4>Thông điệp xuyên suốt</h4>
  <p>Đây không phải một “bài tập machine learning”. Đây là hành trình <strong>dữ liệu → thông tin → hiểu biết → quyết định</strong> của một doanh nghiệp khách sạn. Mô hình chỉ là công cụ.</p>
</div>

<div class="small mt-4" style="text-align:center">
  Trình bày: 3 thành viên · slide 1–6 (Dữ liệu &amp; Thông tin) · slide 7–15 (Hiểu biết) · slide 16–21 + demo GUI (Chiến lược)
</div>

<!--
Nhóm em đi theo 4 bước: dữ liệu, thông tin, hiểu biết, chiến lược. Điểm nhấn: mô hình không phải đích đến.
-->

---
layout: default
class: navy
---

<span class="pill">Vấn đề</span>

## Huỷ phòng là khoản lỗ kép

<div class="grid-12 mt-2">
<div class="c5">

<div class="big-stat" style="font-size:6.2rem" v-motion :initial="{ opacity: 0, y: 28 }" :enter="{ opacity: 1, y: 0, transition: { duration: 700 } }">37,08%</div>
<p class="lead mt-2">lượt đặt bị huỷ <span class="muted">(119.208 đơn sau làm sạch)</span></p>

</div>
<div class="c7">

<p class="lead">Mỗi đơn huỷ không chỉ là một phòng trống — nó kéo theo doanh thu mất đi, chi phí vận hành và cơ hội bán phòng đã bị bỏ lỡ.</p>

</div>
</div>

<div class="grid-3 mt-4">
  <div class="card wine">
    <h4>Phòng trống</h4>
    <p>Phòng bị giữ chỗ rồi bỏ, không kịp bán lại — đặc biệt vào mùa cao điểm.</p>
  </div>
  <div class="card wine">
    <h4>Doanh thu mất</h4>
    <p>Đơn huỷ càng đặt trước lâu, giá phòng càng cao, thiệt hại càng lớn.</p>
  </div>
  <div class="card">
    <h4>Chi phí vận hành</h4>
    <p>Nhân sự, buồng phòng, điều phối đã chuẩn bị cho lượt đặt bị huỷ.</p>
  </div>
</div>

<!--
Con số 37% mới nghe có vẻ là con số thống kê, nhưng với khách sạn nó là tiền thật.
-->

---
layout: default
---

## Bốn câu hỏi định hình toàn bộ phân tích

<div class="grid-4 mt-6">
  <div class="card" v-click><div class="num">Ai?</div><p>Nhóm khách hàng nào có nguy cơ huỷ cao nhất?</p></div>
  <div class="card" v-click><div class="num">Khi nào?</div><p>Thời điểm nào trong hành trình đặt phòng dễ phát sinh huỷ?</p></div>
  <div class="card" v-click><div class="num">Vì sao?</div><p>Nguyên nhân nào có sức giải thích mạnh nhất?</p></div>
  <div class="card green" v-click><div class="num">Làm sao?</div><p>Can thiệp gì để giảm huỷ mà không mất khách?</p></div>
</div>

<div class="mt-8 grid-2">
<div>

<h3>Khung phân tích</h3>

- **Biến mục tiêu:** `is_canceled` — 1 là huỷ, 0 là giữ phòng
- **Đơn vị phân tích:** một *lượt đặt phòng*
- **Góc nhìn:** nhà quản lý doanh thu (revenue manager)

</div>
<div>

<blockquote>
  Chúng ta không chỉ dự đoán — chúng ta phải <strong>chỉ ra được hành động cụ thể</strong> để giảm huỷ, và lượng hoá được mức độ ảnh hưởng.
</blockquote>

</div>
</div>

<!--
Bốn câu hỏi này định hình toàn bộ phần phân tích phía sau.
-->

---
layout: default
---

## 119.208 lượt đặt — đủ để trả lời bốn câu hỏi

<div class="grid-2 grid-w-55">
<div>

<div class="grid-2" style="gap:0.8rem">
  <KpiCard value="119.390" label="lượt đặt (thô)" hint="× 32 cột · 2015–2017" />
  <KpiCard value="119.208" label="sau làm sạch" hint="× 30 cột (bỏ leakage)" />
</div>

<p class="small mt-4">Mỗi dòng là <strong>một lượt đặt phòng</strong>. Dữ liệu gồm 2 cơ sở: <strong>City Hotel</strong> (79.162 đơn, huỷ <strong>41,8%</strong>) và <strong>Resort Hotel</strong> (40.046 đơn, huỷ <strong>27,8%</strong>) — ngay từ đây đã thấy khác biệt lớn giữa hai mô hình kinh doanh.</p>

</div>
<div>

<table>
<thead><tr><th>Nhóm biến</th><th>Ví dụ</th></tr></thead>
<tbody>
<tr><td><span class="badge navy">Thời gian</span></td><td><code>lead_time</code>, tháng/năm đến, số đêm</td></tr>
<tr><td><span class="badge navy">Tiền</span></td><td><code>adr</code> (giá/đêm), <code>deposit_type</code></td></tr>
<tr><td><span class="badge navy">Kênh &amp; khách</span></td><td><code>market_segment</code>, <code>customer_type</code>, <code>country</code></td></tr>
<tr><td><span class="badge wine">Mục tiêu</span></td><td><code>is_canceled</code></td></tr>
</tbody>
</table>

<div class="card mt-4">
  <h4>Vì sao chọn bộ dữ liệu này?</h4>
  <p>Có đủ biến định lượng lẫn định tính, và một câu chuyện kinh doanh rõ ràng để phân tích đa biến.</p>
</div>

</div>
</div>

<!--
119.390 dòng × 32 cột. Biến mục tiêu is_canceled. Đây là nhật ký đặt phòng thực tế.
-->

---
layout: default
---

## Làm sạch để không đếm trùng, không lộ đáp án

<div class="grid-2 grid-w-55">
<div>

<div class="steps vertical">
  <div class="step">
    <div class="k">1 · THIẾU DỮ LIỆU</div>
    <p><code>company</code> thiếu ~94%, <code>agent</code> thiếu ~14% → điền “không có” (0 / Unknown), vì đó là thông tin không bắt buộc.</p>
  </div>
  <div class="step">
    <div class="k">2 · RÒ RỈ DỮ LIỆU</div>
    <p>Bỏ <code>reservation_status</code> &amp; <code>reservation_status_date</code> — chúng ghi <strong>kết cục cuối cùng</strong> của đơn.</p>
  </div>
  <div class="step">
    <div class="k">3 · TRÙNG LẶP</div>
    <p><strong>Giữ lại</strong> các dòng giống nhau: mỗi dòng là một lượt đặt thực.</p>
  </div>
</div>

</div>
<div>

<div class="chart-card">
  <div class="grid-2" style="grid-template-columns:1fr auto 1fr;gap:0.5rem;align-items:center">
    <div style="text-align:center">
      <div class="small">TRƯỚC</div>
      <div style="font-size:1.6rem">119.390 × 32</div>
      <div class="small">huỷ 37,04%</div>
    </div>
    <div style="text-align:center;font-size:1.6rem;color:var(--accent)">→</div>
    <div style="text-align:center">
      <div class="small">SAU</div>
      <div style="font-size:1.6rem">119.208 × 30</div>
      <div class="small">huỷ 37,08%</div>
    </div>
  </div>
</div>

<div class="card wine mt-4">
  <h4>Vì sao bỏ <code>reservation_status</code>?</h4>
  <p>Cột này chứa đáp án đã biết (Check-Out / Canceled). Giữ nó khác gì cho học sinh xem đáp án trước khi làm bài — mô hình sẽ “gian lận” mà không học được gì thực chất.</p>
</div>

</div>
</div>

<!--
Ba điểm cần nhấn: thiếu dữ liệu, bỏ leakage, giữ trùng lặp. Nếu xoá trùng lặp, tỷ lệ huỷ tụt từ 37% xuống 27,5% — sai lệch câu chuyện.
-->

---
layout: section
class: navy
---

<div class="idx">01</div>

# Từ dữ liệu → Thông tin

<div class="sub">Phân tích khám phá: đơn biến · nhị biến · đa biến</div>

<!--
Bắt đầu phần EDA — chặng biến dữ liệu thành thông tin.
-->

---
layout: default
---

## Biến nào cũng lệch — đừng tin giá trị trung bình

<div class="grid-2 grid-w-55">
<div>

- **Tỷ lệ huỷ 37%** — biến mục tiêu mất cân bằng vừa phải, không phải bài toán quá lệch.
- **`lead_time` lệch phải mạnh** — nhiều khách đặt sát ngày, một nhóm nhỏ đặt trước rất lâu.
- **`adr` (giá/đêm)** tập trung khoảng 70–150 EUR, có vài giá trị ngoại lai rất cao.
- **`total_of_special_requests`** phần lớn bằng 0 — nhiều khách không nêu yêu cầu.

<div class="card mt-4">
  <h4>Nhận định</h4>
  <p>Đây là các biến có phân phối lệch — cần lưu ý khi chia nhóm và khi diễn giải trung bình.</p>
</div>

</div>
<div>

<div class="chart-card">
  <img src="/charts/eda_1_donbien.png" alt="EDA đơn biến" />
  <div class="cap">Phân phối: huỷ · lead_time · adr</div>
</div>

</div>
</div>

<!--
Đơn biến = nhìn từng biến riêng lẻ. Chỉ ra: 37% huỷ, lead_time lệch phải, adr tập trung 70–150 EUR.
-->

---
layout: default
---

## Cọc không hoàn tiền: 99,4% đơn bị huỷ

<div class="grid-2 grid-w-60">
<div>

<h3>Hình thức đặt cọc quyết định rất nhiều</h3>

<div class="kpi-list mt-2">
  <div class="card wine" v-click>
    <div class="num">99,4%</div>
    <h4>Non Refund</h4>
    <p>Không hoàn tiền — gần như <strong>mọi</strong> đơn đều huỷ. Bất thường, cần điều tra riêng.</p>
  </div>
  <div class="card" v-click>
    <div class="num">28,4%</div>
    <h4>No Deposit</h4>
    <p>Không cọc — nhóm phổ biến nhất, tỷ lệ huỷ ở mức trung bình.</p>
  </div>
  <div class="card green" v-click>
    <div class="num">22,2%</div>
    <h4>Refundable</h4>
    <p>Cọc hoàn lại được — nhóm giữ phòng tốt nhất.</p>
  </div>
</div>

</div>
<div>

<div class="chart-card">
  <img src="/charts/eda_2_nhibien.png" alt="Huỷ theo deposit_type" />
  <div class="cap">Tỷ lệ huỷ theo deposit_type</div>
</div>

<blockquote class="mt-4">
  Con số <strong>99,4%</strong> ở nhóm <code>Non Refund</code> là dấu hiệu dữ liệu cần giải thích bằng nghiệp vụ, không thể chỉ dựa vào mô hình.
</blockquote>

</div>
</div>

<!--
Đây là slide gây sốc: Non Refund huỷ 99,4%. Cần lưu ý đây có thể là đặc thù dữ liệu (đơn bị đánh dấu huỷ để hoàn tiền kênh). Nhóm ghi nhận và điều tra.
-->

---
layout: default
---

## Đặt trước càng lâu, khách càng dễ đổi ý

<div class="grid-2 grid-w-60">
<div>

<h3>Theo thời gian đặt trước: 9,6% → 57,0%</h3>

<p class="lead">Tỷ lệ huỷ tăng đều theo thời gian đặt trước: <strong>9,6%</strong> (≤ 7 ngày) → <strong>57,0%</strong> (trên 180 ngày). Thời gian dài tạo cơ hội đổi ý.</p>

<div class="rule"></div>

<h3>Khách “có nhu cầu” thì ít huỷ hơn</h3>

<div class="grid-2" style="gap:0.8rem">
  <KpiCard v-click value="21,8%" label="Có yêu cầu đặc biệt" hint="ít huỷ hơn" tone="green" />
  <KpiCard v-click value="47,8%" label="Không yêu cầu" hint="huỷ nhiều gấp đôi" tone="wine" />
</div>

</div>
<div>

<div class="chart-card">
  <img src="/charts/leadtime_requests.png" alt="Huỷ theo nhóm lead time và yêu cầu đặc biệt" />
  <div class="cap">Tỷ lệ huỷ theo thời gian đặt trước &amp; yêu cầu đặc biệt</div>
</div>

<div class="card mt-4">
  <h4>Ý nghĩa</h4>
  <p>Yêu cầu đặc biệt là <strong>tín hiệu gắn kết</strong>: khách đã đầu tư công sức vào đơn hàng thì ít bỏ.</p>
</div>

</div>
</div>

<!--
Đặt trước lâu dễ huỷ; có yêu cầu đặc biệt thì huỷ ít hơn gần một nửa (21,8% vs 47,8%).
-->

---
layout: default
---

## Ba tín hiệu cộng lại mạnh hơn từng cái riêng

<div class="grid-12">
<div class="c8">

<div class="chart-card" style="padding:8px">
  <img src="/charts/multivariate.png" alt="Ma trận tương quan và scatter lead time × adr" />
  <div class="cap">Ma trận tương quan &amp; tương tác giữa các biến</div>
</div>

</div>
<div class="c4">

<h3>Ba tín hiệu mạnh nhất</h3>

<div class="kpi-list mt-2">
  <div class="card wine" v-click>
    <div class="num">+0,29</div>
    <h4><code>lead_time</code></h4>
    <p>Tương quan dương mạnh nhất với huỷ.</p>
  </div>
  <div class="card green" v-click>
    <div class="num">−0,23</div>
    <h4><code>total_of_special_requests</code></h4>
    <p>Càng nhiều yêu cầu, càng ít huỷ.</p>
  </div>
  <div class="card plain" v-click>
    <div class="num">+0,05</div>
    <h4><code>adr</code></h4>
    <p>Ảnh hưởng yếu — giá không phải nguyên nhân chính.</p>
  </div>
</div>

<p class="small mt-2">→ Bộ ba tín hiệu: <strong>cọc + thời gian đặt trước + yêu cầu đặc biệt</strong>.</p>

</div>
</div>

<!--
Đa biến khẳng định lại: 3 tín hiệu mạnh nhất là cọc, lead_time, special requests.
-->

---
layout: section
class: navy
---

<div class="idx">02</div>

# Từ Thông tin → Hiểu biết

<div class="sub">Feature Engineering &amp; mô hình dự báo</div>

<!--
Chặng 2: biến thông tin thành hiểu biết — tạo biến nghiệp vụ và mô hình hoá.
-->

---
layout: default
---

## Biến mới phải trả lời được câu hỏi quản trị

<div class="grid-2 grid-w-55">
<div>

<p class="lead">Từ insight EDA, nhóm tạo thêm các biến <strong>mang ý nghĩa kinh doanh</strong> — biến thô thành câu hỏi quản trị.</p>

<div class="card mt-4" v-click>
  <h4><code>expected_revenue</code> = adr × số đêm</h4>
  <p>Mỗi đơn huỷ <strong>đáng giá bao nhiêu tiền</strong> — để ưu tiên can thiệp.</p>
</div>

<div class="card mt-2" v-click>
  <h4><code>is_room_changed</code></h4>
  <p>Khách từng bị đổi loại phòng → dấu hiệu bất mãn.</p>
</div>

<div class="card mt-2" v-click>
  <h4><code>total_guests</code> · <code>adr_per_guest</code></h4>
  <p>Quy mô và giá trị bình quân mỗi khách.</p>
</div>

</div>
<div>

<table>
<thead><tr><th>Biến mới</th><th>Câu hỏi nó trả lời</th></tr></thead>
<tbody>
<tr><td><code>expected_revenue</code></td><td>Đơn này đáng bao nhiêu tiền?</td></tr>
<tr><td><code>lead_time_group</code></td><td>Đặt trước lâu hay sát ngày?</td></tr>
<tr><td><code>arrival_season</code></td><td>Có yếu tố mùa vụ không?</td></tr>
<tr><td><code>is_room_changed</code></td><td>Khách có bị đổi phòng?</td></tr>
<tr><td><code>has_special_requests</code></td><td>Khách có gắn kết với đơn?</td></tr>
<tr><td><code>cancel_history_ratio</code></td><td>Khách từng huỷ nhiều chưa?</td></tr>
<tr><td><code>weekend_ratio</code></td><td>Đơn thiên về cuối tuần?</td></tr>
</tbody>
</table>

<p class="small mt-4">Điểm cốt lõi: biến mới không chỉ để “mô hình tốt hơn”, mà để <strong>trả lời câu hỏi kinh doanh</strong>.</p>

</div>
</div>

<!--
Feature Engineering là cầu nối thông tin → hiểu biết. Mỗi biến mới gắn với một câu hỏi quản trị.
-->

---
layout: default
---

## Năm mô hình, chọn theo F1 chứ không theo accuracy

<div class="grid-2 grid-w-55">
<div>

<div class="grid-2" style="gap:0.8rem">
  <KpiCard v-click value="0,764" label="F1-score (best)" hint="Random Forest" />
  <KpiCard v-click value="0,909" label="ROC-AUC" hint="phân biệt tốt" />
  <KpiCard v-click value="0,778" label="Recall" hint="bắt được đơn huỷ" tone="green" />
  <KpiCard v-click value="0,822" label="Accuracy" hint="độ chính xác chung" />
</div>

<p class="small mt-2">Nhóm thử <strong>5 mô hình</strong> (Logistic Regression, Decision Tree, Random Forest, KNN, Gradient Boosting) — cùng pipeline, cùng tập dữ liệu. Vì mục tiêu là <strong>không bỏ sót đơn có nguy cơ huỷ</strong>, nhóm ưu tiên <strong>F1 &amp; ROC-AUC</strong> hơn accuracy thuần.</p>

<div class="card plain mt-2">
  <h4>Chọn theo F1, không theo accuracy</h4>
  <p>KNN có accuracy 0,8284 (cao nhất) nhưng F1 chỉ 0,7577 → bỏ sót nhiều đơn huỷ. Random Forest cân bằng tốt nhất.</p>
</div>

</div>
<div>

<div class="chart-card">
  <img src="/charts/model_comparison.png" alt="So sánh 5 mô hình" />
  <div class="cap">So sánh 5 mô hình theo F1 / ROC-AUC / Recall</div>
</div>

<div class="card mt-2">
  <h4>Best model: Random Forest</h4>
  <p>Cân bằng tốt nhất giữa bắt đúng đơn huỷ và hạn chế báo động sai → đủ tin cậy để đưa vào GUI.</p>
</div>

</div>
</div>

<!--
5 mô hình, chọn theo F1 và ROC-AUC. Random Forest thắng với F1 0.764, AUC 0.909. Nhấn: mô hình là công cụ, không phải đích.
-->

---
layout: default
---

## Mô hình lặp lại đúng thứ tự tín hiệu của EDA

<div class="grid-2 grid-w-60">
<div>

<h3>Top 5 biến quan trọng nhất</h3>

<table class="mt-2" style="font-size:0.78rem">
<thead><tr><th>#</th><th>Biến</th><th>Mức đóng góp</th></tr></thead>
<tbody>
<tr class="best"><td>1</td><td><code>deposit_type</code></td><td>24,85%</td></tr>
<tr><td>2</td><td><code>country</code></td><td>13,57%</td></tr>
<tr><td>3</td><td><code>lead_time</code></td><td>10,52%</td></tr>
<tr><td>4</td><td><code>customer_type</code></td><td>8,80%</td></tr>
<tr><td>5</td><td><code>is_room_changed</code></td><td>7,95%</td></tr>
</tbody>
</table>

<blockquote class="mt-2">
  <code>deposit_type</code> và <code>lead_time</code> nằm trong top đầu — <strong>khớp đúng</strong> kết luận từ EDA.
</blockquote>

</div>
<div>

<div class="chart-card" style="padding:6px">
  <img src="/charts/roc_curves.png" alt="Đường cong ROC" style="max-height:290px;object-fit:contain" />
  <div class="cap">Đường cong ROC của các mô hình</div>
</div>

<div class="card green mt-2" v-click>
  <h4>Ý nghĩa</h4>
  <p>Mô hình không tạo ra chân lý mới — nó <strong>lượng hoá</strong> điều EDA đã chỉ ra. Đó là bằng chứng chéo cho chiến lược phía sau.</p>
</div>

</div>
</div>

<!--
Điểm chốt: mô hình xác nhận insight. deposit_type dẫn đầu 24,85% — trùng với EDA. Vậy chiến lược có cơ sở vững.
-->

---
layout: section
class: navy
---

<div class="idx">03</div>

# Từ Hiểu biết → Quyết định

<div class="sub">Chiến lược kinh doanh &amp; công cụ ra quyết định</div>

<!--
Chặng cuối — phần quan trọng nhất: biến hiểu biết thành chiến lược có thể thực thi.
-->

---
layout: default
class: navy
---

## Bốn hành động, xếp theo mức tác động

<div class="grid-2 mt-4" style="gap:1rem">
  <StrategyCard v-click icon="💳" title="Cọc theo thời gian đặt trước" tag="Revenue policy"
    proof="No Deposit + đặt trước > 60 ngày: 50.562 đơn, tỷ lệ huỷ 35,4%">
    Đặt trước <strong>&gt; 60 ngày</strong> mà chưa cọc → yêu cầu cọc <strong>20–30%</strong>. Trên <strong>120 ngày</strong> → cọc 50% hoặc thẻ đảm bảo.
  </StrategyCard>

  <StrategyCard v-click icon="📈" title="Overbooking thông minh" tag="Capacity"
    proof="Dùng xác suất huỷ từ mô hình để tính hệ số an toàn">
    Áp hệ số overbooking <strong>5–10%</strong> vào mùa cao điểm — vừa không bán thiếu phòng, vừa không bỏ phí phòng trống do huỷ.
  </StrategyCard>
</div>

<div class="grid-2 mt-2" style="gap:1rem">
  <StrategyCard v-click icon="🎯" title="Tối ưu kênh &amp; marketing" tag="Acquisition"
    proof="Nhóm có yêu cầu đặc biệt: huỷ 21,8% · không có: 47,8%">
    Ưu đãi cho khách đặt <strong>trực tiếp (Direct)</strong> vì giữ phòng tốt hơn Online TA/Groups. <strong>Khuyến khích khách nhập yêu cầu đặc biệt</strong> — nhóm này huỷ ít hơn rõ rệt.
  </StrategyCard>

  <StrategyCard v-click icon="🔔" title="Cảnh báo sớm" tag="Retention"
    proof="Chạy mô hình lên danh sách đơn sắp check-in">
    Rà soát trước <strong>T-14 và T-7 ngày</strong>; đơn rủi ro cao → CSKH <strong>gọi xác nhận</strong> và chào ưu đãi giữ phòng.
  </StrategyCard>
</div>

<!--
Bốn chiến lược: cọc theo lead time, overbooking, tối ưu kênh + khuyến khích special request, cảnh báo sớm. Mỗi cái đều có con số chống lưng.
-->

---
layout: default
---

## Mỗi đề xuất đều có số liệu chống lưng

<div class="grid-2 grid-w-55">
<div>

<h3>Nhóm rủi ro lớn nhất</h3>

<div class="card wine mt-2" v-click>
  <div class="num" style="font-size:1.4rem">50.562 đơn</div>
  <h4>No Deposit + đặt trước &gt; 60 ngày — huỷ 35,4%</h4>
</div>

<table style="font-size:0.78rem">
<thead><tr><th>Nhóm rủi ro</th><th>Hành động</th><th>KPI theo dõi</th></tr></thead>
<tbody>
<tr><td>Chưa cọc, đặt sớm</td><td>Yêu cầu cọc 20–30%</td><td>Tỷ lệ huỷ nhóm</td></tr>
<tr><td>0 yêu cầu đặc biệt</td><td>Nhắc nhập yêu cầu</td><td>% đơn có yêu cầu</td></tr>
<tr><td>Rủi ro cao (mô hình)</td><td>Gọi xác nhận T-14 / T-7</td><td>Số đơn được cứu</td></tr>
<tr><td>Kênh Online TA</td><td>Ưu đãi chuyển sang Direct</td><td>Tỷ lệ Direct</td></tr>
</tbody>
</table>

</div>
<div>

<div class="card green">
  <h4>Cách đo hiệu quả</h4>
  <p>Trước – sau khi áp chính sách: so tỷ lệ huỷ của <strong>nhóm can thiệp</strong> với <strong>nhóm đối chứng</strong> cùng kỳ, cùng cơ sở.</p>
</div>

<div class="card mt-2">
  <h4>Nguyên tắc</h4>
  <p>Can thiệp phải <strong>giữ khách</strong>, không đuổi khách: cọc và xác nhận phải đi kèm lợi ích (ưu đãi, linh hoạt đổi ngày).</p>
</div>

<div class="small mt-2">Chi tiết chất lượng dự báo: xem ROC &amp; ma trận nhầm lẫn ở tab “Mô hình” của GUI.</div>

</div>
</div>

<!--
Nhóm rủi ro lớn nhất: 50.562 đơn No Deposit + đặt trước >60 ngày, huỷ 35,4%. Bảng ghép nhóm rủi ro với hành động và KPI. Đo hiệu quả bằng before/after trên nhóm đối chứng.
-->

---
layout: default
class: navy
---

## GUI: từ mô hình đến quyết định trong vài giây

<div class="grid-2 grid-w-55">
<div>

<span class="pill">Streamlit Web App</span>

<h3>Bốn tab cho bốn câu hỏi</h3>

<div class="grid-2 mt-2" style="gap:0.6rem">
  <div class="card"><h4>1 · KPI &amp; EDA</h4><p>Tổng quan, tỷ lệ huỷ, doanh thu thất thoát</p></div>
  <div class="card"><h4>2 · Mô hình</h4><p>So sánh 5 mô hình, mức quan trọng biến</p></div>
  <div class="card green"><h4>3 · Dự báo 1 đơn</h4><p>Nhập thông tin → rủi ro + đề xuất</p></div>
  <div class="card"><h4>4 · Chiến lược</h4><p>Tóm tắt 4 đề xuất hành động</p></div>
</div>

<p class="small mt-2">Ứng dụng web chạy được cho cả bộ phận — <strong>không phải notebook</strong>.</p>

</div>
<div>

<div class="chart-card" style="padding:6px">
  <img src="/charts/gui_dashboard.png" alt="Giao diện Streamlit" />
  <div class="cap">Tab KPI &amp; EDA — dashboard Streamlit</div>
</div>

<div class="small mt-2 muted" style="text-align:center">
  <span class="mono" style="color:var(--accent)">streamlit run app.py</span> → localhost:8501
</div>

</div>
</div>

<!--
DEMO bước 1: mở dashboard, chỉ tab KPI: 119.208 lượt đặt, huỷ 37,08%, thất thoát €16,7 triệu, biểu đồ cọc / phân khúc / lead time.
-->

---
layout: default
class: navy
---

## Một đơn thật: 56,8% nguy cơ, kèm việc cần làm

<div class="grid-2 grid-w-55">
<div>

<span class="pill">Ca demo thực tế</span>

<table class="mt-2" style="font-size:0.8rem">
<tbody>
<tr><td>Cơ sở · Phân khúc</td><td>City Hotel · Online TA</td></tr>
<tr><td>Loại khách</td><td>Transient (khách lẻ)</td></tr>
<tr><td>Hình thức cọc</td><td><strong>No Deposit</strong></td></tr>
<tr><td>Số ngày đặt trước</td><td><strong>220 ngày</strong></td></tr>
<tr><td>Yêu cầu đặc biệt</td><td><strong>0</strong></td></tr>
</tbody>
</table>

<div class="card wine mt-2">
  <h4>Mô hình trả về</h4>
  <p>Xác suất huỷ <strong>56,8%</strong> → cảnh báo <strong>nguy cơ cao</strong>, đề xuất <strong>yêu cầu cọc 20–30%</strong> và chủ động hỏi nhu cầu của khách.</p>
</div>

</div>
<div>

<div class="chart-card" style="padding:6px">
  <img src="/charts/gui_predict.png" alt="Kết quả dự báo một đơn" />
  <div class="cap">Tab “Dự báo 1 đơn” — kết quả trả về tức thì</div>
</div>

</div>
</div>

<!--
DEMO bước 2: sang tab "Dự báo 1 đơn", nhập đúng ca demo này, bấm Dự báo → ra 56,8% kèm cảnh báo đỏ và 2 gợi ý hành động.
Chốt: đây là "hỗ trợ ra quyết định" — từ dữ liệu đến việc cần làm.
-->

---
layout: default
class: live-slide
---

<LiveApp />

<!--
SLIDE DEMO TRỰC TIẾP.

- Khi MỞ SLIDE TRONG TRÌNH DUYỆT (pnpm slides) và app đang chạy (`streamlit run app.py`,
  cổng 8501): slide này nhúng thẳng app Streamlit -> thầy/cô bấm/lọc/kéo được ngay tại chỗ.
- Khi KHÔNG có app (ví dụ lúc xuất PDF/PPTX): slide tự hiện ảnh chụp giao diện app,
  nên không bao giờ bị trắng trang.

Nếu app chạy cổng khác: sửa `url` trong components/LiveApp.vue.
-->

---
layout: default
class: navy
---

## Tự kéo thử: đổi cọc, đổi số ngày, xem rủi ro

<p class="small">Kéo thanh trượt, đổi hình thức cọc — xác suất tính bằng chính mô hình RandomForest đã huấn luyện.</p>

<RiskSimulator class="mt-2" />

<p class="small mt-4">
  Slidev mạnh ở đây: mỗi slide là một ứng dụng web (<strong>Vue</strong>) — nhúng được component tương tác, biểu đồ động,
  hoặc iframe (ví dụ nhúng thẳng app Streamlit). Khác hẳn PowerPoint: người xem <strong>tự thử what-if</strong> ngay trên slide.
</p>

<!--
Phần gây ấn tượng mạnh: mời thầy/cô kéo thanh "Số ngày đặt trước" từ 30 → 360 và xem xác suất leo từ ~25% lên ~60%.
Đổi sang "Non Refund" → gần 100%. Đây là tương tác thật, tính bằng mô hình đã train (không phải hình vẽ).
-->

---
layout: default
class: navy
---

## Ba điều mang về

<div class="grid-2 mt-4" style="gap:1.2rem">
<div>

<div class="card" v-click><h4>Giá trị cốt lõi</h4><p>Không nằm ở mô hình, mà ở việc <strong>hiểu khách hàng và đề xuất hành động cụ thể</strong>.</p></div>

<div class="card green mt-2" v-click><h4>Hành trình</h4><p>Dữ liệu → Thông tin → Hiểu biết → Chiến lược → <strong>Công cụ ra quyết định</strong>.</p></div>

</div>
<div>

<div class="card wine" v-click><h4>Hạn chế đã ghi nhận</h4><p>Giữ dòng trùng lặp → một đơn có thể nằm ở cả tập huấn luyện <em>và</em> kiểm thử, nên chỉ số mô hình <strong>lạc quan hơn thực tế</strong>.</p></div>

<div class="card mt-2" v-click><h4>Hướng phát triển</h4><p>Tách khách theo lịch sử để tránh trùng lặp, và theo dõi huỷ theo thời gian thực.</p></div>

</div>
</div>

<div class="closing">
  <div>
    <div class="takeaway">Huỷ phòng <strong>dự báo được</strong> — và <strong>chặn được</strong>, nếu can thiệp đúng nhóm rủi ro.</div>
    <div class="thanks">Cảm ơn thầy/cô và các bạn · Q&amp;A</div>
  </div>
  <div class="qr">
    <img src="/qr-repo.png" alt="QR mã nguồn" />
    <div class="qr-cap"><span class="mono">github.com/DucHuynh27/ML</span><br/>mã nguồn · notebook · app</div>
  </div>
</div>

<!--
Kết: giá trị cốt lõi là hiểu khách hàng. Nêu thẳng hạn chế trùng lặp train/test. Cảm ơn và mời Q&A.
-->

---
layout: default
class: navy
---

## Phụ lục A · Bảng metric 5 mô hình

<table class="mt-6">
<thead><tr><th>Mô hình</th><th>Accuracy</th><th>Precision</th><th>Recall</th><th>F1</th><th>ROC-AUC</th></tr></thead>
<tbody>
<tr class="best"><td>Random Forest</td><td>0,8220</td><td>0,7509</td><td>0,7779</td><td>0,7642</td><td>0,9091</td></tr>
<tr><td>KNeighbors (KNN)</td><td>0,8284</td><td>0,7950</td><td>0,7238</td><td>0,7577</td><td>0,8878</td></tr>
<tr><td>Decision Tree</td><td>0,8148</td><td>0,7364</td><td>0,7794</td><td>0,7573</td><td>0,9020</td></tr>
<tr><td>Gradient Boosting</td><td>0,8282</td><td>0,8053</td><td>0,7077</td><td>0,7533</td><td>0,9050</td></tr>
<tr><td>Logistic Regression</td><td>0,7988</td><td>0,7128</td><td>0,7662</td><td>0,7385</td><td>0,8891</td></tr>
</tbody>
</table>

<div class="card mt-4">
  <h4>Vì sao chọn Random Forest dù KNN “đúng” nhiều hơn?</h4>
  <p>KNN có accuracy 0,8284 &gt; 0,8220 nhưng F1 chỉ 0,7577 và ROC-AUC 0,8878 — bắt sót nhiều đơn huỷ. Với bài toán này, <strong>F1</strong> quan trọng hơn accuracy.</p>
</div>

<div class="small mt-4">Xem số đầy đủ trong <span class="mono">model_metrics.csv</span> sinh ra khi chạy notebook.</div>

<!--
Slide dự phòng nếu thầy hỏi sâu về metric. Số đầy đủ nằm trong model_metrics.csv.
-->

---
layout: default
---

## Phụ lục B · Câu hỏi thường gặp

<div class="grid-2 mt-4" style="gap:1rem">
<div>

<div class="card"><h4>Vì sao bỏ <code>reservation_status</code>?</h4><p>Đó là rò rỉ dữ liệu — ghi trạng thái cuối cùng (Check-Out / Canceled), tức đã biết trước đáp án.</p></div>

<div class="card mt-2"><h4>Vì sao giữ dòng trùng lặp?</h4><p>Mỗi dòng là một lượt đặt thực. Xoá đi làm tỷ lệ huỷ sai lệch (37% → 27,5%). Đã nêu là hạn chế khi đánh giá.</p></div>

<div class="card mt-2"><h4>Vì sao chọn Random Forest?</h4><p>Cân bằng tốt nhất giữa F1 và ROC-AUC: bắt được nhiều đơn huỷ mà vẫn ít báo động sai.</p></div>

</div>
<div>

<div class="card"><h4>Mô hình có giá trị gì?</h4><p>Là công cụ <strong>lượng hoá rủi ro từng đơn</strong> để hỗ trợ ra quyết định — không phải mục tiêu cuối cùng.</p></div>

<div class="card mt-2"><h4>Đơn vị tiền tệ?</h4><p><code>adr</code> (giá phòng/đêm) tính theo EUR.</p></div>

<div class="card green mt-2"><h4>Làm sao biết chính sách hiệu quả?</h4><p>So sánh before/after giữa nhóm can thiệp và nhóm đối chứng cùng kỳ, cùng cơ sở.</p></div>

</div>
</div>

<!--
Phụ lục B: 5 câu thầy dễ hỏi + trả lời gợi ý. Ai trong nhóm cũng cần nắm.
-->



