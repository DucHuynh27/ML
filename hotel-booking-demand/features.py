"""Feature engineering dùng chung cho GUI (app.py) và script sinh lưới tương tác.

⚠️  BẢN CHUẨN — phải khớp 100% với cell 22 của Hotel_Booking_Analysis.ipynb.
    Notebook giữ bản sao riêng để còn chạy được trên Colab (chỉ upload 1 file),
    nên khi sửa feature ở đâu thì sửa cả hai chỗ.

Đã bỏ `is_room_changed` (rò rỉ dữ liệu: phòng chỉ được gán khi khách tới).
"""

MONTH_TO_NUM = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6,
                'July': 7, 'August': 8, 'September': 9, 'October': 10, 'November': 11, 'December': 12}

NUMERIC_FEATURES = ['lead_time', 'arrival_month_num', 'arrival_date_day_of_month',
    'stays_in_weekend_nights', 'stays_in_week_nights', 'adults', 'children', 'babies',
    'is_repeated_guest', 'previous_cancellations', 'previous_bookings_not_canceled',
    'booking_changes', 'days_in_waiting_list', 'adr', 'required_car_parking_spaces',
    'total_of_special_requests', 'total_nights', 'expected_revenue',
    'total_guests', 'has_children', 'has_special_requests', 'has_previous_cancellations',
    'cancel_history_ratio', 'adr_per_guest', 'weekend_ratio', 'has_agent', 'has_company']

CATEGORICAL_FEATURES = ['hotel', 'meal', 'country', 'market_segment', 'distribution_channel',
    'reserved_room_type', 'deposit_type', 'customer_type', 'arrival_quarter', 'arrival_season',
    'lead_time_group']

MODEL_INPUT_FEATURES = NUMERIC_FEATURES + CATEGORICAL_FEATURES


def _season(m):
    return 'Xuân' if m in (3, 4, 5) else 'Hạ' if m in (6, 7, 8) else 'Thu' if m in (9, 10, 11) else 'Đông'


def _quarter(m):
    return f'Q{(m - 1) // 3 + 1}'


def _bucket_lt(x):
    return '0-7 ngày' if x <= 7 else '8-30 ngày' if x <= 30 else '31-90 ngày' if x <= 90 else '91-180 ngày' if x <= 180 else '>180 ngày'


def add_engineered_features(df):
    import numpy as np
    import pandas as pd

    out = df.copy()
    for c in ['lead_time', 'arrival_date_day_of_month', 'stays_in_weekend_nights', 'stays_in_week_nights',
              'adults', 'children', 'babies', 'is_repeated_guest', 'previous_cancellations',
              'previous_bookings_not_canceled', 'booking_changes', 'days_in_waiting_list', 'adr',
              'required_car_parking_spaces', 'total_of_special_requests']:
        out[c] = pd.to_numeric(out[c], errors='coerce').fillna(0)
    out['country'] = out['country'].fillna('Unknown').astype(str)

    out['total_nights'] = out['stays_in_weekend_nights'] + out['stays_in_week_nights']
    out['expected_revenue'] = out['adr'] * out['total_nights']
    out['arrival_month_num'] = out['arrival_date_month'].map(MONTH_TO_NUM).fillna(7).astype(int)
    out['arrival_quarter'] = out['arrival_month_num'].map(_quarter)
    out['arrival_season'] = out['arrival_month_num'].map(_season)
    out['total_guests'] = out['adults'] + out['children'] + out['babies']
    out['has_children'] = ((out['children'] + out['babies']) > 0).astype(int)
    out['has_special_requests'] = (out['total_of_special_requests'] > 0).astype(int)
    out['has_previous_cancellations'] = (out['previous_cancellations'] > 0).astype(int)
    tot = out['previous_cancellations'] + out['previous_bookings_not_canceled']
    out['cancel_history_ratio'] = np.where(tot > 0, out['previous_cancellations'] / tot, 0.0)
    out['adr_per_guest'] = out['adr'] / np.maximum(out['total_guests'], 1)
    out['weekend_ratio'] = np.where(out['total_nights'] > 0, out['stays_in_weekend_nights'] / out['total_nights'], 0.0)
    out['has_agent'] = (pd.to_numeric(out['agent'], errors='coerce').fillna(0) != 0).astype(int)
    out['has_company'] = (pd.to_numeric(out['company'], errors='coerce').fillna(0) != 0).astype(int)
    out['lead_time_group'] = out['lead_time'].map(_bucket_lt)
    return out
