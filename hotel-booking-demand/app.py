"""
Phần 8 — Streamlit Web Dashboard
Phân tích KPI/EDA huỷ phòng, đánh giá 5 mô hình và dự báo nguy cơ huỷ cho 1 đơn.

Chạy local:
    cd hotel-booking-demand
    ../.venv/bin/streamlit run app.py
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

# ---------- palette shadcn/Vercel (khớp deck slide) ----------
ACCENT = "#0070F3"
INK = "#09090B"
MUTED = "#71717A"
RED = "#DC2626"
GREEN = "#059669"
AMBER = "#D97706"
GRID = "#F0F0F2"

plt.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Inter", "Arial", "DejaVu Sans"],
    "font.size": 9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "axes.edgecolor": "#E4E4E7",
    "axes.labelcolor": MUTED,
    "axes.titlecolor": INK,
    "axes.titlesize": 10.5,
    "axes.titleweight": "bold",
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": INK,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.color": GRID,
    "grid.linewidth": 0.8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.spines.left": False,
})

BASE = Path(__file__).resolve().parent
CLEAN = BASE / "hotel_clean.csv"
MODEL = BASE / "best_model.pkl"
METRICS = BASE / "model_metrics.csv"
FI = BASE / "feature_importance.csv"
ROC = BASE / "roc_data.json"
ART = BASE / "model_artifacts"

MONTH_TO_NUM = {'January':1,'February':2,'March':3,'April':4,'May':5,'June':6,
                'July':7,'August':8,'September':9,'October':10,'November':11,'December':12}

NUMERIC_FEATURES = ['lead_time','arrival_month_num','arrival_date_day_of_month',
    'stays_in_weekend_nights','stays_in_week_nights','adults','children','babies',
    'is_repeated_guest','previous_cancellations','previous_bookings_not_canceled',
    'booking_changes','days_in_waiting_list','adr','required_car_parking_spaces',
    'total_of_special_requests','total_nights','expected_revenue','is_room_changed',
    'total_guests','has_children','has_special_requests','has_previous_cancellations',
    'cancel_history_ratio','adr_per_guest','weekend_ratio','has_agent','has_company']

CATEGORICAL_FEATURES = ['hotel','meal','country','market_segment','distribution_channel',
    'reserved_room_type','deposit_type','customer_type','arrival_quarter','arrival_season',
    'lead_time_group']

MODEL_INPUT_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES

def _season(m):
    return 'Xuân' if m in (3,4,5) else 'Hạ' if m in (6,7,8) else 'Thu' if m in (9,10,11) else 'Đông'
def _quarter(m):
    return f'Q{(m-1)//3+1}'
def _bucket_lt(x):
    return '0-7 ngày' if x<=7 else '8-30 ngày' if x<=30 else '31-90 ngày' if x<=90 else '91-180 ngày' if x<=180 else '>180 ngày'

def add_engineered_features(df):
    out = df.copy()
    for c in ['lead_time','arrival_date_day_of_month','stays_in_weekend_nights','stays_in_week_nights',
              'adults','children','babies','is_repeated_guest','previous_cancellations',
              'previous_bookings_not_canceled','booking_changes','days_in_waiting_list','adr',
              'required_car_parking_spaces','total_of_special_requests']:
        out[c] = pd.to_numeric(out[c], errors='coerce').fillna(0)
    out['country'] = out['country'].fillna('Unknown').astype(str)

    out['total_nights'] = out['stays_in_weekend_nights'] + out['stays_in_week_nights']
    out['expected_revenue'] = out['adr'] * out['total_nights']
    out['arrival_month_num'] = out['arrival_date_month'].map(MONTH_TO_NUM).fillna(7).astype(int)
    out['arrival_quarter'] = out['arrival_month_num'].map(_quarter)
    out['arrival_season'] = out['arrival_month_num'].map(_season)
    out['is_room_changed'] = (out['reserved_room_type'].astype(str) != out['assigned_room_type'].astype(str)).astype(int)
    out['total_guests'] = out['adults'] + out['children'] + out['babies']
    out['has_children'] = ((out['children'] + out['babies']) > 0).astype(int)
    out['has_special_requests'] = (out['total_of_special_requests'] > 0).astype(int)
    out['has_previous_cancellations'] = (out['previous_cancellations'] > 0).astype(int)
    tot = out['previous_cancellations'] + out['previous_bookings_not_canceled']
    out['cancel_history_ratio'] = np.where(tot > 0, out['previous_cancellations']/tot, 0.0)
    out['adr_per_guest'] = out['adr'] / np.maximum(out['total_guests'], 1)
    out['weekend_ratio'] = np.where(out['total_nights'] > 0, out['stays_in_weekend_nights']/out['total_nights'], 0.0)
    out['has_agent'] = (pd.to_numeric(out['agent'], errors='coerce').fillna(0) != 0).astype(int)
    out['has_company'] = (pd.to_numeric(out['company'], errors='coerce').fillna(0) != 0).astype(int)
    out['lead_time_group'] = out['lead_time'].map(_bucket_lt)
    return out

# ============================ LOAD ============================
st.set_page_config(page_title="Phân tích & Dự báo Huỷ Đặt phòng", page_icon="🏨", layout="wide")

# đồng bộ typography với deck slide (Inter, fallback Arial)
st.markdown("""
<style>
  html, body, [class*="css"], .stApp { font-family: 'Inter', 'Arial', sans-serif; }
  h1, h2, h3, .stSubheader { font-family: 'Inter', 'Arial', sans-serif !important;
                             letter-spacing: -0.02em; }
  h1 { font-weight: 700; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_df():
    return add_engineered_features(pd.read_csv(CLEAN))


def risk_color(p: float, th: float) -> str:
    """Xanh (thấp) → vàng (cận ngưỡng) → đỏ (từ ngưỡng cảnh báo trở lên)."""
    if p >= th:
        return RED
    if p >= th * 0.7:
        return AMBER
    return GREEN


@st.cache_resource
def load_bundle():
    return joblib.load(MODEL)


@st.cache_data
def load_artifacts():
    metrics = pd.read_csv(METRICS) if METRICS.exists() else pd.DataFrame()
    fi = pd.read_csv(FI) if FI.exists() else pd.DataFrame()
    roc = json.loads(ROC.read_text(encoding="utf-8")) if ROC.exists() else {}
    return metrics, fi, roc


if not MODEL.exists():
    st.error("Chưa có best_model.pkl. Hãy chạy notebook Hotel_Booking_Analysis.ipynb trước.")
    st.stop()

df = load_df()
bundle = load_bundle()
metrics, fi, roc = load_artifacts()
model = bundle["model"]
INPUT = bundle["input_features"]

st.title("🏨 Phân tích & Dự báo Huỷ Đặt phòng Khách sạn")
st.caption("Business Analytics & Machine Learning — Decision Support (Phần 7–8)")

# ============================ SIDEBAR ============================
st.sidebar.header("🎛️ Bộ lọc EDA")
hotels = ["Tất cả"] + sorted(df["hotel"].unique().tolist())
sel_hotel = st.sidebar.selectbox("Loại khách sạn", hotels)
seasons = ["Tất cả", "Xuân", "Hạ", "Thu", "Đông"]
sel_season = st.sidebar.selectbox("Mùa nhận phòng", seasons)
segments = ["Tất cả"] + sorted(df["market_segment"].unique().tolist())
sel_segment = st.sidebar.selectbox("Phân khúc thị trường", segments)

view = df.copy()
if sel_hotel != "Tất cả":
    view = view[view["hotel"] == sel_hotel]
if sel_season != "Tất cả":
    view = view[view["arrival_season"] == sel_season]
if sel_segment != "Tất cả":
    view = view[view["market_segment"] == sel_segment]

st.sidebar.markdown("---")
_info = f"**Mô hình:** {bundle['model_name']}"
if not metrics.empty:
    _b = metrics.iloc[0]
    _info += (f"\n\n**Test ROC-AUC:** {_b['Test ROC-AUC']}"
              f"\n\n**Test Recall:** {_b['Test Recall']}"
              f"\n\n**Test F1:** {_b['Test F1']}")
st.sidebar.info(_info)

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 KPI & EDA", "🤖 5 Mô hình & Feature", "🔮 Dự báo 1 đơn", "🧭 Chiến lược (Phần 7)"
])

# ============================ TAB 1 ============================
with tab1:
    total = len(view)
    rate = view["is_canceled"].mean() if total else 0
    lost = view.loc[view["is_canceled"] == 1, "expected_revenue"].sum()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Tổng lượt đặt", f"{total:,}")
    c2.metric("Tỷ lệ huỷ", f"{rate:.2%}")
    c3.metric("Doanh thu dự kiến", f"€{view['expected_revenue'].sum():,.0f}")
    c4.metric("Thất thoát do huỷ", f"€{lost:,.0f}")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Tỷ lệ huỷ theo hình thức cọc")
        d = view.groupby("deposit_type")["is_canceled"].mean().sort_values()
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.barh(d.index, d.values * 100, color=RED)
        ax.set_xlabel("Tỷ lệ huỷ (%)")
        st.pyplot(fig); plt.close(fig)
    with col2:
        st.subheader("Tỷ lệ huỷ theo phân khúc")
        d = view.groupby("market_segment")["is_canceled"].mean().sort_values()
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.barh(d.index, d.values * 100, color=ACCENT)
        ax.set_xlabel("Tỷ lệ huỷ (%)")
        st.pyplot(fig); plt.close(fig)

    st.subheader("Tỷ lệ huỷ theo nhóm thời gian đặt trước")
    order = ["0-7 ngày", "8-30 ngày", "31-90 ngày", "91-180 ngày", ">180 ngày"]
    d = view.groupby("lead_time_group")["is_canceled"].mean().reindex(order)
    fig, ax = plt.subplots(figsize=(9, 3))
    ax.bar(d.index, d.values * 100, color=ACCENT)
    ax.set_ylabel("Tỷ lệ huỷ (%)")
    st.pyplot(fig); plt.close(fig)

# ============================ TAB 2 ============================
with tab2:
    st.subheader("So sánh 5 mô hình (tập Test)")
    if not metrics.empty:
        st.dataframe(metrics, width='stretch', hide_index=True)
    if (ART / "roc_curves.png").exists():
        st.image(str(ART / "roc_curves.png"), caption="Đường cong ROC-AUC")
    if (ART / "confusion_matrices.png").exists():
        st.image(str(ART / "confusion_matrices.png"), caption="Confusion Matrix")
    st.subheader("Feature quan trọng nhất")
    if not fi.empty:
        st.dataframe(fi.head(15), width='stretch', hide_index=True)

# ============================ TAB 3 ============================
with tab3:
    st.subheader("🔮 Nhập 1 đơn đặt phòng để dự báo nguy cơ huỷ")
    opts = {c: sorted(df[c].dropna().astype(str).unique().tolist())
            for c in ["hotel", "meal", "country", "market_segment", "distribution_channel",
                      "reserved_room_type", "assigned_room_type", "deposit_type", "customer_type"]}
    with st.form("f"):
        a, b, c = st.columns(3)
        with a:
            hotel = st.selectbox("Khách sạn", opts["hotel"])
            month = st.selectbox("Tháng nhận phòng", sorted(MONTH_TO_NUM, key=MONTH_TO_NUM.get))
            lead_time = st.number_input("Số ngày đặt trước", 0, 800, 60)
            stays_wk = st.number_input("Đêm cuối tuần", 0, 30, 1)
            stays_wn = st.number_input("Đêm ngày thường", 0, 50, 2)
            adr = st.number_input("ADR (€/đêm)", 0.0, 2000.0, 110.0, 5.0)
            adults = st.number_input("Người lớn", 1, 10, 2)
        with b:
            children = st.number_input("Trẻ em", 0, 10, 0)
            babies = st.number_input("Em bé", 0, 5, 0)
            meal = st.selectbox("Bữa ăn", opts["meal"])
            country = st.selectbox("Quốc gia", opts["country"])
            market_segment = st.selectbox("Phân khúc", opts["market_segment"])
            distribution_channel = st.selectbox("Kênh", opts["distribution_channel"])
        with c:
            deposit_type = st.selectbox("Hình thức cọc", opts["deposit_type"])
            customer_type = st.selectbox("Loại khách", opts["customer_type"])
            reserved_room_type = st.selectbox("Phòng đặt", opts["reserved_room_type"])
            assigned_room_type = st.selectbox("Phòng xếp", opts["assigned_room_type"])
            spec_req = st.number_input("Yêu cầu đặc biệt", 0, 5, 0)
            prev_cancel = st.number_input("Số lần huỷ trước", 0, 30, 0)
            prev_ok = st.number_input("Số lần ở thành công", 0, 50, 0)
        threshold = st.slider("Ngưỡng cảnh báo", 0.2, 0.8, 0.5, 0.05)
        ok = st.form_submit_button("Dự báo", type="primary")
    if ok:
        raw = pd.DataFrame([{
            "hotel": hotel, "is_canceled": 0, "lead_time": lead_time,
            "arrival_date_year": 2017, "arrival_date_month": month, "arrival_date_week_number": 27,
            "arrival_date_day_of_month": 15, "stays_in_weekend_nights": stays_wk,
            "stays_in_week_nights": stays_wn, "adults": adults, "children": children, "babies": babies,
            "meal": meal, "country": country, "market_segment": market_segment,
            "distribution_channel": distribution_channel, "is_repeated_guest": 0,
            "previous_cancellations": prev_cancel, "previous_bookings_not_canceled": prev_ok,
            "reserved_room_type": reserved_room_type, "assigned_room_type": assigned_room_type,
            "booking_changes": 0, "deposit_type": deposit_type, "agent": 0, "company": 0,
            "days_in_waiting_list": 0, "customer_type": customer_type, "adr": adr,
            "required_car_parking_spaces": 0, "total_of_special_requests": spec_req,
        }])
        row = add_engineered_features(raw)
        prob = float(model.predict_proba(row[INPUT])[0, 1])
        st.metric("Xác suất huỷ", f"{prob:.1%}")
        bar = risk_color(prob, threshold)
        st.markdown(
            f"""
<div style="margin:.1rem 0 1rem;">
  <div style="height:10px;border-radius:99px;background:#F4F4F5;overflow:hidden;">
    <div style="height:100%;width:{min(max(prob,0),1)*100:.1f}%;border-radius:99px;background:{bar};transition:width .3s;"></div>
  </div>
  <div style="display:flex;justify-content:space-between;font-size:.72rem;color:#71717A;margin-top:.35rem;">
    <span>0%</span><span>Ngưỡng cảnh báo {threshold:.0%}</span><span>100%</span>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
        if prob >= threshold:
            st.error("⚠️ NGUY CƠ HUỶ CAO — nên yêu cầu cọc / xác nhận lại trước check-in.")
        else:
            st.success("✅ Rủi ro thấp.")
        if deposit_type == "No Deposit" and lead_time > 60:
            st.warning("Đặt trước > 60 ngày nhưng chưa cọc → nên áp dụng cọc 20–30%.")
        if spec_req == 0:
            st.info("Khách chưa có yêu cầu đặc biệt → chủ động hỏi nhu cầu giúp giảm huỷ.")

# ============================ TAB 4 ============================
with tab4:
    st.markdown("""
### Chiến lược giảm huỷ (Knowledge → Strategy)

**1. Chính sách cọc theo thời gian đặt trước**
- Đặt trước > 60 ngày & `No Deposit` → yêu cầu cọc 20–30%.
- Đặt trước > 120 ngày → cọc 50% hoặc thẻ đảm bảo.

**2. Overbooking thông minh**
- Dùng xác suất huỷ từ mô hình để tính hệ số overbooking an toàn (5–10%) vào mùa cao điểm.

**3. Tối ưu kênh & marketing**
- Ưu đãi khách đặt trực tiếp (`Direct`) vì tỷ lệ giữ phòng cao hơn `Online TA`/`Groups`.
- Khuyến khích nhập **yêu cầu đặc biệt** (nhóm này huỷ ít hơn rõ rệt).

**4. Cảnh báo sớm**
- Chạy mô hình lên danh sách đơn trước check-in 14 & 7 ngày; đơn rủi ro cao → CSKH gọi xác nhận.
""")

if __name__ == "__main__":
    pass
