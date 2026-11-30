"""Sinh lưới xác suất huỷ cho slide tương tác (components/RiskSimulator.vue).

Chạy từ thư mục hotel-booking-demand/ (cần best_model.pkl + app.py):
    ../.venv/bin/python slides/scripts/build_risk_grid.py

Kết quả: slides/data/risk_grid.js
  - leads: 0, 10, ..., 400 (số ngày đặt trước)
  - requests: 0..5 (yêu cầu đặc biệt)
  - deposits: No Deposit / Non Refund / Refundable
  - grid[deposit][requests][i_lead] = xác suất huỷ
Kịch bản cố định: City Hotel · Online TA · TA/TO · Transient · 2 người lớn · ADR 110€
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]        # hotel-booking-demand/
OUT = Path(__file__).resolve().parents[1] / "data" / "risk_grid.js"

# --- lấy lại hàm feature engineering từ app.py để bảo đảm giống GUI ---
src = (ROOT / "app.py").read_text(encoding="utf-8")
ns = {"pd": pd, "np": np}
exec(src[src.index("MONTH_TO_NUM"):src.index("# ============================ LOAD")], ns)
add_engineered_features = ns["add_engineered_features"]

bundle = joblib.load(ROOT / "best_model.pkl")
model, INPUT = bundle["model"], bundle["input_features"]

LEADS = list(range(0, 401, 10))
REQS = [0, 1, 2, 3, 4, 5]
DEPS = ["No Deposit", "Non Refund", "Refundable"]


def base_row(**kw):
    row = dict(
        hotel="City Hotel", is_canceled=0, lead_time=90, arrival_date_year=2017,
        arrival_date_month="July", arrival_date_week_number=27, arrival_date_day_of_month=15,
        stays_in_weekend_nights=1, stays_in_week_nights=2, adults=2, children=0, babies=0,
        meal="BB", country="ABW", market_segment="Online TA", distribution_channel="TA/TO",
        is_repeated_guest=0, previous_cancellations=0, previous_bookings_not_canceled=0,
        reserved_room_type="A", assigned_room_type="A", booking_changes=0,
        deposit_type="No Deposit", agent=0, company=0, days_in_waiting_list=0,
        customer_type="Transient", adr=110.0, required_car_parking_spaces=0,
        total_of_special_requests=0,
    )
    row.update(kw)
    return row


grid = {}
for dep in DEPS:
    rows = []
    for r in REQS:
        batch = pd.DataFrame([base_row(deposit_type=dep, lead_time=lt, total_of_special_requests=r)
                              for lt in LEADS])
        feat = add_engineered_features(batch)
        rows.append([round(float(p), 4) for p in model.predict_proba(feat[INPUT])[:, 1]])
    grid[dep] = rows

payload = {
    "meta": {"scenario": "City Hotel · Online TA · TA/TO · Transient · 2 người lớn · ADR 110€"},
    "leads": LEADS, "requests": REQS, "deposits": DEPS, "grid": grid,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    "// Sinh từ best_model.pkl (RandomForest) — lưới xác suất huỷ cho slide tương tác\n"
    "export default " + json.dumps(payload, ensure_ascii=False) + "\n",
    encoding="utf-8",
)
print(f"Đã ghi {OUT}  ({len(DEPS)} deposit × {len(REQS)} requests × {len(LEADS)} lead time)")
