#!/bin/bash
# Wrapper để chạy mô phỏng k-NN với đầy đủ dependencies từ Nix store

# Tự động tìm tất cả site-packages cần thiết
SITE_PACKAGES=$(find /nix/store -path "*/python3.14/site-packages" -not -path "*-env/*" 2>/dev/null | \
  grep -E "numpy|matplotlib|packaging|contourpy|cycler|kiwisolver|pyparsing|python-dateutil|six|fonttools|pillow" | \
  tr '\n' ':')

export PYTHONPATH="$SITE_PACKAGES"

echo "==================================================="
echo "  Mô phỏng thuật toán k-NN"
echo "==================================================="
echo "• 100 điểm dữ liệu, 3 nhãn (A, B, C)"
echo "• Nhấp vào biểu đồ để chọn điểm truy vấn"
echo "• Thanh trượt k = 1..15"
echo "• Nút [↺ Tạo mới] để tạo dữ liệu mới"
echo "==================================================="
echo ""

python3 knn_simulation.py
