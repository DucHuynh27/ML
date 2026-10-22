### [2026-09-03 08:44] - CẤU HÌNH THƯ VIỆN NIXOS
- **File changed**: /home/hinne/Documents/Code/Python/ML/Buoi2/flake.nix
- **Mô tả**: Thay thế `pip` bằng `numpy` trong danh sách `packages`.
- **Lý do**: Chuyển sang sử dụng thư viện Python từ Nixpkgs thay vì pip để tương thích với môi trường NixOS (tránh lỗi shared library).

### [2026-09-03 08:48] - CẬP NHẬT MAIN.PY
- **File changed**: /home/hinne/Documents/Code/Python/ML/Buoi2/main.py
- **Mô tả**: Hoàn thiện bài tập vector (cộng, trừ, nhân, chuyển vị).
- **Lý do**: Đáp ứng yêu cầu đề bài và bổ sung lệnh print để hiển thị kết quả.

### [2026-09-03 08:55] - CẬP NHẬT .ENVRC
- **File changed**: /home/hinne/Documents/Code/Python/ML/Buoi2/.envrc
- **Mô tả**: Xóa dòng `layout python`.
- **Lý do**: Tránh xung đột môi trường ảo với `venvShellHook` của Nix.
