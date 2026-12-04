# Bộ Mẫu Tạo Nhanh GitHub Issues — 19 Genuine Bugs (`MSSV: 23120199` — M3)

> **Hướng dẫn sử dụng (chỉ mất ~5–7 phút trên trình duyệt):**
> 1. Truy cập `https://github.com/HuynhDucThinh/Software-Testing-HW06/issues/new`.
> 2. Tạo sẵn 5 nhãn (`Labels`) màu nổi bật: `bug`, `security`, `critical`, `high`, `extended-case`.
> 3. Với các lỗi dưới đây (ưu tiên đăng đầy đủ hoặc tối thiểu toàn bộ nhóm `Critical`/`High` + các lỗi bắt từ ca Mở rộng), copy dòng **Title**, gắn **Labels**, dán khối **Body** vào ô mô tả và kéo-thả thêm ảnh chụp màn hình Postman/Newman nếu có.
> 4. Chụp màn hình trang danh sách Issues lưu vào `postman/evidence_screenshots/github_issues_list.png` và 3 Issue tiêu biểu (`github_issue_bug01.png`, `github_issue_bug06.png`, `github_issue_bug12.png`).

---

## Nhóm A — API 1 (`FR-05: GET /api/products?search=`)

### 1. `BUG-M3-01` — SQL Injection & Null-Byte C-String Truncation trên `?search=`
- **Title:** `[BUG-M3-01][Critical][FR-05] SQL Injection & Null-Byte Truncation trên GET /api/products?search= làm lộ mật khẩu plaintext bảng users`
- **Labels:** `bug`, `security`, `critical`
- **Body:**
```markdown
### Yêu cầu vi phạm & Ca kiểm thử phát hiện
- **Yêu cầu vi phạm:** `SEC-01`, `SEC-04`, `SEC-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-25`, `TC-FR05-26`, `TC-FR05-27`, `TC-FR05-30`, `TC-FR05-48`

### Các bước tái hiện (Steps to Reproduce — `X-Student-Id: 23120199`)
1. Khởi chạy EShop Backend tại `http://localhost:3000`.
2. Gửi request `UNION SELECT`:
   `curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=zz'%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--"`
3. Gửi request chứa Null-Byte `%00`:
   `curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%00MacBook"`

### Kỳ vọng vs. Thực tế
- **Expected:** Truy vấn dùng `Parameterized Query` (`WHERE name LIKE ?`), trả `200 OK []` dạng `application/json`, tuyệt đối không rò rỉ bảng `users` hoặc mã lỗi nội bộ.
- **Actual:** Nối chuỗi trực tiếp ``WHERE name LIKE '%${searchQuery}%'`` tại `server.js:144` làm lộ toàn bộ email & mật khẩu plaintext (`admin@eshop.com` / `Admin123!`, `test@eshop.com` / `Test1234!`) và cắt cụt chuỗi C tại `\x00` văng `500` HTML `SQLITE_ERROR`.
```

---

### 2. `BUG-M3-02` — Thiếu `ESCAPE` ký tự đại diện `%` và `_` trong `SQL LIKE`
- **Title:** `[BUG-M3-02][Medium][FR-05] Thiếu ESCAPE ký tự đại diện '%' và '_' trong mệnh đề SQL LIKE của GET /api/products?search=`
- **Labels:** `bug`, `security`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `SEC-05`, `FR-05`
- **Ca kiểm thử phát hiện:** `TC-FR05-39` (`%25`), `TC-FR05-45` (`iPhone_15`)
- **Tái hiện:** `curl -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%25"` và `"...?search=iPhone_15"`
- **Expected:** Trả về `[]` vì không sản phẩm nào có tên chứa dấu `%` hoặc `_`.
- **Actual:** `?search=%25` trả toàn bộ 5 sản phẩm; `?search=iPhone_15` khớp nhầm dấu cách trong `"iPhone 15 Pro Max"`.
```

---

### 3. `BUG-M3-03` — Lỗi tìm kiếm chữ HOA tiếng Việt có dấu & bảng mã `Unicode NFD` trên SQLite
- **Title:** `[BUG-M3-03][Medium][FR-05] Tìm kiếm tiếng Việt viết HOA ('BÀN PHÍM') và chuỗi tổ hợp Unicode NFD trả về mảng rỗng []`
- **Labels:** `bug`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-05` (Tìm kiếm sản phẩm theo tên không phân biệt hoa thường)
- **Ca kiểm thử phát hiện:** `TC-FR05-41` (`BÀN PHÍM`), `TC-FR05-46` (`Unicode NFD Ba\u0300n phi\u0301m`)
- **Expected:** Đều trả về sản phẩm `"Bàn phím cơ Keychron Q1"` (`id=5`).
- **Actual:** Trả về `[]` do `SQLite LIKE` chỉ hỗ trợ `case-insensitive` cho bảng mã `ASCII` và backend thiếu bước `.normalize('NFC')`.
```

---

### 4. `BUG-M3-04` — Vi phạm giao dịch nguyên tử (`Atomic Rollback`) khi Import sản phẩm lỗi
- **Title:** `[BUG-M3-04][High][FR-16/FR-05] Batch import sản phẩm có dòng lỗi không rollback làm lọt sản phẩm lên kết quả tìm kiếm`
- **Labels:** `bug`, `high`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-16`, `FR-05` | **Ca phát hiện:** `TC-FR05-23`
- **Expected:** Nếu batch `POST /api/admin/import-products` chứa bất kỳ dòng không hợp lệ nào, toàn bộ giao dịch phải rollback (`all-or-nothing`).
- **Actual:** Các dòng hợp lệ đứng trước dòng lỗi vẫn được chèn vào bảng `products` và xuất hiện ngay trên `GET /api/products?search=`.
```

---

### 5. `BUG-M3-05` — Thiếu hoàn toàn xác thực & phân quyền Admin trên `POST/PUT/DELETE /api/products`
- **Title:** `[BUG-M3-05][Critical][FR-12/SEC-03] Broken Access Control: POST, PUT, DELETE /api/products không kiểm tra JWT và quyền Admin`
- **Labels:** `bug`, `security`, `critical`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-12`, `SEC-02`, `SEC-03` | **Ca phát hiện:** `TC-FR05-44`
- **Tái hiện:** Dùng `userToken` (`role='user'`) gọi `POST /api/products` và `DELETE /api/products/:id` kèm `X-Student-Id: 23120199`.
- **Expected:** Trả về `403 Forbidden` (hoặc `401` khi không có token).
- **Actual:** Trả về `200 OK` — tài khoản thường hoặc khách ẩn danh đều có thể thêm giả, sửa giá hoặc xóa sạch kho hàng (`server.js:167-196`).
```

---

### 6. `BUG-M3-17` — Bất đồng nhất kiểu dữ liệu `price` của sản phẩm ID chẵn giữa Search và Detail
- **Title:** `[BUG-M3-17][Medium][FR-05] GET /api/products/:id tự ý ép kiểu price thành string đối với sản phẩm có ID chẵn (id % 2 === 0)`
- **Labels:** `bug`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** Tính nhất quán hợp đồng dữ liệu Product Schema (`FR-05`) | **Ca phát hiện:** `TC-FR05-49`
- **Tái hiện:** So sánh `GET /api/products?search=Samsung` (`id=2`) và `GET /api/products/2`.
- **Expected:** Trường `price` giữ nguyên kiểu số `28000000` (`number`) trên cả hai API.
- **Actual:** `server.js:162` chứa dòng `if (row.id % 2 === 0) row.price = row.price.toString();` biến `price` thành chuỗi `"28000000"`, gây lỗi tính toán ở phía client.
```

---

## Nhóm B — API 2 (`FR-08: POST /api/checkout`)

### 7. `BUG-M3-06` — Lỗ hổng `Price Tampering` trực tiếp/gián tiếp & lưu chuỗi chữ vào `total_amount INTEGER`
- **Title:** `[BUG-M3-06][Critical][FR-08/SEC-06] Price Tampering & Type Confusion: POST /api/checkout lưu mù quáng total_amount từ client (1đ, âm, chuỗi chữ)`
- **Labels:** `bug`, `security`, `critical`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-08`, `SEC-06`
- **Ca kiểm thử phát hiện:** `TC-FR08-11, 12, 13, 28, 39, 43, 45`
- **Tái hiện:** Thêm `MacBook Pro M3` (`45.000.000₫`) vào giỏ rồi gọi `POST /api/checkout` với `"total_amount": 1`, `-500000`, `"bon_trieu_dong"` hoặc sửa `"price": 1000` ngay từ `POST /api/cart`.
- **Expected:** Backend tự truy vấn đơn giá gốc từ bảng `products` và lưu số nguyên dương `45000000`.
- **Actual:** `server.js:299-303` lưu thẳng giá trị của client (`1`, `-500000`, `null`, `"bon_trieu_dong"`) vào bảng `orders`.
```

---

### 8. `BUG-M3-07` — Cho phép đặt hàng khi giỏ rỗng/`quantity=0`, không xóa giỏ sau `Checkout` & cho mua SP đã xóa
- **Title:** `[BUG-M3-07][High][FR-08] Lỗi vòng đời giỏ hàng: cho Checkout khi giỏ trống/quantity=0, không làm rỗng giỏ sau thanh toán và mua được SP đã xóa`
- **Labels:** `bug`, `high`, `extended-case`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-08`, `FR-06` | **Ca phát hiện:** `TC-FR08-03, 17, 18, 38, 40, 41, 46`
- **Expected:** Chặn `400` khi giỏ trống hoặc `quantity=0`; xóa rỗng `userCarts[userId]` ngay sau khi đặt hàng thành công; từ chối sản phẩm không còn trong `products`.
- **Actual:** Tất cả đều trả `200 OK`; `userCarts[userId]` không bao giờ được xóa khiến việc gửi lặp/song song sinh ra các đơn hàng trùng lặp.
```

---

### 9–12. Các lỗi còn lại của `FR-08` (`BUG-M3-08`, `BUG-M3-09`, `BUG-M3-10`, `BUG-M3-11`, `BUG-M3-18`)
- **`BUG-M3-08` (`[Medium][FR-08]`):** Thiếu toàn bộ validation `shipping_address` (`""`, khoảng trắng, `null`, mảng `[]`, body `{}`) trên `POST /api/checkout` (`TC-FR08-04..08, 14, 36`).
- **`BUG-M3-09` (`[Medium][FR-07]`):** `POST /api/cart` đẩy trùng sản phẩm thành nhiều phần tử rời thay vì cộng dồn `quantity` (`TC-FR08-19`).
- **`BUG-M3-10` (`[High][FR-10]`):** Vi phạm máy trạng thái đơn hàng: User hủy được đơn đang `shipping` và Admin chuyển được từ `canceled` sang `delivered` (`TC-FR08-21, 23`).
- **`BUG-M3-11` (`[Critical][FR-11/SEC-02]`):** `Unauthenticated IDOR` trên `GET /api/orders/:id` lộ toàn bộ đơn hàng của User A cho User B hoặc khách không đăng nhập (`TC-FR08-42`).
- **`BUG-M3-18` (`[High][FR-12/FR-08]`):** `Deleted User Stale JWT` — Tài khoản vừa bị Admin xóa qua `DELETE /api/admin/users/:id` vẫn dùng lại được JWT cũ gọi `POST /api/checkout` sinh đơn hàng mồ côi (`TC-FR08-47`).

---

## Nhóm C — API 3 (`FR-17: POST/DELETE /api/admin/coupons`)

### 13. `BUG-M3-12` — Leo thang đặc quyền (`Broken Function Level Authorization`) trên toàn bộ API Coupon của Admin
- **Title:** `[BUG-M3-12][Critical][FR-12/SEC-03] Broken RBAC: User thường (role='user') gọi được POST/DELETE /api/admin/coupons và GET /api/coupons`
- **Labels:** `bug`, `security`, `critical`
- **Body:**
```markdown
- **Yêu cầu vi phạm:** `FR-12`, `SEC-03` | **Ca phát hiện:** `TC-FR17-27, 28, 29`
- **Tái hiện:** Đăng nhập `test@eshop.com` (`role='user'`), dùng `userToken` gọi `POST /api/admin/coupons`, `GET /api/coupons`, `DELETE /api/admin/coupons/:id`.
- **Expected:** Bị từ chối `403 Forbidden` do không có quyền `admin`.
- **Actual:** Cả 3 API đều trả `200 OK` vì `server.js:356, 457, 483` chỉ gắn `authenticateToken` mà thiếu middleware kiểm tra `req.user.role === 'admin'`.
```

---

### 14–19. Các lỗi còn lại của `FR-17` (`BUG-M3-13` → `BUG-M3-16` & `BUG-M3-19`)
- **`BUG-M3-13` (`[Medium][FR-17]`):** Thiếu toàn bộ validation khi tạo coupon (`code` rỗng, thiếu 4 trường bắt buộc `TC-45`, ngày phi thực tế `"2027-02-30"` `TC-46`, `discount <= 0` hoặc `101%`, trùng mã thường `"save10"`, số thực `1.5`) và trả `500` lộ `SQLITE_CONSTRAINT` khi trùng `"SAVE10"`.
- **`BUG-M3-14` (`[Low][FR-17]`):** `DELETE /api/admin/coupons/:id` luôn trả `200 OK` cho ID không tồn tại (`99999`), sai kiểu (`abc`), âm/0 (`0`, `-1` — `TC-48`), hoặc xóa lặp lần 2 (`TC-16, 17, 23, 48`).
- **`BUG-M3-15` (`[High][FR-09/FR-17]`):** Sai công thức giảm phần trăm `total * (1 - discount_value)` (làm đơn `500k` tăng thành `10 triệu`), dùng `>` thay vì `>=` ở biên `min_order_amount`, và gây âm tiền `-350.000₫` với mã `fixed` (`TC-FR17-19, 20, 39`).
- **`BUG-M3-16` (`[Critical][FR-09/SEC-02]`):** `POST /api/apply-coupon` không kiểm tra JWT (`C4`) và tin `req.body.user_id` cho phép lách trần `max_uses_per_user` (`C5`) vô hạn lần (`TC-FR17-42`).
- **`BUG-M3-19` (`[Medium][FR-09/FR-17]`):** `POST /api/coupon-usage` không kiểm tra khóa ngoại, cho phép chèn bản ghi mồ côi với `coupon_id = 999999` không tồn tại (`TC-FR17-49`).
