# TỔNG HỢP ĐẶC TẢ CHI TIẾT 3 API CỦA THÀNH VIÊN M3 (ĐỐI CHIẾU SRS & API SPEC)

> **Mã số sinh viên:** `23120199`  
> **Vai trò trong nhóm:** Thành viên **M3**  
> **Nguồn đối chiếu chính thức:**  
> 1. `eshop-sut/api_specification.md` (Đặc tả kỹ thuật Endpoint)  
> 2. `eshop-sut/README.md` (System Requirements Specification — Đặc tả nghiệp vụ đúng & Bảo mật `SEC-01`..`SEC-07`)

---

## 1. Thông tin Môi trường & Tài khoản Mặc định của SUT
- **Base URL:** `http://localhost:3000` (hoặc `http://127.0.0.1:3000`)
- **Công nghệ Backend:** Node.js + Express + SQLite
- **Header bắt buộc của bài tập (Anti-Cheat):** `X-Student-Id: 23120199` (gửi kèm mọi request)
- **Tài khoản mẫu cần lưu ý (có sự khác biệt tài liệu cần kiểm chứng khi chạy server):**
  - Theo `README.md` (SRS):
    - Admin: `admin@eshop.com` / `Admin123!`
    - User test: `test@eshop.com` / `Test1234!`
  - Theo `setup_guide.md`:
    - Admin: `admin@eshop.com` / `admin123`

---

## 2. Chi tiết 3 API của M3 & Các Điểm Nhạy Cảm Cần Test

### API 1 (Pool A) — `FR-05`: Xem danh sách & Tìm kiếm sản phẩm
- **Endpoint:** `GET /api/products`
- **Query Parameters:** `?search=keyword` *(Tùy chọn — tìm kiếm sản phẩm theo tên)*
- **Xác thực:** Không yêu cầu Token (Public API)
- **Đặc tả nghiệp vụ & Ràng buộc liên quan (`FR-05`, `FR-15`):**
  - Khi không truyền `search`: Trả về danh sách tất cả sản phẩm hiện có.
  - Khi có `search=keyword`: Lọc và trả về các sản phẩm khớp theo tên sản phẩm (`name`).
  - Khi không có kết quả khớp: Phải trả về trạng thái hợp lệ (mảng rỗng `[]`), không văng lỗi server `500`.
  - Cấu trúc mỗi đối tượng sản phẩm liên kết từ `FR-15`: `id`, `name` (bắt buộc, tối đa 255 ký tự), `price` (số dương `> 0`), `description`, `imageUrl`, `category_id`.
- **Ràng buộc Bảo mật & Trạng thái cần xoáy sâu:**
  - `SEC-05`: Truy vấn tìm kiếm `search` bắt buộc dùng **Parameterized Query**, tuyệt đối không nối chuỗi SQL trực tiếp (cần test kỹ SQL Injection kiểu `' OR 1=1 --`, `UNION SELECT users...`).
  - `SEC-04`: Từ khóa hoặc dữ liệu sản phẩm chứa mã độc XSS không được gây thực thi/lỗi định dạng.
  - **State Transition:** Sản phẩm vừa thêm mới (`POST /api/products`), cập nhật (`PUT /api/products/:id`), hoặc xóa (`DELETE /api/products/:id`) phải phản ánh tức thời và chính xác trên kết quả `GET /api/products?search=...`.

---

### API 2 (Pool B) — `FR-08`: Đặt hàng / Thanh toán (Checkout)
- **Endpoint:** `POST /api/checkout`
- **Xác thực:** Bắt buộc Header `Authorization: Bearer <token>` (`FR-08`, `SEC-02`)
- **Request Body theo `api_specification.md`:**
  ```json
  {
    "total_amount": 200000,
    "shipping_address": "123 Le Loi, TP.HCM"
  }
  ```
- **Điểm mâu thuẫn / Bẫy nghiệp vụ cực kỳ quan trọng giữa `api_specification.md` và `README.md` (`FR-08`):**
  - Trong `api_specification.md`, body mẫu truyền `"total_amount": 200000`.
  - Tuy nhiên, trong **SRS (`README.md` - FR-08, dòng 105–108)** quy định rõ:
    1. *"Chỉ người dùng đã đăng nhập mới tiến hành thanh toán được."*
    2. *"Tổng tiền thanh toán được tính tự động từ giỏ hàng và không cho phép người dùng chỉnh sửa trực tiếp."*
    3. *"Backend phải tự tính lại tổng tiền; **không chấp nhận giá trị `total_amount` do client gửi lên**."*
    4. *"Sau thanh toán thành công, giỏ hàng được xóa."*
  - $\Rightarrow$ **Đây là trọng tâm kiểm thử bảo mật & logic nghiệp vụ (Price Tampering):** Nếu truyền `"total_amount": 1` hoặc `"total_amount": 0` hoặc `"total_amount": -50000` khi giỏ hàng đang có sản phẩm trị giá `200000` mà Backend lưu đơn hàng theo giá client gửi lên thì đó là **Bug nghiêm trọng vi phạm trực tiếp FR-08**!
- **Ràng buộc Trạng thái (`FR-07`, `FR-08`, `FR-09`, `FR-10`):**
  - Tiền điều kiện: Giỏ hàng (`POST /api/cart`) phải có ít nhất 1 sản phẩm hợp lệ; nếu giỏ hàng rỗng thì không được phép tạo đơn hàng.
  - Hậu điều kiện: Đơn hàng mới tạo phải ở trạng thái khởi đầu `pending` theo máy trạng thái `FR-10` (`pending` $\rightarrow$ `confirmed` $\rightarrow$ `shipping` $\rightarrow$ `delivered`, hoặc `canceled` khi ở `pending`/`confirmed`); đồng thời `GET /api/cart` sau khi checkout phải trống (`[]`).
  - Liên kết mã giảm giá (`FR-09`): Kiểm tra sự phối hợp với tiền sau giảm giá (`SAVE10`, `BIGBUY`, `VIP100`, `EXPIRED`).

---

### API 3 (Pool C) — `FR-17`: Quản lý Mã Giảm Giá dành cho Admin (Coupon CRUD)
- **Endpoints chính:**
  1. **Thêm mới mã giảm giá:** `POST /api/admin/coupons`
     - **Body (JSON):**
       ```json
       {
         "code": "TET2025",
         "type": "percent",
         "discount_value": 15,
         "min_order_amount": 200000,
         "expired_at": "2025-01-31",
         "max_uses_per_user": 1
       }
       ```
  2. **Xóa mã giảm giá:** `DELETE /api/admin/coupons/:id`
  3. *(Endpoint phụ trợ kiểm tra trạng thái)*: `GET /api/coupons` (Mục 5.2 - Lấy danh sách mã giảm giá dành cho Admin) & `POST /api/apply-coupon` (Mục 5.1 - Kiểm tra hiệu lực mã giảm giá).
- **Xác thực & Phân quyền (`FR-12`, `SEC-02`, `SEC-03`):**
  - Bắt buộc có `Authorization: Bearer <token>` hợp lệ (`SEC-02`).
  - Bắt buộc kiểm tra `role = 'admin'` bên trong Token, **không chỉ kiểm tra sự tồn tại của Token** (`SEC-03`, `FR-12`). Nếu tài khoản User thường (`test@eshop.com`) gọi `POST /api/admin/coupons` hoặc `DELETE /api/admin/coupons/:id` mà thành công thì vi phạm nghiêm trọng `FR-12` & `SEC-03`!
- **Ràng buộc miền giá trị đầu vào (`FR-17` & `FR-09`):**
  - `code`: Bắt buộc, không rỗng, phải là **duy nhất (unique)** trong hệ thống.
  - `type`: Bắt buộc, chỉ nhận `"percent"` hoặc `"fixed"`. (Nếu `"percent"`, giá trị hợp lý trong khoảng `(0, 100]`).
  - `discount_value`: Bắt buộc, phải là số **dương (`> 0`)**.
  - `expired_at`: Bắt buộc, định dạng ngày hợp lệ (`YYYY-MM-DD`), còn hạn sử dụng khi áp dụng (`C2`).
  - `min_order_amount`: Bắt buộc, phải **`>= 0`**.
  - `max_uses_per_user`: Bắt buộc, phải **`>= 1`** (số nguyên dương).
- **Mã giảm giá có sẵn trong Seed Data để đối chiếu (`README.md`):**
  - `SAVE10` (`percent`, `10%`, min `300,000`, hạn `2099-12-31`, max `1`)
  - `BIGBUY` (`fixed`, `50,000`, min `500,000`, hạn `2099-12-31`, max `1`)
  - `VIP100` (`fixed`, `100,000`, min `300,000`, hạn `2099-12-31`, max `2`)
  - `EXPIRED` (`percent`, `20%`, min `100,000`, hạn `2020-01-01`, max `1`)

---

## 3. Bảng Tham Chiếu Nhanh 7 Yêu Cầu Bảo Mật (`SEC-01` → `SEC-07`)
| Mã | Nội dung yêu cầu | Áp dụng trọng tâm vào API của M3 |
| :-: | :--- | :--- |
| **SEC-01** | Mật khẩu không được lưu plaintext | Kiểm tra không rò rỉ hash/plaintext password qua lỗi SQLi ở `FR-05` |
| **SEC-02** | API bảo mật phải yêu cầu JWT Token hợp lệ | `POST /api/checkout` (`FR-08`) và `POST/DELETE /api/admin/coupons` (`FR-17`) |
| **SEC-03** | API Admin phải kiểm tra `role = 'admin'` trong Token | User thường gọi `POST/DELETE /api/admin/coupons` (`FR-17`) phải bị chặn `403` |
| **SEC-04** | Dữ liệu user nhập phải escape an toàn (chống XSS) | Payload XSS trong `?search=`, `shipping_address`, `code` |
| **SEC-05** | Truy vấn CSDL phải dùng Parameterized Query (chống SQLi) | SQLi trong `?search=`, `shipping_address`, `code`, `:id` |
| **SEC-06** | Không cho phép client tự ý thay đổi quyền/trường nhạy cảm | Mass assignment / sửa `total_amount`, `user_id`, `status` ở `POST /api/checkout` |
| **SEC-07** | OTP đủ entropy, có thời hạn & vô hiệu hóa sau dùng | Tham chiếu chung trong hệ thống xác thực |
