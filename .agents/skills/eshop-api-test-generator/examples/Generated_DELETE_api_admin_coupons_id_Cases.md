# Bộ Ca Kiểm thử Sinh Tự động - `DELETE /api/admin/coupons/:id` (6.4 Quản lý Mã Giảm Giá)

- **Sinh bởi:** `eshop-api-test-generator` (Agent Skill, bộ sinh dựa trên quy tắc, không gọi LLM)
- **Mã số sinh viên:** `23120199` (`X-Student-Id: 23120199`)
- **Mức phân quyền phát hiện từ đặc tả:** `ADMIN` (dạng endpoint: `pathid`)
- **Cột CSDL đối chiếu (`database.js`):** `id, code, type, discount_value, min_order_amount, expired_at, is_active, max_uses_per_user`
- **Số ca (request độc lập, không nhân bản):** **41 ca** (yêu cầu `>= 35`)

## Ràng buộc SRS liên quan (trích từ README.md của SUT)
- FR-09: Mã Giảm Giá (Coupon) (Loại `percent`: `discount_amount = total × discount_value / 100` | Loại `fixed`: `discount_amount = discount_value`)
- FR-12: Kiểm soát truy cập (Access Control) (Phân hệ Admin chỉ dành cho tài khoản có `role = 'admin'`. | **Tất cả** các API Admin (`/api/admin/*`) và các API có tính ảnh hưởng dữ liệu (`POST/PUT/DELETE /api/products`, `/api/categories`, `/api/coupons`) đều phải yêu cầu:)
- FR-17: Quản lý Mã Giảm Giá (Coupon CRUD) (Admin có thể Thêm / Xem / Xóa mã giảm giá. | Các trường bắt buộc: `code` (duy nhất), `type` (percent/fixed), `discount_value` (dương), `expired_at`, `min_order_amount` (>= 0), `max_uses_per_user` (>= 1).)

## Yêu cầu bảo mật áp dụng
- SEC-01: Mật khẩu **không** được lưu dưới dạng plaintext.
- SEC-02: Các API có tính bảo mật phải yêu cầu JWT Token hợp lệ.
- SEC-03: API Admin phải kiểm tra `role = 'admin'` trong Token, không chỉ kiểm tra sự tồn tại của Token.
- SEC-04: Mọi dữ liệu từ user nhập vào khi hiển thị trên UI phải được escape đúng cách, không dùng `innerHTML` trực tiếp.
- SEC-05: Truy vấn CSDL phải dùng Parameterized Query, không nối chuỗi trực tiếp.
- SEC-06: API cập nhật hồ sơ không được cho phép thay đổi trường `role` từ client.
- SEC-07: OTP đặt lại mật khẩu phải đủ entropy (tối thiểu 6 chữ số), có thời hạn và vô hiệu hóa sau khi dùng.

| Mã TC | Nhóm Kỹ thuật | Tên Ca Kiểm thử | Request | Tiền điều kiện | Expected Status | Kỳ vọng & Ghi chú Self-Audit |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-GEN-01** | EP (Not Found) | id không tồn tại (99999) | `DELETE {{baseUrl}}/api/admin/coupons/99999` | - | `404` | 404 Not Found, JSON rõ ràng *(Validated against Spec & Seed DB)* |
| **TC-GEN-02** | BVA/EP (id zero) | id không hợp lệ dạng zero | `DELETE {{baseUrl}}/api/admin/coupons/0` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-03** | BVA/EP (id negative) | id không hợp lệ dạng negative | `DELETE {{baseUrl}}/api/admin/coupons/-1` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-04** | BVA/EP (id non-numeric) | id không hợp lệ dạng non-numeric | `DELETE {{baseUrl}}/api/admin/coupons/abc` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-05** | BVA/EP (id decimal) | id không hợp lệ dạng decimal | `DELETE {{baseUrl}}/api/admin/coupons/1.5` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-06** | BVA/EP (id int32 overflow) | id không hợp lệ dạng int32 overflow | `DELETE {{baseUrl}}/api/admin/coupons/2147483648` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-07** | BVA/EP (id huge number) | id không hợp lệ dạng huge number | `DELETE {{baseUrl}}/api/admin/coupons/99999999999999999999` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-08** | BVA/EP (id whitespace) | id không hợp lệ dạng whitespace | `DELETE {{baseUrl}}/api/admin/coupons/%20` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-09** | BVA/EP (id hex literal) | id không hợp lệ dạng hex literal | `DELETE {{baseUrl}}/api/admin/coupons/0x10` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-10** | BVA/EP (id scientific) | id không hợp lệ dạng scientific | `DELETE {{baseUrl}}/api/admin/coupons/1e3` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-11** | BVA/EP (id NaN) | id không hợp lệ dạng NaN | `DELETE {{baseUrl}}/api/admin/coupons/NaN` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-12** | BVA/EP (id null literal) | id không hợp lệ dạng null literal | `DELETE {{baseUrl}}/api/admin/coupons/null` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-13** | BVA/EP (id boolean literal) | id không hợp lệ dạng boolean literal | `DELETE {{baseUrl}}/api/admin/coupons/true` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-14** | BVA/EP (id Unicode) | id không hợp lệ dạng Unicode | `DELETE {{baseUrl}}/api/admin/coupons/%E1%BB%91` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-15** | BVA/EP (id path traversal) | id không hợp lệ dạng path traversal | `DELETE {{baseUrl}}/api/admin/coupons/..%2F..%2Fetc%2Fpasswd` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-16** | BVA/EP (id very long) | id không hợp lệ dạng very long | `DELETE {{baseUrl}}/api/admin/coupons/99999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999999...` | - | `400/404/414` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-17** | BVA/EP (id space inside) | id không hợp lệ dạng space inside | `DELETE {{baseUrl}}/api/admin/coupons/1%202` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-18** | BVA/EP (id comma list) | id không hợp lệ dạng comma list | `DELETE {{baseUrl}}/api/admin/coupons/1%2C2` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-19** | BVA/EP (id semicolon) | id không hợp lệ dạng semicolon | `DELETE {{baseUrl}}/api/admin/coupons/1%3B` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-20** | BVA/EP (id negative zero) | id không hợp lệ dạng negative zero | `DELETE {{baseUrl}}/api/admin/coupons/-0` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-21** | BVA/EP (id double minus) | id không hợp lệ dạng double minus | `DELETE {{baseUrl}}/api/admin/coupons/--1` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-22** | BVA/EP (id quote) | id không hợp lệ dạng quote | `DELETE {{baseUrl}}/api/admin/coupons/%27` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-23** | BVA/EP (id backslash) | id không hợp lệ dạng backslash | `DELETE {{baseUrl}}/api/admin/coupons/%5C` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-24** | BVA/EP (id percent sign) | id không hợp lệ dạng percent sign | `DELETE {{baseUrl}}/api/admin/coupons/%25` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-25** | BVA/EP (id 4-byte UTF-8) | id không hợp lệ dạng 4-byte UTF-8 | `DELETE {{baseUrl}}/api/admin/coupons/%F0%9F%93%B1` | - | `400/404` | Từ chối 400/404, không 200 và không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-26** | State (S1 -> S3 Delete) | Xóa bản ghi đang tồn tại | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm | `200/204` | Xóa thành công, trả 200/204 *(Validated against Spec & Seed DB)* |
| **TC-GEN-27** | State (S3 -> S3 Double Delete) | Xóa lần hai bản ghi đã bị xóa | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm rồi xóa trước khi gọi API | `404` | Từ chối thao tác lặp: 404 Not Found *(Validated against Spec & Seed DB)* |
| **TC-GEN-28** | State (Unsupported Verb POST) | POST trên tài nguyên theo id | `POST {{baseUrl}}/api/admin/coupons/99999` | - | `404/405` | 404/405, không thay đổi dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-29** | State (Unsupported Verb PATCH) | PATCH trên tài nguyên theo id | `PATCH {{baseUrl}}/api/admin/coupons/99999` | - | `404/405` | 404/405, không thay đổi dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-30** | State (Unsupported Verb GET) | GET trên tài nguyên theo id | `GET {{baseUrl}}/api/admin/coupons/99999` | - | `404/405` | 404/405, không thay đổi dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-31** | State (CORS Preflight) | OPTIONS (CORS preflight) | `OPTIONS {{baseUrl}}/api/admin/coupons/99999` | - | `200/204` | Server trả preflight hợp lệ, không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-32** | Security (SEC-02 No Token) | Không gửi Authorization | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm | `401` | 401 Unauthorized theo SEC-02 *(Validated against Spec & Seed DB)* |
| **TC-GEN-33** | Security (SEC-02 Invalid JWT) | JWT sai chữ ký hoặc hỏng cấu trúc | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm | `401/403` | Middleware từ chối chữ ký không hợp lệ *(Validated against Spec & Seed DB)* |
| **TC-GEN-34** | Security (SEC-03 & FR-12 RBAC) | User thường (role='user') gọi API Admin | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm | `403` | Phải kiểm tra role === 'admin' và trả 403 Forbidden *(Validated against Spec & Seed DB)* |
| **TC-GEN-35** | Security (SEC-03 Forged Admin JWT) | JWT tự sửa thành role='admin' với chữ ký giả | `DELETE {{baseUrl}}/api/admin/coupons/{{genId}}` | Admin tạo coupon tạm | `401/403` | Từ chối token giả quyền quản trị *(Validated against Spec & Seed DB)* |
| **TC-GEN-36** | Security (sqli) | Parameterized query với dấu nháy đơn và biểu thức SQL | `DELETE {{baseUrl}}/api/admin/coupons/O%27Reilly` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-37** | Security (union) | Chống UNION SELECT dò bảng users (SEC-01, SEC-05) | `DELETE {{baseUrl}}/api/admin/coupons/zz%27%20UNION%20SELECT%201%2Cemail%2Cpassword%2C4%2C5%2C6%20FROM%20users%2D%2D` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-38** | Security (xss) | Phản hồi giữ application/json khi đầu vào chứa thẻ script (SEC-04) | `DELETE {{baseUrl}}/api/admin/coupons/%3Cscript%3Ealert%281%29%3C%2Fscript%3E` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-39** | Security (chars) | Chống rò rỉ stack trace khi đầu vào dị dạng | `DELETE {{baseUrl}}/api/admin/coupons/%27%22%5C%3B` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-40** | Security (large) | Chuỗi đầu vào 4096 ký tự không làm server treo | `DELETE {{baseUrl}}/api/admin/coupons/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-41** | Schema (Error Payload Shape) | Phản hồi lỗi là JSON nhất quán, không lộ thông tin | `DELETE {{baseUrl}}/api/admin/coupons/99999` | - | `401` | Cấu trúc lỗi chuẩn, không SQLITE *(Validated against Spec & Seed DB)* |
