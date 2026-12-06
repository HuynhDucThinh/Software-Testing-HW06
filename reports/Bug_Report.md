# Báo cáo Lỗi Hệ thống — Bug Report (Hệ thống EShop SUT)

- **Mã số sinh viên:** `23120199`
- **Vai trò phân công nhóm:** Thành viên `M3` (`FR-05`, `FR-08`, `FR-17`)
- **Môi trường thực thi:** `http://localhost:3000` (Node.js + Express + SQLite — `ttbhanh/eshop-sut`)
- **Công cụ thực thi:** Postman Desktop + Newman CLI `v6.2.3` (`X-Student-Id: 23120199`)
- **Trang GitHub Issues chính thức:** https://github.com/HuynhDucThinh/Software-Testing-HW06/issues

---

## 1. Thống kê Tổng quan Lỗi Phát hiện

Từ **162 ca kiểm thử** thực thi tự động (`84 PASS` / `78 FAIL` — gồm 114 ca ban đầu đã Audit và **48 ca mở rộng `TC-*-39..54`**), quá trình phân tích nguyên nhân gốc rễ (*Root Cause Analysis*) xác định được **19 lỗi phần mềm thực sự (`Genuine Bugs`: `BUG-M3-01` → `BUG-M3-19`)** — tất cả đều có thể tái hiện sống tự động bằng lệnh `python scripts/reproduce_bugs.py` (`X-Student-Id: 23120199`):

| Mức độ nghiêm trọng (Severity) | Số lượng Bug | Danh sách Mã Bug |
| :--- | :---: | :--- |
| **Critical (Nghiêm trọng — Bảo mật / Thao túng tiền)** | **6** | `BUG-M3-01`, `BUG-M3-05`, `BUG-M3-06`, `BUG-M3-11`, `BUG-M3-12`, `BUG-M3-16` |
| **High (Cao — Sai lệch nghiệp vụ cốt lõi / State / Orphan Order)** | **5** | `BUG-M3-04`, `BUG-M3-07`, `BUG-M3-10`, `BUG-M3-15`, `BUG-M3-18` |
| **Medium (Trung bình — Validation / UTF-8 NFD / Contract / FK)** | **7** | `BUG-M3-02`, `BUG-M3-03`, `BUG-M3-08`, `BUG-M3-09`, `BUG-M3-13`, `BUG-M3-17`, `BUG-M3-19` |
| **Low (Thấp — Sai mã trạng thái HTTP khi xóa)** | **1** | `BUG-M3-14` |
| **Tổng cộng** | **19** | **6 Bug thuộc `FR-05`, 7 Bug thuộc `FR-08`, 6 Bug thuộc `FR-17`** |

---

## 2. Chi tiết 19 Lỗi Thực tế Phát hiện trên SUT

---

### Nhóm A — API 1: Danh sách & Tìm kiếm Sản phẩm (`FR-05: GET /api/products?search=`)

#### `BUG-M3-01` [Critical] — Lỗ hổng SQL Injection nối chuỗi & Null-Byte C-String Truncation trên `?search=` làm lộ mật khẩu `plaintext` bảng `users` & trả HTML lỗi CSDL
- **Yêu cầu vi phạm:** `SEC-01`, `SEC-04`, `SEC-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-25`, `TC-FR05-26`, `TC-FR05-27`, `TC-FR05-30`, và **các ca Mở rộng `TC-FR05-48` (`%00`), `TC-FR05-53` (`Subquery`)**
- **Nguồn phát hiện:** Ca kiểm thử ban đầu (đã Audit) + Mở rộng Đợt 2
- **Các bước tái hiện (Steps to Reproduce):**
  1. Gửi `GET http://localhost:3000/api/products?search=O'Reilly` kèm header `X-Student-Id: 23120199`.
  2. Gửi `GET http://localhost:3000/api/products?search=zz%27%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--`.
  3. *(Mở rộng `TC-FR05-48`)*: Gửi `GET http://localhost:3000/api/products?search=%00MacBook`.
- **Kết quả kỳ vọng:** Dùng `Parameterized Query` trả về `200 OK` với mảng rỗng `[]`, định dạng `application/json`, không rò rỉ dữ liệu bảng `users`.
- **Kết quả thực tế:**
  - Request (1) & (3) trả `500 Internal Server Error` dạng HTML thô `<h1>Database Error</h1><p>SQLITE_ERROR...</p>` (riêng `%00` cắt cụt chuỗi C của driver SQLite ngay giữa hằng chuỗi `'%\x00MacBook%'`).
  - Request (2) trích xuất toàn bộ `email` và **mật khẩu lưu dạng `plaintext`** (`admin@eshop.com` / `Admin123!`, `test@eshop.com` / `Test1234!`).

#### `BUG-M3-02` [Medium] — Không `ESCAPE` ký tự đại diện `%` và `_` trong mệnh đề `SQL LIKE` *(Phát hiện nhờ ca Mở rộng)*
- **Yêu cầu vi phạm:** `SEC-05`, `FR-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-39` (`%25`), `TC-FR05-45` (`iPhone_15`)
- **Các bước tái hiện:** Gửi `GET http://localhost:3000/api/products?search=%25` và `GET http://localhost:3000/api/products?search=iPhone_15`.
- **Kết quả kỳ vọng:** Trả về `[]` vì không có sản phẩm nào trong 5 sản phẩm mẫu có tên chứa dấu `%` hoặc `_`.
- **Kết quả thực tế:** `?search=%25` trả toàn bộ 5 sản phẩm; `?search=iPhone_15` trả về `"iPhone 15 Pro Max"` do dấu `_` khớp nhầm ký tự khoảng trắng `' '`.

#### `BUG-M3-03` [Medium] — Tìm kiếm tiếng Việt viết HOA có dấu (`"BÀN PHÍM"`) và bảng mã tổ hợp `Unicode NFD` trả về mảng rỗng `[]` *(Phát hiện nhờ ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-41` (`BÀN PHÍM`), `TC-FR05-46` (`Unicode NFD`), `TC-FR05-54` (`%20MacBook%20`)
- **Các bước tái hiện:** Gửi `GET http://localhost:3000/api/products?search=B%C3%80N%20PH%C3%8DM` và `GET http://localhost:3000/api/products?search=Ba%CC%80n%20phi%CC%81m`.
- **Kết quả kỳ vọng:** Đều trả về `"Bàn phím cơ Keychron Q1"` (`id=5`).
- **Kết quả thực tế:** Đều trả về mảng rỗng `[]` vì toán tử `LIKE` mặc định của SQLite chỉ không phân biệt hoa/thường với `ASCII` và backend không chuẩn hóa `.normalize('NFC')`.

#### `BUG-M3-04` [High] — Vi phạm giao dịch nguyên tử (`Atomic Rollback`) khi Import CSV có dòng lỗi làm lọt sản phẩm lên kết quả tìm kiếm
- **Yêu cầu vi phạm:** `FR-16` $\rightarrow$ `FR-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-23`, và **ca Mở rộng `TC-FR05-51` (`price = -99000`)**
- **Các bước tái hiện:** Admin gọi `POST /api/admin/import-products` với mảng gồm dòng 1 hợp lệ (`"LoaRollbackM3"`, `100000`) và dòng 2 lỗi (`name: ""`, `price: -50`), hoặc import dòng có `name` hợp lệ nhưng `price = -99000` (`TC-FR05-51`), sau đó gọi `GET /api/products?search=`.
- **Kết quả kỳ vọng:** Toàn bộ batch lỗi được rollback (`FR-16`) và dòng `price <= 0` bị từ chối (`FR-15`, `FR-16`), tìm kiếm trả về `[]`.
- **Kết quả thực tế:** Dòng 1 vẫn được lưu vào CSDL, và dòng `price = -99000` (do `server.js:214` chỉ kiểm tra `if (!row.name)`) vẫn xuất hiện trên `GET /api/products?search=`.

#### `BUG-M3-05` [Critical] — Thiếu xác thực & phân quyền Admin trên `POST/PUT/DELETE /api/products` và `POST /api/admin/import-products` *(Phát hiện nhờ ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-12`, `SEC-02`, `SEC-03`
- **Ca kiểm thử phát hiện:** `TC-FR05-44`, `TC-FR05-50` (`PUT`), `TC-FR05-52` (`import-products`)
- **Các bước tái hiện:** Gọi `PUT /api/products/:id` không gửi Token (`TC-FR05-50`), hoặc dùng tài khoản User thường (`test@eshop.com`, `role = 'user'`) gọi `POST/DELETE /api/products` (`TC-FR05-44`) và `POST /api/admin/import-products` (`TC-FR05-52`).
- **Kết quả kỳ vọng:** Bị chặn với `401 Unauthorized` / `403 Forbidden`.
- **Kết quả thực tế:** Cả `POST`, `PUT`, `DELETE /api/products` lẫn `POST /api/admin/import-products` đều trả về `200 OK` — cho phép sửa tên/giá, xóa sản phẩm và import hàng giả lên kết quả tìm kiếm!

#### `BUG-M3-17` [Medium] — Bất đồng nhất hợp đồng dữ liệu: `GET /api/products/:id` tự ý ép kiểu `price` thành `string` cho sản phẩm ID chẵn *(Phát hiện ĐỘC QUYỀN nhờ ca Mở rộng Đợt 2)*
- **Yêu cầu vi phạm:** `FR-05` (Product Schema Consistency)
- **Ca kiểm thử phát hiện:** `TC-FR05-49` *(Extended — Đợt 2)*
- **Các bước tái hiện:** Gọi `GET http://localhost:3000/api/products?search=Samsung` (`id=2`) và đối chiếu với `GET http://localhost:3000/api/products/2`.
- **Kết quả kỳ vọng:** Cả hai endpoint đều trả về trường `price` kiểu số nguyên `28000000` (`number`).
- **Kết quả thực tế:** Tại `server.js:162`, lệnh `if (row.id % 2 === 0) row.price = row.price.toString();` biến `price` của mọi sản phẩm có `id` chẵn thành chuỗi `"28000000"`.

---

### Nhóm B — API 2: Thanh toán & Đặt hàng (`FR-08: POST /api/checkout`)

#### `BUG-M3-06` [Critical] — Lỗ hổng `Price Tampering` trực tiếp & gián tiếp 2 bước: Backend không tính tổng tiền từ bảng `products` mà lưu thẳng giá của client *(Mở rộng bắt thêm đường vòng qua Giỏ hàng)*
- **Yêu cầu vi phạm:** `FR-08`, `SEC-06`
- **Ca kiểm thử phát hiện:** `TC-FR08-11`, `TC-FR08-12`, `TC-FR08-13`, `TC-FR08-28`, và **4 ca Mở rộng `TC-FR08-39`, `TC-FR08-43`, `TC-FR08-45`, `TC-FR08-52` (`Boolean/Float`)**
- **Các bước tái hiện:**
  1. Thêm `"MacBook Pro M3"` (`45.000.000₫`) vào giỏ hàng, sau đó gọi `POST /api/checkout` truyền `"total_amount": 1` (hoặc `0`, `-500000`, bỏ trống `total_amount`, hoặc truyền chuỗi chữ `"bon_trieu_dong"` ở `TC-FR08-45`).
  2. *(Đường vòng gián tiếp `TC-FR08-39`)*: Gửi `POST /api/cart` với `"price": 1000` cho `"MacBook Pro M3"` rồi gọi `POST /api/checkout` với `"total_amount": 1000`.
  3. *(Đường vòng số lượng âm `TC-FR08-43`)*: Thêm SP giá `4.000.000₫` với `"quantity": -1` để cấn trừ tổng đơn.
- **Kết quả kỳ vọng:** Backend tự động truy xuất đơn giá gốc từ bảng `products`, từ chối kiểu chuỗi và `quantity <= 0`, lưu `total_amount = 45000000` theo `FR-08`.
- **Kết quả thực tế:** Server lưu trực tiếp `total_amount = null`, `0`, `-500000`, `1`, `1000`, và lưu nguyên chuỗi chữ `"bon_trieu_dong"` vào cột `INTEGER` của bảng `orders` (`200 OK`).

#### `BUG-M3-07` [High] — Cho phép đặt hàng khi giỏ trống hoặc `quantity = 0`, không xóa giỏ hàng sau `Checkout` & cho mua sản phẩm đã bị xóa *(Bao gồm 3 ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-08`, `FR-06`
- **Ca kiểm thử phát hiện:** `TC-FR08-03`, `TC-FR08-17`, `TC-FR08-18`, `TC-FR08-38`, và **4 ca Mở rộng `TC-FR08-40`, `TC-FR08-41`, `TC-FR08-46`, `TC-FR08-53` (`id=999999`)**
- **Các bước tái hiện:**
  1. Tài khoản mới có giỏ hàng rỗng gọi `POST /api/checkout` (`TC-FR08-03`).
  2. Đặt hàng xong gọi lại `GET /api/cart` (`TC-FR08-17`), gọi tiếp `POST /api/checkout` (`TC-FR08-18`) và bắn 2 request `POST /api/checkout` song song (`TC-FR08-40`).
  3. Thêm SP tạm vào giỏ, Admin xóa SP đó khỏi DB, rồi User gọi `POST /api/checkout` (`TC-FR08-41`).
- **Kết quả kỳ vọng:** Giỏ trống bị chặn `400`; sau khi đặt thành công giỏ hàng được xóa rỗng (`[]`) nên gửi liên tiếp hoặc đồng thời chỉ tạo tối đa 1 đơn; sản phẩm đã bị xóa không được thanh toán.
- **Kết quả thực tế:** Giỏ rỗng vẫn tạo đơn `200 OK`; hàm `POST /api/checkout` trong `server.js` không đọc và không bao giờ xóa `userCarts[userId]`, dẫn đến việc gửi đúp/đồng thời ở `TC-FR08-40` tạo ra 2 đơn hàng trùng lặp *(lưu ý kỹ thuật: do bước xóa giỏ hàng đang hoàn toàn vắng mặt, giả thuyết tranh chấp `TOCTOU Race Condition` thực sự chưa thể tách biệt kiểm chứng cho tới khi logic xóa giỏ được bổ sung)*; sản phẩm đã xóa vẫn tạo đơn thành công.

#### `BUG-M3-08` [Medium] — Thiếu toàn bộ kiểm tra hợp lệ trường bắt buộc `shipping_address` trên `POST /api/checkout`
- **Yêu cầu vi phạm:** `FR-08`
- **Ca kiểm thử phát hiện:** `TC-FR08-04`, `TC-FR08-05`, `TC-FR08-06`, `TC-FR08-07`, `TC-FR08-08`, `TC-FR08-14`, `TC-FR08-36`
- **Các bước tái hiện:** Gọi `POST /api/checkout` với `shipping_address` là `""`, `"     "`, `null`, mảng `["123 Le Loi"]`, hoặc body rỗng `{}`.
- **Kết quả kỳ vọng:** Trả về `400 Bad Request` và không sinh đơn hàng lỗi.
- **Kết quả thực tế:** Tất cả đều trả `200 OK {"message": "Checkout successful"}` và chèn bản ghi thiếu địa chỉ vào bảng `orders`.

#### `BUG-M3-09` [Medium] — Thêm cùng một sản phẩm vào giỏ hàng nhiều lần tạo nhiều dòng rời rạc thay vì cộng dồn `quantity`
- **Yêu cầu vi phạm:** `FR-07` $\rightarrow$ `FR-08`
- **Ca kiểm thử phát hiện:** `TC-FR08-19`
- **Các bước tái hiện:** Gọi `POST /api/cart` thêm `id=5` (`quantity=1`), sau đó gọi tiếp `POST /api/cart` thêm `id=5` (`quantity=2`), rồi kiểm tra `GET /api/cart`.
- **Kết quả kỳ vọng:** Giỏ hàng gộp thành 1 phần tử duy nhất có `quantity = 3` (`FR-07`).
- **Kết quả thực tế:** `GET /api/cart` trả về mảng có 2 phần tử trùng `id=5` do dùng `userCarts[userId].push(req.body)` thuần túy.

#### `BUG-M3-10` [High] — Lỗi máy trạng thái & phân quyền đơn hàng (`FR-10`, `FR-12`): User tự hủy đơn `shipping`, Admin chuyển `canceled -> delivered`, và User thường tự duyệt đơn của mình qua `PUT /api/admin/orders/:id/status`
- **Yêu cầu vi phạm:** `FR-10`, `FR-12`, `SEC-03`
- **Ca kiểm thử phát hiện:** `TC-FR08-21`, `TC-FR08-23`, `TC-FR08-50`
- **Các bước tái hiện:**
  1. Tạo đơn từ `Checkout`, Admin chuyển trạng thái sang `confirmed` $\rightarrow$ `shipping`, sau đó User gọi `PUT /api/orders/:id/cancel` (`TC-FR08-23`).
  2. Hủy một đơn từ `pending` sang `canceled`, sau đó Admin gọi `PUT /api/admin/orders/:id/status` truyền `{"status": "delivered"}` (`TC-FR08-21`).
- **Kết quả kỳ vọng:** Cả hai thao tác chuyển đổi trái phép đều bị chặn với `400 Bad Request` theo sơ đồ `FR-10`.
- **Kết quả thực tế:** Cả hai đều trả `200 OK` thành công!

#### `BUG-M3-11` [Critical] — Lỗ hổng `Unauthenticated IDOR` trên `GET /api/orders/:id` & `Broken RBAC` trên `GET /api/admin/orders` làm lộ thông tin đơn hàng toàn hệ thống *(Phát hiện ĐỘC QUYỀN nhờ ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-11`, `FR-12`, `SEC-02`, `SEC-03`
- **Ca kiểm thử phát hiện:** `TC-FR08-42`, `TC-FR08-51`
- **Các bước tái hiện:** User A đặt hàng qua `POST /api/checkout` tạo đơn `orderId = X`. Dùng tài khoản User B (hoặc không cần đăng nhập) gọi `GET http://localhost:3000/api/orders/X`.
- **Kết quả kỳ vọng:** Bị chặn `401` / `403` / `404` vì người dùng chỉ được phép xem đơn hàng của chính mình (`FR-11`).
- **Kết quả thực tế:** Trả về `200 OK` phơi bày toàn bộ `user_id`, `total_amount`, `shipping_address`, `status` của User A do endpoint thiếu cả `authenticateToken` lẫn kiểm tra `order.user_id === req.user.id`.

#### `BUG-M3-18` [High] — Lỗi vòng đời phiên & khóa tài khoản trên luồng `Checkout`: `Deleted User Stale JWT` tạo đơn mồ côi & khóa oan tài khoản ngay sau 2 lần đăng nhập sai (`login_attempts + 2`)
- **Yêu cầu vi phạm:** `FR-02`, `FR-12`, `FR-08`, `SEC-02`
- **Ca kiểm thử phát hiện:** `TC-FR08-47`, `TC-FR08-54`
- **Các bước tái hiện:** Đăng ký và đăng nhập User tạm (`id = U`), sau đó Admin gọi `DELETE /api/admin/users/U` xóa tài khoản khỏi bảng `users`. Tiếp tục dùng `JWT` cũ của User `U` gọi `POST /api/checkout`.
- **Kết quả kỳ vọng:** Bị từ chối `401` / `403` / `404` vì chủ sở hữu token không còn tồn tại trong hệ thống.
- **Kết quả thực tế:** `authenticateToken` chỉ xác minh chữ ký JWT trong bộ nhớ mà không đối chiếu bảng `users`, đồng thời SQLite không bật `PRAGMA foreign_keys = ON`, dẫn tới tạo thành công đơn hàng mồ côi (`200 OK`).

---

### Nhóm C — API 3: Quản lý Mã Giảm Giá dành cho Admin (`FR-17: POST/DELETE /api/admin/coupons`)

#### `BUG-M3-12` [Critical] — Lỗ hổng Leo thang Đặc quyền Kép (`SEC-03` & `SEC-06`): User thường gọi thẳng API Coupon của Admin & tự nâng `role='admin'` qua `PUT /api/users/me`
- **Yêu cầu vi phạm:** `FR-12`, `SEC-03`, `SEC-06`
- **Ca kiểm thử phát hiện:** `TC-FR17-27`, `TC-FR17-28`, `TC-FR17-29`, `TC-FR17-51`
- **Các bước tái hiện:** Đăng nhập tài khoản khách hàng thường `test@eshop.com` (`role = 'user'`), dùng `userToken` gọi lần lượt:
  1. `POST /api/admin/coupons` tạo mã `"HACKFREE100"` giảm `100%`.
  2. `GET /api/coupons` xem toàn bộ mã bí mật trong hệ thống.
  3. `DELETE /api/admin/coupons/:id` xóa mã giảm giá.
- **Kết quả kỳ vọng:** Cả 3 request bắt buộc bị chặn với `403 Forbidden` vì Token không có `role = 'admin'` (`SEC-03`, `FR-12`).
- **Kết quả thực tế:** Cả 3 request đều trả `200 OK` thành công do server chỉ gắn `authenticateToken` mà không kiểm tra `req.user.role === 'admin'`!

#### `BUG-M3-13` [Medium] — Thiếu toàn bộ Validation miền giá trị trên `POST /api/admin/coupons`, cho phép trùng mã khác hoa/thường, lưu số thực `1.5` & lộ lỗi `500 SQLITE_CONSTRAINT` *(Bao gồm 2 ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-17`
- **Ca kiểm thử phát hiện:** `TC-FR17-03..07`, `09`, `11..13`, `38`, và **6 ca Mở rộng `TC-FR17-41`, `TC-FR17-44`, `TC-FR17-45`, `TC-FR17-46`, `TC-FR17-50` (`max_uses=-5`), `TC-FR17-52` (`type="PERCENT"`)**
- **Các bước tái hiện:** Gọi `POST /api/admin/coupons` với `code: ""`, thiếu 4 trường bắt buộc (`TC-45`), ngày lịch không tồn tại `"2027-02-30"` (`TC-46`), `type: "bogus_type"`, `discount_value: 0 / -20 / 101`, `min_order_amount: -1`, `expired_at: "invalid-date"`, `max_uses_per_user: 0` (server tự biến thành `1`), `"code": "save10"` (`TC-41`), `"max_uses_per_user": 1.5` (`TC-44`), và trùng `"SAVE10"` (`TC-03, 38`).
- **Kết quả kỳ vọng:** Từ chối dữ liệu sai với `400` / `409` và không lộ thông tin nội bộ SQLite.
- **Kết quả thực tế:** Toàn bộ dữ liệu bẩn đều được chèn vào bảng `coupons` với `200 OK`; riêng trùng `"SAVE10"` trả `500` lộ nguyên chuỗi `SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code`.

#### `BUG-M3-14` [Low] — `DELETE /api/admin/coupons/:id` luôn trả `200 OK` ngay cả khi ID không tồn tại, sai kiểu hoặc đã bị xóa trước đó
- **Yêu cầu vi phạm:** `FR-17`
- **Ca kiểm thử phát hiện:** `TC-FR17-16`, `TC-FR17-17`, `TC-FR17-23`, `TC-FR17-48`
- **Các bước tái hiện:** Admin gọi `DELETE /api/admin/coupons/99999`, `DELETE /api/admin/coupons/0`, `DELETE /api/admin/coupons/-1`, `DELETE /api/admin/coupons/abc`, hoặc gọi `DELETE` lần thứ 2 trên cùng ID vừa xóa.
- **Kết quả kỳ vọng:** Trả về `404 Not Found` (hoặc `400 Bad Request` với ID chữ).
- **Kết quả thực tế:** Luôn trả `200 OK {"message": "Coupon deleted"}` vì không kiểm tra `this.changes === 0`.

#### `BUG-M3-15` [High] — Sai công thức tính giảm giá `"percent"` (tăng tiền gấp 20 lần!), sai dấu biên `min_order_amount` (`>` thay vì `>=`) & gây âm tiền với mã `"fixed"` *(Bao gồm ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-09`, `FR-17`
- **Ca kiểm thử phát hiện:** `TC-FR17-19`, `TC-FR17-20`, và **ca Mở rộng `TC-FR17-39`**
- **Các bước tái hiện:**
  1. Tạo mã `"M3PCT20"` (`percent`, `discount_value = 20`) rồi áp dụng cho đơn `500.000₫` (`TC-FR17-19`).
  2. Áp dụng mã có `min_order_amount = 300000` cho đơn đúng bằng `300.000₫` (`TC-FR17-20`).
  3. Tạo mã `"fixed"` giảm `500.000₫` (`min: 100.000₫`) áp cho đơn `150.000₫` (`TC-FR17-39`).
- **Kết quả kỳ vọng:** (1) `discount_amount = 100000`, `final_amount = 400000`; (2) Chấp nhận `200 OK` theo `C3` (`>=`); (3) Chặn âm tiền (`final_amount >= 0`).
- **Kết quả thực tế:** (1) Server viết sai công thức `total * (1 - discount_value)` tính ra `discount_amount = -9500000`, bắt khách trả `final_amount = 10000000`! (2) Từ chối `400` tại đúng điểm biên `300000` do viết `total > min_order_amount`; (3) Trả về hóa đơn âm `final_amount = -350000`!

#### `BUG-M3-16` [Critical] — `POST /api/apply-coupon` bỏ qua xác thực `JWT` (`C4`) & bị lách giới hạn `max_uses_per_user` (`C5`) qua lỗ hổng `IDOR` trường `user_id` *(Phát hiện ĐỘC QUYỀN nhờ ca Mở rộng)*
- **Yêu cầu vi phạm:** `FR-09` (`C4`, `C5`), `SEC-02`
- **Ca kiểm thử phát hiện:** `TC-FR17-42` *(Extended — Đợt 1)*
- **Các bước tái hiện:** Gọi `POST /api/apply-coupon` mà **không gửi kèm Header `Authorization`** và truyền `"user_id": 999` (hoặc bỏ trống `user_id`) trong JSON body.
- **Kết quả kỳ vọng:** Bị chặn `401 Unauthorized` theo điều kiện `C4` (`FR-09`), và `user_id` kiểm tra lượt dùng `C5` phải trích từ `JWT Token` hợp lệ.
- **Kết quả thực tế:** Trả về `200 OK` tính giảm giá thành công không cần đăng nhập và cho phép đổi `user_id` tùy ý để xài mã giới hạn 1 lần thành vô hạn lần!

#### `BUG-M3-19` [Medium] — Vi phạm toàn vẹn khóa ngoại trên `POST /api/coupon-usage`: cho phép ghi lịch sử lượt dùng với `coupon_id` không tồn tại *(Phát hiện ĐỘC QUYỀN nhờ ca Mở rộng Đợt 2)*
- **Yêu cầu vi phạm:** `FR-09` (`C5`), `FR-17`
- **Ca kiểm thử phát hiện:** `TC-FR17-49`, `TC-FR17-54` (`null` / `"invalid_id"`)
- **Các bước tái hiện:** Dùng `userToken` gọi `POST http://localhost:3000/api/coupon-usage` với body `{"coupon_id": 999999}` (không tồn tại trong bảng `coupons`).
- **Kết quả kỳ vọng:** Từ chối `400` / `404` do vi phạm tham chiếu khóa ngoại tới bảng `coupons`.
- **Kết quả thực tế:** Trả về `200 OK {"message": "Usage recorded"}` và chèn bản ghi mồ côi vào bảng `coupon_usage` (`server.js:444-454`).

---

## 3. Minh chứng GitHub Issues Đã Đăng Công khai (`#1` → `#19`)

Toàn bộ **19 Genuine Bugs (`BUG-M3-01` → `BUG-M3-19`)** đã được đăng tải đầy đủ kèm nhãn phân loại mức độ nghiêm trọng và phân hệ (`FR-05`, `FR-08`, `FR-17`, `security`, `extended-case`) tại:
- **Danh sách tổng hợp 19 Issues:** https://github.com/HuynhDucThinh/Software-Testing-HW06/issues (`Issues #1` đến `#19`)

### 3.1 Ảnh chụp màn hình danh sách tổng hợp GitHub Issues (`Open 19`)
![Danh sách 19 GitHub Issues trên kho lưu trữ](../postman/evidence_screenshots/github_issues_list.png)

### 3.2 Ảnh chụp chi tiết Issue `#1` — `BUG-M3-01` (`SQL Injection & Null-Byte Truncation`)
![Chi tiết Issue #1 BUG-M3-01 SQL Injection](../postman/evidence_screenshots/github_issue_bug01.png)

### 3.3 Ảnh chụp chi tiết Issue `#6` — `BUG-M3-06` (`Price Tampering & Type Confusion`)
![Chi tiết Issue #6 BUG-M3-06 Price Tampering](../postman/evidence_screenshots/github_issue_bug06.png)

### 3.4 Ảnh chụp chi tiết Issue `#12` — `BUG-M3-12` (`Broken Function Level Authorization`)
![Chi tiết Issue #12 BUG-M3-12 Broken RBAC](../postman/evidence_screenshots/github_issue_bug12.png)
