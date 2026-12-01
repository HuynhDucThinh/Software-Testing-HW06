# Biên bản Kiểm duyệt Đặc tả OpenAPI 3.0 (`openapi_audit_notes.md`)

Thực hiện yêu cầu tại Mục 14 của đề bài (*"Optionally, the API specification converted to OpenAPI (.yaml / .json); if AI-generated, audit it as well"*), bảng dưới đây ghi nhận các điểm rà soát và hiệu chỉnh thủ công khi chuyển đổi từ `api_specification.md` sang `openapi/eshop_m3_openapi.yaml`:

| STT | Mục rà soát trong bản chuyển đổi OpenAPI | Phát hiện khi đối chiếu `api_specification.md` & `README.md` (SRS) | Quyết định Hiệu chỉnh Chuẩn hóa |
| :-: | :--- | :--- | :--- |
| 1 | Tham số lọc của `GET /api/products` | Bản nháp OpenAPI thường tự sinh thêm `?page=`, `?limit=`, `?category_id=`, trong khi Mục 3.1 `api_specification.md` chỉ định nghĩa duy nhất `?search=keyword`. | Xóa bỏ toàn bộ query parameter suy diễn; chỉ giữ đúng `search` (`required: false`) và `X-Student-Id`. |
| 2 | Trường `total_amount` trong `CheckoutRequest` | Mục 4.3 `api_specification.md` ghi `total_amount` trong JSON mẫu, nhưng `FR-08` trong SRS quy định Backend phải tự tính từ giỏ hàng và không tin dữ liệu client. | Đặt `required: [shipping_address]` (không bắt buộc `total_amount` phải do client quyết định) và bổ sung `description` cảnh báo rõ quy tắc `FR-08`. |
| 3 | Lược đồ phản hồi `POST /api/checkout` & `POST /api/admin/coupons` | Tài liệu `api_specification.md` bỏ trống không ghi cấu trúc JSON phản hồi của 2 API này. | Đối chiếu thực tế hệ thống (`{message, orderId}` và `{message, id}`) để khai báo chính xác `CheckoutResponse` và `200` schema thay vì để trống. |
| 4 | Giá trị mẫu `expired_at` của `CouponCreateRequest` | Tài liệu gốc ghi `"2025-01-31"` đã hết hạn tại thời điểm năm `2026`. | Cập nhật `example: "2027-01-31"` đảm bảo mẫu thử OpenAPI/Swagger UI chạy hợp lệ ngay lập tức. |
| 5 | Ràng buộc phân quyền trên `/api/admin/coupons` | Trong `OpenAPI`, khai báo `bearerAuth` đơn thuần không thể hiện rõ sự khác biệt giữa `role='user'` và `role='admin'`. | Bổ sung tường minh mã phản hồi `403 Forbidden` gắn với `FR-12` & `SEC-03` trên cả `POST` và `DELETE`. |
