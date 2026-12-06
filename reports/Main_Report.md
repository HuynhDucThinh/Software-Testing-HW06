# BÁO CÁO CHÍNH THỨC — KIỂM THỬ API ỨNG DỤNG AI (`HW06-AI`)

---

## 1. Thông tin Chung & Phạm vi Phân công

| Hạng mục | Nội dung chi tiết |
| :--- | :--- |
| **Mã bài tập** | `HW06-AI — API Testing` |
| **Mã số sinh viên (Student ID)** | `23120199` |
| **Vai trò trong nhóm (5 thành viên)** | Thành viên **M3** *(Không trùng bộ 3 API với M1, M2, M4, M5)* |
| **Header định danh bắt buộc** | `X-Student-Id: 23120199` *(Đính kèm tự động trên 100% HTTP Requests)* |
| **Hệ thống cần kiểm thử (SUT)** | EShop (`https://github.com/ttbhanh/eshop-sut`) — Triển khai tại `http://localhost:3000` |
| **GitHub Repository nộp bài** | `https://github.com/HuynhDucThinh/Software-Testing-HW06` |
| **Video Demo Agent Skill (`G9.5`)** | `https://www.youtube.com/watch?v=24RDTGK6VhY` |
| **Cấp độ Bloom-AI đạt được** | `G9.2 (Apply)`, `G9.3 (Analyse)`, `G9.4 (Collaborate)`, `G9.5 (Create)` |

### Bộ 3 API Thực hiện (Thành viên M3):
1. **API 1 — Pool A (`FR-05`):** `GET /api/products?search=` *(Xem danh sách & Tìm kiếm sản phẩm)*
2. **API 2 — Pool B (`FR-08`):** `POST /api/checkout` *(Thanh toán & Đặt hàng kết nối Giỏ hàng `FR-07`, Mã giảm giá `FR-09`, Máy trạng thái `FR-10`)*
3. **API 3 — Pool C (`FR-17`):** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id` *(Quản lý Mã giảm giá dành cho Admin — `FR-12`, `SEC-03`)*

---

## 2. Tổng hợp Kết quả Kiểm thử Toàn Dự án (Executive Summary)

| API | Endpoint chính | Sinh ban đầu | Audit: `VALID` | Audit: `INVALID` *(Đã sửa)* | Audit: `INCOMPLETE` *(Đã sửa)* | Mở rộng (`Extend`) | Tổng thực thi | `PASS` | `FAIL` *(Bắt Bug)* | Genuine Bugs |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1 (`FR-05`)** | `GET /api/products?search=` | 38 | 23 | 4 | 11 | 16 | **54** | 37 | 17 | **6** (`BUG-M3-01`..`05`, `17`) |
| **API 2 (`FR-08`)** | `POST /api/checkout` | 38 | 24 | 3 | 11 | 16 | **54** | 23 | 31 | **7** (`BUG-M3-06`..`11`, `18`) |
| **API 3 (`FR-17`)** | `POST/DELETE /api/admin/coupons` | 38 | 24 | 3 | 11 | 16 | **54** | 24 | 30 | **6** (`BUG-M3-12`..`16`, `19`) |
| **TỔNG CỘNG** | **3 APIs (Pool A, B, C)** | **114** | **71** | **10** | **33** | **48** | **162** | **84** | **78** | **19 Genuine Bugs** |

- **Thực thi bổ sung Data-Driven Runner:** `8/8` iterations đạt `PASS 100%` sử dụng file dữ liệu `postman/data_partitions.csv`.
- **Xác thực định danh Mục 11:** `357/357` HTTP requests thực thi trong `Main Suite` (`100%`) và `190/190` lời gọi `pm.sendRequest` đều mang `X-Student-Id: 23120199` và gọi vào `localhost`.
- **Độ tin cậy Script kiểm thử:** `0` lỗi cú pháp (`testScripts.failed = 0`, `prerequestScripts.failed = 0`) — toàn bộ `78` ca `FAIL` đều tương ứng trực tiếp với **19 lỗi phần mềm thực sự (`Genuine Bugs`)** của hệ thống EShop (tái hiện tự động qua `scripts/reproduce_bugs.py`).

---

## 3. Quy trình Chi tiết Từng API (Generate $\rightarrow$ Audit $\rightarrow$ Extend $\rightarrow$ Execute $\rightarrow$ Bugs)

### 3.1 API 1 — Pool A: Xem Danh sách & Tìm kiếm Sản phẩm (`FR-05: GET /api/products?search=`)
> *Tài liệu chi tiết 54 ca kiểm thử & Audit Log:* [`test-cases/API1_FR05_Test_Cases.md`](../test-cases/API1_FR05_Test_Cases.md)

1. **Dẫn dắt sinh kiểm thử theo 4 trụ cột kỹ thuật (38 ca: `TC-FR05-01` → `TC-FR05-38`):**
   - *Domain EP & BVA (`16 ca`):* Không truyền `search`, rỗng `len=0`, khoảng trắng, khớp chính xác, khớp từ đầu/giữa, hoa/thường, tiếng Việt `UTF-8`, không dấu, `Empty State`, ký tự URL đặc biệt, biên độ dài `1`, `255`, `256` và tham số lạ.
   - *State Transitions (`8 ca`):* Chu trình `S0 (Chưa tồn tại)` $\rightarrow$ `S1 (POST / Import)` $\rightarrow$ `S2/S3 (PUT đổi tên/giá)` $\rightarrow$ `Rollback FR-16` $\rightarrow$ `S4/S5 (Xóa Category / Product)`.
   - *Security (`8 ca`):* Dấu nháy đơn `'`, điều kiện `' OR '1'='1`, `UNION SELECT` dò bảng `users` (`SEC-01`, `SEC-05`), `DROP TABLE`, thẻ `<script>` (`SEC-04`), chống lộ `SQLITE_ERROR`, gửi kèm `Bearer` hỏng trên API công khai, chuỗi `4096` ký tự.
   - *JSON Schema Validation (`6 ca`):* Lược đồ `Draft-07` xác thực mảng gốc, kiểu dữ liệu 6 trường, biên `price > 0` & `1 <= name.length <= 255` (`FR-15`), mảng rỗng `[]` và `additionalProperties: false`.
2. **Kiểm duyệt thủ công — Human Audit (`23 VALID / 4 INVALID / 11 INCOMPLETE`):**
   - Bắt và sửa **4 ca `INVALID`**: AI tự đoán EShop bán quần áo nên tìm từ khóa `"Áo"` (`TC-09` — sinh viên tự phát hiện thêm ngoài danh sách gợi ý đầu của AI $\rightarrow$ đổi sang `"Bàn phím"` khớp `database.js`), tự suy diễn tìm kiếm bỏ dấu tiếng Việt (`TC-10`), áp nhầm giới hạn `255` ký tự của `POST` sang lỗi `400` cho `GET ?search=` (`TC-15`), và bịa tham số lọc `?category_id=1` không có trong Mục 3.1 (`TC-16`).
   - Chuẩn hóa **11 ca `INCOMPLETE`**: Thay toàn bộ placeholder bằng sản phẩm thật (`MacBook Pro M3`, `Samsung`, `Pro`, `iPhone 15 Pro Max`), xóa kỳ vọng nước đôi chốt đơn trị `200 OK` cho `TC-03, 30, 32` và bổ sung `Teardown DELETE` cho `TC-17, 22, 24`.
3. **Mở rộng 16 ca nâng cao (`TC-FR05-39` → `TC-FR05-54` — gồm 5 ca Đợt 3 chọn lọc trực tiếp từ rà soát mã nguồn `server.js`):**
   - Ký tự đại diện `%` & `_` của `SQL LIKE` (`TC-39, 45`), `HTTP Parameter Pollution` (`TC-40`), chữ HOA tiếng Việt `"BÀN PHÍM"` & bảng mã tổ hợp `Unicode NFD` trên SQLite (`TC-41, 46`), lan truyền `Stored XSS` (`TC-42`), bảo toàn dữ liệu xuyên suốt `Cart -> Checkout -> Cancel` (`TC-43`), `HTTP Verb Tampering` `POST/PUT/DELETE` trên `/api/products` (`TC-44, 50`), phạm vi cột `name` vs `description` (`TC-47`), cắt cụt chuỗi C tại `Null-Byte %00` (`TC-48`), đối chiếu kiểu số trường `price` giữa `?search=Samsung` và `/api/products/2` (`TC-49`), chặn import giá âm `price=-99000` & thiếu `RBAC` trên `/api/admin/import-products` (`TC-51, 52`), tham số hóa mệnh đề con `Subquery` (`TC-53`) và cắt khoảng trắng thừa đầu/cuối `?search=%20MacBook%20` (`TC-54`).
4. **Kết quả thực thi & Lỗi phát hiện (`37 PASS / 17 FAIL` $\rightarrow$ `6 Genuine Bugs`):**
   - Phát hiện **`BUG-M3-01` (Critical):** SQL Injection nối chuỗi làm lộ mật khẩu `plaintext` bảng `users`, đánh giá điều kiện phụ trên bảng `users` & cắt cụt câu SQL tại `%00` trả HTML `SQLITE_ERROR`.
   - Phát hiện **`BUG-M3-04` (High):** Import sản phẩm có dòng lỗi không rollback dòng hợp lệ trước đó và bỏ sót kiểm tra `price > 0` (`FR-16`).
   - **4 Bug bắt được nhờ nhóm ca Mở rộng:** **`BUG-M3-02`** (wildcard `%` và `_` không được escape), **`BUG-M3-03`** (`"BÀN PHÍM"`, `Unicode NFD` và `" MacBook "` trả `[]`), **`BUG-M3-05` (Critical)** (`POST/PUT/DELETE /api/products` & `POST /api/admin/import-products` thiếu xác thực / phân quyền Admin), và **`BUG-M3-17`** (`GET /api/products/:id` ép `price` thành `string` cho sản phẩm ID chẵn!).

---

### 3.2 API 2 — Pool B: Thanh toán & Đặt hàng (`FR-08: POST /api/checkout`)
> *Tài liệu chi tiết 54 ca kiểm thử & Audit Log:* [`test-cases/API2_FR08_Test_Cases.md`](../test-cases/API2_FR08_Test_Cases.md)

1. **Dẫn dắt sinh kiểm thử theo 4 trụ cột kỹ thuật (38 ca: `TC-FR08-01` → `TC-FR08-38`):**
   - *Domain EP & BVA (`16 ca`):* Phân vùng giỏ hàng 1 món, nhiều món, giỏ trống; `shipping_address` hợp lệ, rỗng, khoảng trắng, `null`, sai kiểu mảng, biên `255`/`1000` ký tự; `total_amount` khớp giỏ, bỏ trống, `0`, âm `-500000`, body `{}`.
   - *State Transitions (`8 ca`):* Xóa giỏ hàng sau `Checkout`, chặn `Double Checkout` liên tiếp, gộp số lượng giỏ hàng (`FR-07`), khởi tạo đơn `"pending"` và kiểm chứng máy trạng thái `FR-10` (`pending -> confirmed -> shipping -> delivered`, chặn hủy khi `shipping`, chặn chuyển tiếp từ `canceled`).
   - *Security (`8 ca`):* Chặn thiếu `JWT` / `JWT` giả (`SEC-02`), chống `Price Tampering` truyền `total_amount = 1` khi mua MacBook `45.000.000₫` (`FR-08`), chống `IDOR` chèn `user_id = 1`, chống `Mass Assignment` ép `status = "delivered"`, `SEC-05` SQLi & `SEC-04` XSS trên địa chỉ.
   - *JSON Schema Validation (`6 ca`):* Xác thực `Checkout Response Schema`, `Order Entity Schema` 6 cột, kiểu tiền tệ nguyên dương và mảng giỏ rỗng sau thanh toán.
2. **Kiểm duyệt thủ công — Human Audit (`24 VALID / 3 INVALID / 11 INCOMPLETE`):**
   - Bắt và sửa **3 ca `INVALID`**: Áp nhầm giới hạn `255` ký tự tên sản phẩm sang địa chỉ giao hàng `TEXT` (`TC-10`), bịa đặt trường `coupon_code` (`TC-15`) và `payment_method` (`TC-16`) không tồn tại trong Mục 4.3 `api_specification.md`.
   - Chuẩn hóa **11 ca `INCOMPLETE`**: Điền `id=4, 5` chuẩn xác, bổ sung kiểm tra không sinh đơn rác khi lỗi `400`, xóa bỏ toàn bộ kỳ vọng nước đôi `"200 OK hoặc 400"` để chốt đơn trị theo `FR-08` (`TC-12, 13, 28, 32`) và mở rộng `anyOf` (`orderId`/`id`) cho `TC-33`.
3. **Mở rộng 16 ca nâng cao (`TC-FR08-39` → `TC-FR08-54` — gồm 5 ca Đợt 3 chọn lọc trực tiếp từ rà soát mã nguồn `server.js`):**
   - Thao túng giá gián tiếp qua giỏ (`TC-39`), gửi đồng thời 2 lệnh `Checkout` chống nhân đôi đơn (`TC-40`), thanh toán sản phẩm đã xóa hoặc sản phẩm ma `id=999999` (`TC-41, 53`), cô lập đa người dùng, `Order IDOR` & chặn User thường gọi `GET /api/admin/orders` (`TC-42, 51`), cấn trừ bằng `quantity = -1` (`TC-43`), đối chiếu doanh thu `delivered` (`TC-44`), truyền chuỗi chữ `"bon_trieu_dong"`, `Boolean true` và số thực `4000000.75` vào `total_amount` (`TC-45, 52`), giỏ hàng `quantity = 0` (`TC-46`), dùng `Stale JWT` của User đã xóa & ngưỡng khóa tài khoản `FR-02` sau 2 lần sai mật khẩu (`TC-47, 54`), `Malformed JSON` (`TC-48`), tính bất biến giá đơn lịch sử (`TC-49`) và chặn khách tự duyệt đơn qua `PUT /api/admin/orders/:id/status` (`TC-50`).
4. **Kết quả thực thi & Lỗi phát hiện (`23 PASS / 31 FAIL` $\rightarrow$ `7 Genuine Bugs`):**
   - **`BUG-M3-06` (Critical):** Server lưu mù quáng `req.body.total_amount` (`null`, `0`, `-500000`, `1₫`, giá giả `1.000₫`, số lượng âm `-1`, chuỗi chữ `"bon_trieu_dong"`, số thực `4000000.75` và ép `true` thành `1₫`).
   - **`BUG-M3-07` (High):** Cho đặt hàng khi giỏ trống hoặc `quantity = 0`, không xóa giỏ sau `Checkout` và cho mua cả sản phẩm đã xóa lẫn sản phẩm ma `id=999999`.
   - **`BUG-M3-08` & `BUG-M3-09` (Medium):** Không validate `shipping_address` và không cộng dồn `quantity` khi thêm trùng sản phẩm vào giỏ.
   - **`BUG-M3-10` (High):** Cho phép User tự hủy đơn đang `shipping`, Admin chuyển ngược `canceled -> delivered`, và khách hàng tự gọi `/api/admin/orders/:id/status` để tự duyệt đơn (`FR-10`, `FR-12`).
   - **`BUG-M3-11` (Critical — `TC-FR08-42, 51`):** `GET /api/orders/:id` không có xác thực JWT/chủ sở hữu và `GET /api/admin/orders` thiếu kiểm tra `role='admin'`, lộ toàn bộ đơn hàng hệ thống!
   - **`BUG-M3-18` (High — `TC-FR08-47, 54`):** Tài khoản vừa bị Admin xóa vẫn dùng lại được `JWT` cũ tạo đơn mồ côi, đồng thời bộ đếm `login_attempts + 2` làm khóa oan tài khoản ngay sau 2 lần sai thay vì `>= 3` lần theo `FR-02`!

---

### 3.3 API 3 — Pool C: Quản lý Mã Giảm Giá của Admin (`FR-17: POST/DELETE /api/admin/coupons`)
> *Tài liệu chi tiết 54 ca kiểm thử & Audit Log:* [`test-cases/API3_FR17_Test_Cases.md`](../test-cases/API3_FR17_Test_Cases.md)

1. **Dẫn dắt sinh kiểm thử theo 4 trụ cột kỹ thuật (38 ca: `TC-FR17-01` → `TC-FR17-38`):**
   - *Domain EP & BVA (`17 ca`):* Kiểm thử đơn lỗi (*Single-Fault*) trên đủ 6 trường `code`, `type`, `discount_value` (`0, -20, 1, 100, 101`), `min_order_amount` (`0, -1`), `expired_at`, `max_uses_per_user` (`0`) và `:id` của `DELETE` (`tồn tại, 99999, abc`).
   - *State Transitions (`7 ca`):* Vòng đời `Tạo mới -> Hiển thị GET /api/coupons -> Áp dụng FR-09 (biên C3, trần lượt dùng C5) -> Xóa DELETE -> Mất hiệu lực C1 -> Xóa lặp lần 2 -> Tạo lại cùng code`.
   - *Security (`8 ca`):* Chặn thiếu Token (`401`), kiểm tra trọng tâm **`RBAC SEC-03 & FR-12`** khi dùng `userToken` (`role='user'`) gọi `POST/DELETE /api/admin/coupons` và `GET /api/coupons` (`403 Forbidden`), chống giả mạo JWT `role="admin"`, chống `SQLi` xóa bảng qua `:id` và `XSS` trên `code`.
   - *JSON Schema Validation (`6 ca`):* Xác thực Schema 8 cột bảng `coupons`, Schema `apply-coupon` và chống lộ `SQLITE_CONSTRAINT`.
2. **Kiểm duyệt thủ công — Human Audit (`24 VALID / 3 INVALID / 11 INCOMPLETE`):**
   - Bắt và sửa **3 ca `INVALID`**: AI chép nguyên ngày `"2025-01-31"` từ tài liệu cũ đã quá hạn so với năm thực thi `2026` (`TC-01`), tự suy diễn có `PUT /api/admin/coupons/:id` từ chữ "CRUD" (`TC-14`), và dùng chung mã `max_uses=1` gây xung đột trạng thái giữa `TC-19` & `TC-20`.
   - Chuẩn hóa **11 ca `INCOMPLETE`**: Điền tường minh đủ 6 trường cho các ca đơn lỗi, xóa kỳ vọng nước đôi ở `TC-32` và bổ sung `Teardown DELETE` chống kẹt khóa `UNIQUE` khi chạy lặp.
3. **Mở rộng 16 ca nâng cao (`TC-FR17-39` → `TC-FR17-54` — gồm 5 ca Đợt 3 chọn lọc trực tiếp từ rà soát mã nguồn `server.js`):**
   - Mâu thuẫn chéo `fixed discount > min_order` gây âm tiền (`TC-39`), xóa mã đã có lịch sử `coupon_usage` (`TC-40`), lách `UNIQUE` bằng `"save10"` (`TC-41`), bỏ qua `JWT (C4)` & sửa `body.user_id` lách trần `max_uses (C5)` (`TC-42`), biên ngày hết hạn hôm qua/hôm nay (`TC-43`), truyền số thực `1.5` (`TC-44`), gửi thiếu 4 trường bắt buộc (`TC-45`), ngày lịch phi thực tế `"2027-02-30"` (`TC-46`), chống `Mass Assignment` `is_active: 0` & kiểm tra mã không hoạt động `C1` (`TC-47, 53`), biên `:id <= 0` khi xóa (`TC-48`), chèn `coupon_usage` mồ côi hoặc `null`/chuỗi (`TC-49, 54`), bẫy `max_uses_per_user = -5` (`-5 || 1 = -5` — `TC-50`), chuỗi leo thang đặc quyền `PUT /api/users/me` `role="admin"` chiếm quyền quản trị coupon (`TC-51`), và `type: "PERCENT"` viết HOA làm sai công thức tính tiền (`TC-52`).
4. **Kết quả thực thi & Lỗi phát hiện (`24 PASS / 30 FAIL` $\rightarrow$ `6 Genuine Bugs`):**
   - **`BUG-M3-12` (Critical):** Cả `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` và `GET /api/coupons` đều bỏ quên kiểm tra `role === 'admin'`, đồng thời `PUT /api/users/me` cho phép tự nâng `role='admin'` (`SEC-06`)!
   - **`BUG-M3-13` (Medium) & `BUG-M3-14` (Low):** Không validate đầu vào coupon (nhận thiếu trường, ngày `"2027-02-30"`, `"save10"`, số thực `1.5`, `max_uses=-5`, `type="PERCENT"`), lộ `500 SQLITE_CONSTRAINT`, và `DELETE` luôn trả `200 OK` giả tạo cho ID không tồn tại / âm.
   - **`BUG-M3-15` (High):** Sai công thức phần trăm `total * (1 - discount_value)` biến giảm 20% trên đơn `500k` thành thu `10.000.000₫`; sai dấu `>` ở biên `min_order_amount`; và trả hóa đơn âm `-350.000₫` với mã `fixed`!
   - **`BUG-M3-16` (Critical — `TC-FR17-42`):** `POST /api/apply-coupon` không kiểm tra JWT (`C4`) và tin `body.user_id` cho phép lách trần lượt dùng `C5` vô hạn lần!
   - **`BUG-M3-19` (Medium — `TC-FR17-49, 54`):** `POST /api/coupon-usage` không kiểm tra khóa ngoại lẫn kiểu dữ liệu, cho phép chèn bản ghi mồ côi với `coupon_id = 999999`, `null` và `"invalid_id"`!

---

## 4. Danh sách Tính năng Postman & Newman Sử dụng (Phân định Rõ CLI/Code vs. GUI)

### 4.1 Nhóm A — 11 Tính năng Đã Triển khai & Kiểm chứng Thực tế trong Codebase / Newman CLI
1. **Structured Collection v2.1 & Modular Folder Hierarchy (`EShop_M3_Collection.json`):** Tổ chức phân tầng gồm `00_Setup_Authentication` và 3 thư mục `01_PoolA_FR05`, `02_PoolB_FR08`, `03_PoolC_FR17` (tổng 165 items = 3 Setup + 162 Test Cases).
2. **Multi-Environment Management (`local` & `ci`):** Tách biệt cấu hình chạy máy cá nhân (`http://localhost:3000`) và GitHub Actions (`http://127.0.0.1:3000`) kèm kiểu biến `secret` cho thông tin đăng nhập.
3. **Collection-Level Pre-request Script (Anti-Cheat Header Injection):** Tự động gắn `X-Student-Id: 23120199` và ghi log `[X-Student-Id: 23120199]` ra Console cho 100% HTTP requests.
4. **Collection-Level Post-response Guard:** Tự động kiểm tra sự hiện diện của header `X-Student-Id: 23120199` trên mọi ca kiểm thử.
5. **Dynamic Environment & Multi-User Token Chaining (`pm.environment`):** Tự động đăng nhập trích xuất `adminToken`, `userToken` (User A) và đăng ký/đăng nhập `userTokenB` (User B) phục vụ kiểm thử phân quyền `RBAC` và `IDOR` chéo tài khoản.
6. **Pre-request & Post-response `pm.sendRequest()` Orchestration:** Thiết lập dữ liệu tiền điều kiện phức tạp (tạo sản phẩm tạm, thêm giỏ hàng, chuyển trạng thái đơn, ghi nhận `coupon_usage`) và đọc ngược CSDL để đối chiếu hậu điều kiện.
7. **Asynchronous Callback Safety (`pm.test(..., function (done))`):** Toàn bộ các kiểm định bất đồng bộ bên trong `pm.sendRequest` đều sử dụng callback `done` kèm `try/catch { done(e) }`, loại bỏ hoàn toàn rủi ro nuốt lỗi bất đồng bộ trên Newman.
8. **Automated Self-Cleaning `Teardown DELETE`:** Tự động dọn dẹp dữ liệu tạm trên các bảng có ràng buộc `UNIQUE` (`coupons.code`, `products`) giúp bộ test chạy lặp nhiều lần liên tiếp không bị ô nhiễm trạng thái.
9. **Automated `Ajv` JSON Schema Validation (`pm.response.to.have.jsonSchema`):** Xác thực lược đồ `Draft-07` nghiêm ngặt cho `Product`, `Order`, `Coupon`, mảng rỗng và cấu trúc phản hồi lỗi.
10. **Data-Driven Collection Runner (`data_partitions.csv`):** Tách dữ liệu phân vùng ra file CSV độc lập chạy tự động 8 vòng lặp trên `EShop_M3_DataDriven_Collection.json` (`pm.iterationData.get(...)`).
11. **Newman CLI, `htmlextra` Logs (`--reporter-htmlextra-logs`) & Automated Header Verification:** Xuất báo cáo HTML trực quan lưu kèm nhật ký Console (`postman/newman-report.html`, `postman/newman-datadriven-report.html`), kết hợp script kiểm toán tự động [`postman/header_verification_evidence.md`](../postman/header_verification_evidence.md) xác nhận `357/357` request thực tế mang `X-Student-Id: 23120199`.

### 4.2 Nhóm B — Tính năng Giao diện Postman Desktop GUI & Cloud (Đã Thực hiện & Chụp Ảnh Minh chứng)
1. **Postman Workspace & Postman Console Screenshot *(Mục 6 & Mục 11)*:** Thực thi trên `http://localhost:3000` trong `Đức Thịnh Huỳnh's Workspace` và đối chiếu chéo 4 nguồn bằng chứng gắn `X-Student-Id: 23120199`: (i) Collection-level Pre-request Script trong [`EShop_M3_Collection.json`](../postman/EShop_M3_Collection.json), (ii) `150` dòng log `[X-Student-Id: 23120199]` lưu trực tiếp trong [`newman-report.html`](../postman/newman-report.html), (iii) ảnh chụp **Postman Console** ([`postman_console_student_id.png`](../postman/evidence_screenshots/postman_console_student_id.png)), và (iv) kết quả kiểm định header trên toàn bộ các dòng chạy Runner.
2. **Postman Collection Runner GUI (`150/150` requests — `300 tests: 236 Passed, 64 Failed, 0 Errors`):** Thực thi trọn bộ `HW06_EShop_API_Testing_M3_23120199` với môi trường `EShop_Local_23120199` trực tiếp trên Collection Runner của Postman Desktop, khớp 100% số liệu với Newman CLI ([`postman_collection_runner.png`](../postman/evidence_screenshots/postman_collection_runner.png)).
3. **Postman Mock Server (`EShop_M3_Mock_23120199`):** Triển khai từ bộ ví dụ phản hồi chuẩn của 3 API M3 ([`EShop_M3_MockMonitor_Collection.json`](../postman/EShop_M3_MockMonitor_Collection.json)) lên endpoint `https://9e822cb5-7185-47bf-9ece-e22e53fa6466.mock.pstmn.io`, kiểm chứng hợp đồng dữ liệu mẫu đạt `200 OK` và `Test Results 2/2` ([`postman_mock_server.png`](../postman/evidence_screenshots/postman_mock_server.png)).
4. **Postman Cloud Monitor (`HW06_EShop_M3_Mock_Monitor_23120199 — Healthy`):** Do Postman Monitor chạy từ đám mây không kết nối trực tiếp vào `localhost:3000`, Monitor được cấu hình giám sát định kỳ trên môi trường `EShop_M3_Mock_23120199` đạt trạng thái **`Healthy` (`0 failed tests, 0 errors, 3 total requests, 6/6 assertions passed` kèm `X-Student-Id: 23120199`)** ([`postman_monitor_healthy.png`](../postman/evidence_screenshots/postman_monitor_healthy.png)), kết hợp song song với giám sát hồi quy trên SUT thật qua **GitHub Actions CI/CD** (`.github/workflows/api-tests.yml`).

![Minh chứng Postman Desktop Console hiển thị Request Header X-Student-Id: 23120199](../postman/evidence_screenshots/postman_console_student_id.png)

![Minh chứng chạy trọn bộ 150 requests (300 assertions: 236 Passed, 64 Failed, 0 Errors) trên Postman Desktop Collection Runner](../postman/evidence_screenshots/postman_collection_runner.png)

![Minh chứng triển khai và gọi kiểm thử Postman Mock Server (EShop_M3_Mock_23120199)](../postman/evidence_screenshots/postman_mock_server.png)

![Minh chứng chạy Postman Cloud Monitor đạt trạng thái Healthy (6/6 tests passed)](../postman/evidence_screenshots/postman_monitor_healthy.png)

---

## 5. Tích hợp CI/CD GitHub Actions & Thiết kế Agent Skill (`G9.5`)

### 5.1 Tích hợp CI/CD với 2 Commit Mẫu (Chi tiết tại [`reports/CICD_Report.md`](./CICD_Report.md))
- File cấu hình [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml) tự động dựng server `eshop-sut` trên `http://127.0.0.1:3000`, chạy Newman kèm `X-Student-Id: 23120199` và xuất HTML Artifact:
  - **Commit mẫu #1 (`b34986f` — [Run `46603572347`](https://github.com/HuynhDucThinh/Software-Testing-HW06/actions/runs/46603572347) — 1 Test Case Failing):** Giữ cổng kiểm tra bảo mật `TC-FR17-27` kích hoạt trên CI $\rightarrow$ Pipeline bắt trúng lỗi thiếu kiểm tra quyền Admin (`1 assertion failed`, exit code `1`).
  - **Commit mẫu #2 (`66f3e7c` — [Run `46603650297`](https://github.com/HuynhDucThinh/Software-Testing-HW06/actions/runs/46603650297) — All Regression Test Cases Passing):** Cách ly (*quarantine*) các ca đang bắt lỗi mở của SUT sang Issue Tracker (`KNOWN_SUT_BUG_TCS` trong `scripts/build_ci_collection.py`) $\rightarrow$ Toàn bộ **`79/132` ca hồi quy (`164 assertions`) + `8/8` lượt Data-Driven CSV** tại thời điểm commit `66f3e7c` chạy đạt **100% (`0 failed`)**; trên phiên bản hoàn thiện hiện tại của nhánh `main`, cổng CI chạy **`84/162` ca hồi quy (`174 assertions`) + `8/8` lượt Data-Driven** đạt **100% Passed**, còn **`78/162` ca bắt 19 lỗi mở** được giữ nguyên trong `EShop_M3_Collection.json` và theo dõi trên GitHub Issues `#1..#19`.

![Minh chứng 19 GitHub Issues đã đăng tải](../postman/evidence_screenshots/github_issues_list.png)

![Minh chứng lịch sử chạy CI/CD trên GitHub Actions](../postman/evidence_screenshots/cicd_actions_overview.png)

### 5.2 Thiết kế & Hiện thực Agent Skill (`G9.5 — Create`)
- Đóng gói chuẩn tự động nhận diện tại [`.agents/skills/eshop-api-test-generator/`](../.agents/skills/eshop-api-test-generator/):
  - **Video Demo thực thi trực tiếp Agent Skill (YouTube):** [https://www.youtube.com/watch?v=24RDTGK6VhY](https://www.youtube.com/watch?v=24RDTGK6VhY)
  - Sơ đồ kiến trúc 5 giai đoạn ([`generator_architecture.png`](../.agents/skills/eshop-api-test-generator/references/generator_architecture.png)) & Mã giả chi tiết: [`references/design_and_pseudocode.md`](../.agents/skills/eshop-api-test-generator/references/design_and_pseudocode.md).
  - Bộ sinh tự động chạy thực tế: [`scripts/generator.py`](../.agents/skills/eshop-api-test-generator/scripts/generator.py) tích hợp cổng **`Self-Audit & Anti-Hallucination Gate`** (tự động sửa ngày quá hạn theo đồng hồ hệ thống, neo từ khóa vào `database.js` thật, chuyển tham số lạ sang kiểm thử chịu lỗi và tự chèn `Teardown DELETE`), đã kiểm chứng sinh mẫu tại [`examples/`](../.agents/skills/eshop-api-test-generator/examples/).

![Sơ đồ Kiến trúc Bộ sinh Kiểm thử API Tự động — EShop Agent Skill (G9.5)](../.agents/skills/eshop-api-test-generator/references/generator_architecture.png)

---

## 6. Phụ lục Bắt buộc — Phê bình AI (AI Critique) & Khai báo Kiểm toán AI (AI Audit Summary)

### 6.1 Khai báo Bắt buộc Theo Mục 9 Đề bài (Mandatory Declaration)
> "I use AI tools for the following tasks:"

- **Công cụ AI & Môi trường thực thi sử dụng:**
  1. **Google Antigravity (Gemini & Claude):** Hỗ trợ đọc hiểu đề bài, lập kế hoạch kiểm thử cho thành viên M3, dẫn dắt sinh ca kiểm thử từng bước theo 4 kỹ thuật (`EP/BVA`, `State Transitions`, `Security SEC-01..07`, `JSON Schema Validation`), hỗ trợ rà soát đặc tả và đề xuất các ca mở rộng để sinh viên kiểm duyệt phê duyệt, xây dựng và hiệu chỉnh Postman Collection v2.1 / CI workflow / mã giả & mã nguồn Agent Skill `generator.py`, chuẩn bị mẫu Mock Server & Monitor, và tự động trích xuất nhật ký tương tác.
  2. **Postman Desktop + Newman CLI (`v6.2.3`, `newman-reporter-htmlextra`):** Thực thi trực tiếp Console, Collection Runner, Mock Server, Cloud Monitor trên Workspace cá nhân và chạy kiểm thử API trên `http://localhost:3000` kèm `X-Student-Id: 23120199`.
  3. **GitHub Actions & GitHub CLI (`gh`):** Chạy cổng hồi quy CI/CD tự động và đồng bộ 19 báo cáo lỗi thực tế kèm ảnh chụp dòng lệnh lên trang GitHub Issues.
- **Nhật ký chi tiết từng lượt tương tác theo trình tự thời gian (Tool, Date & Time, Prompt, AI Output):** Đính kèm đầy đủ tại [`reports/AI_Critique_and_Audit_Report.md`](./AI_Critique_and_Audit_Report.md) (`.pdf`) và nguyên văn không cắt lược tại [`reports/AI_Full_Transcript.md`](./AI_Full_Transcript.md).

### 6.2 Bài Phê bình AI — AI Critique (289 từ — Mục 10)
Khi phối hợp cùng AI thực hiện quy trình kiểm thử cho ba API của thành viên M3 trên EShop (`FR-05`, `FR-08`, `FR-17`), tôi nhận diện rõ ba hạn chế điển hình về độ chính xác và thiên vị xác nhận. Thứ nhất, ở lượt sinh 114 ca ban đầu, AI tạo ra 10 ca `INVALID` do suy diễn theo thói quen REST chung: tự thêm tham số `?category_id=1`, `coupon_code`, `payment_method`, giả định phương thức `PUT /api/admin/coupons/:id`, chép nguyên ngày hết hạn cũ `2025-01-31` sang năm `2026` và tìm từ khóa `Áo` không có trong kho hàng điện tử; đồng thời để 33 ca `INCOMPLETE` thiếu bước xóa dọn dẹp trên cột `UNIQUE` hoặc viết kỳ vọng nước đôi `200 hoặc 400`. Thứ hai, khi để cùng một phiên AI vừa sinh ca kiểm thử vừa gợi ý nhãn Audit và đề xuất kịch bản mở rộng, AI bộc lộ thiên vị tự kiểm: nó bỏ sót lỗi miền dữ liệu `TC-FR05-09` ở lượt đầu và dễ đánh nhãn `VALID` cho chính những tiêu chí mơ hồ do nó viết ra. Thứ ba, bản nháp đầu của `generator.py` do AI viết cũng cắt nhầm JSON mẫu và quên bước tự đăng nhập khiến Newman lỗi `401` hàng loạt. Nguyên nhân là mô hình ngôn ngữ tối ưu theo xác suất văn bản tĩnh, thiếu trạng thái thực thi thật trên SQLite và không có phản biện độc lập nếu tự chấm bài của chính mình. Nguyên tắc cốt lõi tôi rút ra là phải tách bạch vai trò sinh gợi ý của AI với quyền kiểm định độc lập của con người, đối chiếu trực tiếp mã nguồn dữ liệu mẫu và chạy thực nghiệm trước khi nghiệm thu.

---

## 7. Liên kết Hồ sơ Đính kèm & Tài liệu Tham khảo

### Danh mục Hồ sơ Đính kèm
- **Video Demo Agent Skill (`G9.5` — YouTube):** `https://www.youtube.com/watch?v=24RDTGK6VhY`
- **Báo cáo Lỗi & GitHub Issues (19 Genuine Bugs — Issues `#1..#19`):** [`reports/Bug_Report.md`](./Bug_Report.md) | [`scripts/reproduce_bugs.py`](../scripts/reproduce_bugs.py) | `https://github.com/HuynhDucThinh/Software-Testing-HW06/issues`
- **Bảng Đối chiếu Minh chứng Đánh giá:** [`EVIDENCE_INDEX.md`](../EVIDENCE_INDEX.md)
- **Báo cáo CI/CD GitHub Actions:** [`reports/CICD_Report.md`](./CICD_Report.md) | `https://github.com/HuynhDucThinh/Software-Testing-HW06/actions`
- **Phụ lục Bắt buộc — AI Critique & AI Audit Report:** [`reports/AI_Critique_and_Audit_Report.md`](./AI_Critique_and_Audit_Report.md) *(kèm nguyên văn lịch sử hội thoại tại [`reports/AI_Full_Transcript.md`](./AI_Full_Transcript.md))*
- **Bằng chứng xác thực tự động `X-Student-Id: 23120199`:** [`postman/header_verification_evidence.md`](../postman/header_verification_evidence.md)
- **Đặc tả OpenAPI 3.0 & Biên bản Kiểm duyệt:** [`openapi/eshop_m3_openapi.yaml`](../openapi/eshop_m3_openapi.yaml) & [`openapi/openapi_audit_notes.md`](../openapi/openapi_audit_notes.md)
- **Bảng tính Excel Tổng hợp (5 Sheets):** [`test-cases/TestCases_And_Summary_23120199_M3.xlsx`](../test-cases/TestCases_And_Summary_23120199_M3.xlsx)
- **Nhật ký Git Commit toàn quy trình:** [`git_commit_log.txt`](../git_commit_log.txt)

### Tài liệu Tham khảo
1. ISTQB® Certified Tester Foundation Level Syllabus v4.0 (Equivalence Partitioning, Boundary Value Analysis, State Transition Testing).
2. Hardman, P. (2025). *A Post-AI Learning Taxonomy*.
3. Fuster Rabella, M. (2025). *OECD Education Working Paper No. 338*.
4. Anthropic (2025). *Building Reliable AI Test Agents* — Engineering Blog.
5. DeepEval & Promptfoo Documentation — *LLM Testing Frameworks* & OWASP API Security Top 10 (2023).
