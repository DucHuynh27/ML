"""
Phần 3 — Làm sạch dữ liệu. BẢN CHUẨN DÙNG CHUNG.

MÔ HÌNH BÀN GIAO: MỘT NGƯỜI XUẤT hotel_clean.csv, NHỮNG NGƯỜI KHÁC ĐỌC LẠI.
  - Bước 1: export_clean_data() -> sinh ra hotel_clean.csv (để bàn giao).
  - Bước 2: load_clean_data() -> chỉ ĐỌC file đã bàn giao (KHÔNG làm sạch lại).

Quy tắc làm sạch (đã chốt):
  - GIỮ trùng lặp (DROP_DUPLICATES = False) -> ~119.208 dòng, tỷ lệ hủy ~37,08%.
  - adr trong [0, 1000]; bỏ đơn 0 khách; bỏ reservation_status*.
"""

import os
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent

# Đổi qua biến môi trường nếu file nằm chỗ khác (không hardcode đường dẫn từng máy)
CLEAN_PATH = Path(os.environ.get("HOTEL_CLEAN", PROJECT_DIR / "hotel_clean.csv"))
RAW_PATH = Path(os.environ.get("HOTEL_RAW", PROJECT_DIR / "dataset" / "hotel_bookings.csv"))

LEAKAGE_COLUMNS = ["reservation_status", "reservation_status_date"]

DROP_DUPLICATES = False  # đã chốt: GIỮ trùng lặp
ADR_MAX = 1000

# "Dấu vân tay" của bản chuẩn — dùng để phát hiện file bị lệch
SAFE_SHAPE = (119208, 30)
SAFE_CANCEL_RATE = 0.3708


def clean_hotel_bookings(raw_df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Làm sạch dữ liệu thô theo đúng quy tắc đã chốt của cả nhóm."""
    df = raw_df.copy()
    stats = {"raw_rows": len(df)}

    # 1) Giá trị thiếu
    df["children"] = pd.to_numeric(df["children"], errors="coerce").fillna(0).astype(int)
    df["country"] = df["country"].fillna("Unknown").astype(str)
    df["agent"] = pd.to_numeric(df["agent"], errors="coerce").fillna(0).astype(int)
    df["company"] = pd.to_numeric(df["company"], errors="coerce").fillna(0).astype(int)

    # 2) Trùng lặp (đã chốt GIỮ)
    if DROP_DUPLICATES:
        before = len(df)
        df = df.drop_duplicates()
        stats["duplicates_removed"] = before - len(df)
    else:
        stats["duplicates_removed"] = 0

    # 3) Đơn vô lý: tổng khách = 0
    before = len(df)
    df = df[(df["adults"] + df["children"] + df["babies"]) > 0]
    stats["zero_guest_rows_removed"] = before - len(df)

    # 4) ADR bất thường
    before = len(df)
    df = df[(df["adr"] >= 0) & (df["adr"] <= ADR_MAX)]
    stats["adr_outliers_removed"] = before - len(df)

    # 5) Bỏ rò rỉ nhãn
    df = df.drop(columns=[c for c in LEAKAGE_COLUMNS if c in df.columns])

    df = df.reset_index(drop=True)
    stats["clean_rows"] = len(df)
    stats["cancel_rate"] = float(df["is_canceled"].mean())
    return df, stats


def _verify(df: pd.DataFrame, source: str) -> pd.DataFrame:
    """Cảnh báo nếu file không khớp bản chuẩn."""
    if df.shape != SAFE_SHAPE:
        print(f"[CẢNH BÁO] {source}: shape {df.shape} KHÔNG khớp bản chuẩn {SAFE_SHAPE}.")
    rate = float(df["is_canceled"].mean())
    if abs(rate - SAFE_CANCEL_RATE) > 0.002:
        print(f"[CẢNH BÁO] {source}: tỷ lệ hủy {rate:.2%} KHÔNG khớp bản chuẩn {SAFE_CANCEL_RATE:.2%}.")
    return df


def export_clean_data(out_path: Path = CLEAN_PATH):
    """NGƯỜI 1 dùng: đọc dữ liệu thô -> làm sạch -> ghi ra hotel_clean.csv để bàn giao."""
    raw_df = pd.read_csv(RAW_PATH)
    clean_df, stats = clean_hotel_bookings(raw_df)
    clean_df.to_csv(out_path, index=False)
    print("Đã xuất bản chuẩn:", out_path)
    print("  shape:", clean_df.shape, "| tỷ lệ hủy:", f"{clean_df['is_canceled'].mean():.2%}")
    return clean_df, stats


def load_clean_data(path: Path = CLEAN_PATH):
    """NGƯỜI 2/3 dùng: chỉ ĐỌC file đã bàn giao, không làm sạch lại."""
    if not path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file bàn giao: {path}\n"
            "File này do export_clean_data() sinh ra. Hãy tải hotel_clean.csv từ Drive chung,\n"
            "đặt vào thư mục project, hoặc trỏ biến môi trường HOTEL_CLEAN tới nó."
        )
    df = pd.read_csv(path)
    _verify(df, str(path))
    return df, f"Đọc dữ liệu sạch bàn giao: {path} ({len(df):,} dòng)"


def load_or_prepare_clean_data(preferred_path: Path | None = None):
    """Giữ để tương thích code cũ; thực chất là đọc file bàn giao."""
    return load_clean_data(Path(preferred_path) if preferred_path else CLEAN_PATH)


if __name__ == "__main__":
    df_clean, msg = load_or_prepare_clean_data()
    print(msg)
    print("Số cột:", df_clean.shape[1], "| Tỷ lệ hủy:", f"{df_clean['is_canceled'].mean():.2%}")
