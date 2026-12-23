# Logs Directory

Nơi lưu log runtime cục bộ của ứng dụng. Toàn bộ file log trong thư mục này đều bị `.gitignore` bỏ qua (chỉ giữ file `README.md` này).
Mọi log ghi ra phải qua `SecretRedactionFilter` ở tầng `monitoring/` trước khi lưu hoặc hiển thị trên Dashboard.
