#!/usr/bin/env python3
"""
Creates standardized labels and publishes all 19 Genuine SUT Bugs (BUG-M3-01 .. BUG-M3-19)
for Member M3 (Student ID: 23120199) directly onto GitHub Issues via gh CLI.
Zero emoji characters are used.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

REPO = "HuynhDucThinh/Software-Testing-HW06"

LABELS = [
    ("bug", "d73a4a", "Genuine software defect reproduced on EShop SUT"),
    ("security", "b60205", "Security vulnerability violating SEC-01..SEC-07 or FR-12"),
    ("critical", "8b0000", "Critical severity defect (SQLi, RBAC bypass, IDOR, Price Tampering)"),
    ("high", "d93f0b", "High severity business logic or state machine defect"),
    ("medium", "fbca04", "Medium severity validation, encoding, or contract defect"),
    ("low", "0e8a16", "Low severity HTTP status code defect"),
    ("extended-case", "1d76db", "Discovered or expanded via extended test cases (TC-39..49)"),
    ("FR-05", "5319e7", "Pool A - Product Listing and Search API"),
    ("FR-08", "006b75", "Pool B - Checkout and Order Lifecycle API"),
    ("FR-17", "c2e0c6", "Pool C - Admin Coupon Management API"),
]

ISSUES = [
    {
        "id": "BUG-M3-01",
        "title": "[BUG-M3-01][Critical][FR-05] SQL Injection va Null-Byte Truncation tren GET /api/products?search= lam lo mat khau plaintext bang users",
        "labels": ["bug", "security", "critical", "FR-05", "extended-case"],
        "violated": "`SEC-01`, `SEC-04`, `SEC-05`",
        "tcs": "`TC-FR05-25`, `TC-FR05-26`, `TC-FR05-27`, `TC-FR05-30`, `TC-FR05-48`",
        "repro": (
            "1. Khởi chạy EShop Backend tại `http://localhost:3000`.\n"
            "2. Gửi truy vấn `UNION SELECT` trích xuất bảng `users`:\n"
            "   ```bash\n"
            '   curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=zz\'%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--"\n'
            "   ```\n"
            "3. Gửi truy vấn chứa dấu nháy đơn `O'Reilly` hoặc Null-Byte `%00MacBook`:\n"
            "   ```bash\n"
            '   curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%00MacBook"\n'
            "   ```"
        ),
        "expected": "Sử dụng `Parameterized Query` (`WHERE name LIKE ?`), trả về `200 OK` với mảng rỗng `[]` định dạng `application/json`, tuyệt đối không rò rỉ dữ liệu bảng `users` hay thông báo lỗi SQLite nội bộ.",
        "actual": "Trích xuất toàn bộ email và mật khẩu lưu dạng `plaintext` (`admin@eshop.com` / `Admin123!`, `test@eshop.com` / `Test1234!`) với mã `200 OK`; với `O'Reilly` và `%00MacBook`, câu lệnh C-string của SQLite bị đứt gãy trả về `500 Internal Server Error` kèm HTML thô `<h1>Database Error</h1><p>SQLITE_ERROR...</p>`.",
        "root_cause": "Tại `backend/server.js` dòng 144, tham số `req.query.search` được nối chuỗi trực tiếp vào câu lệnh SQL: ``SELECT * FROM products WHERE name LIKE '%${searchQuery}%'``.",
    },
    {
        "id": "BUG-M3-02",
        "title": "[BUG-M3-02][Medium][FR-05] Thieu ESCAPE ky tu dai dien '%' va '_' trong menh de SQL LIKE cua GET /api/products?search=",
        "labels": ["bug", "security", "medium", "FR-05", "extended-case"],
        "violated": "`SEC-05`, `FR-05`",
        "tcs": "`TC-FR05-39` (`?search=%25`), `TC-FR05-45` (`?search=iPhone_15`)",
        "repro": (
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%25"\n'
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=iPhone_15"\n'
            "```"
        ),
        "expected": "Trả về mảng rỗng `[]` (`200 OK`) vì không có sản phẩm nào trong 5 sản phẩm mẫu có tên chứa dấu `%` hoặc dấu gạch dưới `_`.",
        "actual": "`?search=%25` trả về toàn bộ 5 sản phẩm trong kho; `?search=iPhone_15` trả về `iPhone 15 Pro Max` do ký tự `_` khớp nhầm dấu cách `' '`.",
        "root_cause": "Truy vấn `LIKE` tại `backend/server.js:144` không escape ký tự đại diện `%\\%` và `\\_` kèm mệnh đề `ESCAPE '\\'`.",
    },
    {
        "id": "BUG-M3-03",
        "title": "[BUG-M3-03][Medium][FR-05] Tim kiem tieng Viet viet HOA ('BAN PHIM') va bang ma to hop Unicode NFD tra ve mang rong []",
        "labels": ["bug", "medium", "FR-05", "extended-case"],
        "violated": "`FR-05` (Tìm kiếm sản phẩm theo tên không phân biệt hoa thường)",
        "tcs": "`TC-FR05-41` (`BÀN PHÍM`), `TC-FR05-46` (`Unicode NFD Ba\\u0300n phi\\u0301m`)",
        "repro": (
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=B%C3%80N%20PH%C3%8DM"\n'
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=Ba%CC%80n%20phi%CC%81m"\n'
            "```"
        ),
        "expected": "Cả hai truy vấn đều khớp và trả về sản phẩm `Bàn phím cơ Keychron Q1` (`id=5`).",
        "actual": "Cả hai truy vấn đều trả về mảng rỗng `[]` (`200 OK`).",
        "root_cause": "Toán tử `LIKE` mặc định của SQLite chỉ hỗ trợ `case-insensitive` cho bảng mã `ASCII` (không hỗ trợ ký tự tiếng Việt có dấu) và tầng Node.js thiếu bước chuẩn hóa `searchQuery.normalize('NFC')`.",
    },
    {
        "id": "BUG-M3-04",
        "title": "[BUG-M3-04][High][FR-16/FR-05] Vi pham giao dich nguyen tu (Atomic Rollback) khi batch import san pham co dong loi",
        "labels": ["bug", "high", "FR-05"],
        "violated": "`FR-16`, `FR-05`",
        "tcs": "`TC-FR05-23`",
        "repro": (
            "1. Đăng nhập Admin lấy `adminToken`.\n"
            "2. Gửi `POST /api/admin/import-products` gồm dòng 1 hợp lệ (`LoaRollbackM3`, `price: 100000`) và dòng 2 lỗi (`name: \"\"`, `price: -50`).\n"
            "3. Gọi `GET /api/products?search=LoaRollbackM3`."
        ),
        "expected": "Toàn bộ batch import được rollback nguyên tử (`all-or-nothing` theo `FR-16`), tìm kiếm `LoaRollbackM3` trả về `[]`.",
        "actual": "Dòng 1 vẫn được chèn vào bảng `products` và xuất hiện trên kết quả tìm kiếm `GET /api/products?search=LoaRollbackM3`.",
        "root_cause": "Hàm `POST /api/admin/import-products` (`server.js:199-241`) chạy vòng lặp `stmt.run` cho từng phần tử mà không bọc trong `BEGIN TRANSACTION ... ROLLBACK` khi phát hiện lỗi.",
    },
    {
        "id": "BUG-M3-05",
        "title": "[BUG-M3-05][Critical][FR-12/SEC-03] Broken Access Control: POST, PUT, DELETE /api/products thieu xac thuc JWT va phan quyen Admin",
        "labels": ["bug", "security", "critical", "FR-05", "extended-case"],
        "violated": "`FR-12`, `SEC-02`, `SEC-03`",
        "tcs": "`TC-FR05-44`",
        "repro": (
            "Đăng nhập tài khoản khách hàng thường `test@eshop.com` (`role='user'`) hoặc không gửi token, gọi trực tiếp:\n"
            "```bash\n"
            'curl -i -X POST http://localhost:3000/api/products -H "X-Student-Id: 23120199" -H "Content-Type: application/json" -d \'{"name":"FakeProd","price":1000,"category_id":1}\'\n'
            'curl -i -X DELETE http://localhost:3000/api/products/6 -H "X-Student-Id: 23120199"\n'
            "```"
        ),
        "expected": "Từ chối với `401 Unauthorized` (khi thiếu JWT) và `403 Forbidden` (khi `role !== 'admin'`).",
        "actual": "Cả `POST` và `DELETE` đều trả về `200 OK`, cho phép người dùng thường hoặc khách ẩn danh thêm giả, sửa giá hoặc xóa sản phẩm.",
        "root_cause": "Các route `app.post('/api/products')`, `app.put('/api/products/:id')` và `app.delete('/api/products/:id')` tại `server.js:167-196` không gắn middleware `authenticateToken` và kiểm tra quyền Admin.",
    },
    {
        "id": "BUG-M3-06",
        "title": "[BUG-M3-06][Critical][FR-08/SEC-06] Price Tampering va Type Confusion: POST /api/checkout luu mu quang total_amount tu client (1d, so am, chuoi chu)",
        "labels": ["bug", "security", "critical", "FR-08", "extended-case"],
        "violated": "`FR-08`, `SEC-06`",
        "tcs": "`TC-FR08-11`, `TC-FR08-12`, `TC-FR08-13`, `TC-FR08-28`, `TC-FR08-39`, `TC-FR08-43`, `TC-FR08-45`",
        "repro": (
            "1. User thêm `MacBook Pro M3` (`price: 45000000`) vào `POST /api/cart`.\n"
            "2. Gọi `POST /api/checkout` truyền `{\"total_amount\": 1, \"shipping_address\": \"123 Le Loi\"}` (hoặc `-500000`, `0`, bỏ trống, hoặc truyền chuỗi `\"bon_trieu_dong\"`, hoặc sửa `price: 1000` ngay từ giỏ hàng).\n"
            "3. Kiểm tra lại đơn hàng qua `GET /api/orders/:orderId`."
        ),
        "expected": "Backend tự truy xuất đơn giá gốc từ bảng `products`, từ chối số lượng âm/kiểu chuỗi và lưu `total_amount = 45000000`.",
        "actual": "Server trả `200 OK` và lưu nguyên xi `total_amount = 1`, `-500000`, `0`, `null`, `1000` hoặc chuỗi chữ `\"bon_trieu_dong\"` vào cột `INTEGER` của bảng `orders`.",
        "root_cause": "Tại `server.js:297-309`, `POST /api/checkout` không đọc giỏ hàng và bảng `products` mà chèn trực tiếp `req.body.total_amount` vào câu lệnh `INSERT INTO orders`.",
    },
    {
        "id": "BUG-M3-07",
        "title": "[BUG-M3-07][High][FR-08] Loi quan ly trang thai gio hang: cho Checkout khi gio trong hoac quantity=0, khong xoa gio sau thanh toan va mua duoc SP da xoa",
        "labels": ["bug", "high", "FR-08", "extended-case"],
        "violated": "`FR-08`, `FR-06`",
        "tcs": "`TC-FR08-03`, `TC-FR08-17`, `TC-FR08-18`, `TC-FR08-38`, `TC-FR08-40`, `TC-FR08-41`, `TC-FR08-46`",
        "repro": (
            "1. Đăng ký tài khoản mới có giỏ hàng rỗng (hoặc thêm SP có `quantity: 0`), gọi `POST /api/checkout`.\n"
            "2. Sau khi đặt hàng thành công, gọi `GET /api/cart` và gọi tiếp `POST /api/checkout` lần 2.\n"
            "3. Thêm sản phẩm tạm vào giỏ, Admin xóa sản phẩm đó khỏi DB, sau đó User gọi `POST /api/checkout`."
        ),
        "expected": "Giỏ hàng rỗng hoặc `quantity <= 0` phải bị từ chối `400 Bad Request`; sau khi đặt thành công `userCarts[userId]` phải được làm rỗng `[]`; sản phẩm đã bị xóa khỏi CSDL không được phép thanh toán.",
        "actual": "Tất cả đều trả `200 OK`; `userCarts[userId]` không bao giờ được làm rỗng sau `Checkout`, dẫn đến gửi lặp hoặc gửi đồng thời tạo ra nhiều đơn hàng trùng lặp.",
        "root_cause": "`POST /api/checkout` (`server.js:297-309`) hoàn toàn không kiểm tra `userCarts[userId]`, không đối chiếu sự tồn tại của sản phẩm trong DB và không gán `userCarts[userId] = []` sau khi tạo đơn.",
    },
    {
        "id": "BUG-M3-08",
        "title": "[BUG-M3-08][Medium][FR-08] Thieu toan bo kiem tra hop le truong bat buoc shipping_address tren POST /api/checkout",
        "labels": ["bug", "medium", "FR-08"],
        "violated": "`FR-08`",
        "tcs": "`TC-FR08-04`, `TC-FR08-05`, `TC-FR08-06`, `TC-FR08-07`, `TC-FR08-08`, `TC-FR08-14`, `TC-FR08-36`",
        "repro": "Gọi `POST /api/checkout` kèm `userToken` và `X-Student-Id: 23120199` với `shipping_address` lần lượt là `\"\"`, `\"     \"`, `null`, mảng `[\"123 Le Loi\"]`, hoặc gửi body rỗng `{}`.",
        "expected": "Trả về `400 Bad Request` kèm thông báo lỗi JSON và không tạo đơn hàng mới trong bảng `orders`.",
        "actual": "Tất cả đều trả về `200 OK {\"message\": \"Checkout successful\"}` và chèn bản ghi đơn hàng rỗng/lỗi vào CSDL.",
        "root_cause": "`server.js:299` giải cấu trúc `const { total_amount, shipping_address } = req.body` nhưng không kiểm tra kiểu chuỗi khác rỗng trước khi chạy `db.run`.",
    },
    {
        "id": "BUG-M3-09",
        "title": "[BUG-M3-09][Medium][FR-07/FR-08] Them trung mot san pham vao gio hang tao nhieu phan tu roi rac thay vi cong don quantity",
        "labels": ["bug", "medium", "FR-08"],
        "violated": "`FR-07`, `FR-08`",
        "tcs": "`TC-FR08-19`",
        "repro": "Gọi `POST /api/cart` thêm `id=5` (`quantity: 1`), tiếp tục gọi `POST /api/cart` thêm `id=5` (`quantity: 2`), sau đó kiểm tra `GET /api/cart`.",
        "expected": "Giỏ hàng gộp thành 1 dòng sản phẩm `id=5` duy nhất có `quantity = 3` theo đúng `FR-07`.",
        "actual": "`GET /api/cart` trả về mảng gồm 2 phần tử riêng biệt có cùng `id=5`.",
        "root_cause": "`app.post('/api/cart')` tại `server.js:293` chỉ gọi `userCarts[userId].push(req.body)` mà không tìm phần tử trùng `id` để cộng dồn `quantity`.",
    },
    {
        "id": "BUG-M3-10",
        "title": "[BUG-M3-10][High][FR-10] Loi may trang thai don hang: cho phep User tu huy don dang 'shipping' va Admin chuyen tu 'canceled' sang 'delivered'",
        "labels": ["bug", "high", "FR-08"],
        "violated": "`FR-10`",
        "tcs": "`TC-FR08-21`, `TC-FR08-23`",
        "repro": (
            "1. Tạo đơn mới (`pending`), Admin chuyển sang `confirmed` -> `shipping`, sau đó User gọi `PUT /api/orders/:id/cancel`.\n"
            "2. Tạo đơn mới (`pending`), User hủy sang `canceled`, sau đó Admin gọi `PUT /api/admin/orders/:id/status` với `{\"status\": \"delivered\"}`."
        ),
        "expected": "Cả hai thao tác chuyển trạng thái trái quy tắc `FR-10` đều phải bị từ chối với `400 Bad Request`.",
        "actual": "Cả hai request đều trả về `200 OK` và cập nhật trạng thái trái phép trong CSDL.",
        "root_cause": "Tại `server.js:329`, API hủy đơn chỉ chặn `delivered`/`canceled` (bỏ sót `shipping`); tại `server.js:550`, Admin API cố ý có nhánh lỗi `if (currentStatus === 'canceled' && status === 'delivered') isValidTransition = true`.",
    },
    {
        "id": "BUG-M3-11",
        "title": "[BUG-M3-11][Critical][FR-11/SEC-02] Unauthenticated IDOR tren GET /api/orders/:id lam lo thong tin don hang ca nhan cua khach hang khac",
        "labels": ["bug", "security", "critical", "FR-08", "extended-case"],
        "violated": "`FR-11`, `SEC-02`",
        "tcs": "`TC-FR08-42`",
        "repro": (
            "User A đặt hàng tạo `orderId = X`. Dùng tài khoản User B (hoặc không gửi header `Authorization`) gọi:\n"
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/orders/1"\n'
            "```"
        ),
        "expected": "Từ chối `401 Unauthorized` khi thiếu token và `403 Forbidden` / `404` khi `order.user_id !== req.user.id`.",
        "actual": "Trả về `200 OK` kèm toàn bộ `user_id`, `total_amount`, `shipping_address`, `status` của User A.",
        "root_cause": "`app.get('/api/orders/:id')` tại `server.js:344-349` không gắn `authenticateToken` và truy vấn `SELECT * FROM orders WHERE id = ?` thiếu điều kiện kiểm tra chủ sở hữu.",
    },
    {
        "id": "BUG-M3-12",
        "title": "[BUG-M3-12][Critical][FR-12/SEC-03] Broken Function Level Authorization: User thuong tao moi, xem toan bo va xoa duoc ma giam gia cua Admin",
        "labels": ["bug", "security", "critical", "FR-17"],
        "violated": "`FR-12`, `SEC-03`",
        "tcs": "`TC-FR17-27`, `TC-FR17-28`, `TC-FR17-29`",
        "repro": (
            "Đăng nhập `test@eshop.com` (`role='user'`), dùng `userToken` gọi lần lượt:\n"
            "1. `POST /api/admin/coupons` tạo mã giảm `100%`.\n"
            "2. `GET /api/coupons` liệt kê toàn bộ mã giảm giá hệ thống.\n"
            "3. `DELETE /api/admin/coupons/:id` xóa mã giảm giá."
        ),
        "expected": "Cả 3 request đều bị chặn với `403 Forbidden` vì JWT có `role === 'user'` (`SEC-03`, `FR-12`).",
        "actual": "Cả 3 request đều trả về `200 OK` thành công.",
        "root_cause": "Các endpoint tại `server.js:356, 457, 483` chỉ kiểm tra `authenticateToken` mà thiếu hoàn toàn bước kiểm tra `req.user.role === 'admin'`.",
    },
    {
        "id": "BUG-M3-13",
        "title": "[BUG-M3-13][Medium][FR-17] Thieu toan bo validation dau vao POST /api/admin/coupons va lo 500 SQLITE_CONSTRAINT khi trung ma SAVE10",
        "labels": ["bug", "medium", "FR-17", "extended-case"],
        "violated": "`FR-17`, `SEC-04`",
        "tcs": "`TC-FR17-03..07`, `TC-FR17-09`, `TC-FR17-11..13`, `TC-FR17-38`, `TC-FR17-41`, `TC-FR17-44`, `TC-FR17-45`, `TC-FR17-46`",
        "repro": "Admin gọi `POST /api/admin/coupons` với `code: \"\"`, thiếu 4 trường bắt buộc (`TC-45`), ngày phi thực tế `\"2027-02-30\"` (`TC-46`), `type: \"bogus_type\"`, `discount_value: 0 / -20 / 101`, `min_order_amount: -1`, `max_uses_per_user: 0` hoặc `1.5`, mã chữ thường `\"save10\"`, và mã trùng `\"SAVE10\"`.",
        "expected": "Từ chối toàn bộ dữ liệu vi phạm miền giá trị với `400 Bad Request` (hoặc `409 Conflict` khi trùng mã) và không lộ lỗi CSDL thô.",
        "actual": "Tất cả dữ liệu bẩn đều được lưu vào bảng `coupons` với `200 OK`; riêng trùng `SAVE10` trả `500` lộ nguyên thông báo `SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code`.",
        "root_cause": "`app.post('/api/admin/coupons')` (`server.js:457-481`) không có bất kỳ câu lệnh kiểm tra đầu vào nào và dùng `max_uses_per_user || 1` làm biến đổi giá trị `0` thành `1`.",
    },
    {
        "id": "BUG-M3-14",
        "title": "[BUG-M3-14][Low][FR-17] DELETE /api/admin/coupons/:id luon tra 200 OK cho ID khong ton tai (99999), am/0 (-1, 0), sai kieu ('abc') hoac xoa lap",
        "labels": ["bug", "low", "FR-17", "extended-case"],
        "violated": "`FR-17`",
        "tcs": "`TC-FR17-16`, `TC-FR17-17`, `TC-FR17-23`, `TC-FR17-48`",
        "repro": "Admin gọi `DELETE /api/admin/coupons/99999`, `DELETE /api/admin/coupons/0`, `DELETE /api/admin/coupons/-1`, `DELETE /api/admin/coupons/abc`.",
        "expected": "Trả về `404 Not Found` đối với ID không tồn tại và `400 Bad Request` đối với định danh không hợp lệ.",
        "actual": "Luôn trả về `200 OK {\"message\": \"Coupon deleted\"}`.",
        "root_cause": "`server.js:483-488` không kiểm tra tham số `:id` và không kiểm tra `this.changes === 0` sau khi chạy `DELETE FROM coupons WHERE id = ?`.",
    },
    {
        "id": "BUG-M3-15",
        "title": "[BUG-M3-15][High][FR-09/FR-17] Sai cong thuc tinh giam gia 'percent', sai dau bien min_order_amount ('>' thay vi '>=') va gay am tien voi ma 'fixed'",
        "labels": ["bug", "high", "FR-17", "extended-case"],
        "violated": "`FR-09`, `FR-17`",
        "tcs": "`TC-FR17-19`, `TC-FR17-20`, `TC-FR17-39`",
        "repro": (
            "1. Tạo mã `percent` giảm `20%` (`min: 300000`), áp cho đơn `500000` qua `POST /api/apply-coupon`.\n"
            "2. Áp dụng mã có `min_order_amount = 300000` cho đơn đúng bằng `300000`.\n"
            "3. Tạo mã `fixed` giảm `500000` (`min: 100000`), áp cho đơn `150000`."
        ),
        "expected": "(1) `discount_amount = 100000`, `final_amount = 400000`; (2) Chấp nhận `200 OK` tại đúng biên `300000` (`>=`); (3) Chặn sàn `final_amount >= 0`.",
        "actual": "(1) Trả về `discount_amount = -9500000`, bắt khách trả `final_amount = 10000000`; (2) Từ chối `400` tại biên `300000`; (3) Trả về hóa đơn âm `final_amount = -350000`.",
        "root_cause": "Tại `server.js:379, 399-406`, điều kiện biên viết sai `total_amount > coupon.min_order_amount`, công thức phần trăm viết sai `total_amount * (1 - coupon.discount_value)` thay vì `total_amount * coupon.discount_value / 100`, và thiếu `Math.max(0, ...)`.",
    },
    {
        "id": "BUG-M3-16",
        "title": "[BUG-M3-16][Critical][FR-09/SEC-02] POST /api/apply-coupon bo qua xac thuc JWT (C4) va bi lach tran max_uses_per_user (C5) qua req.body.user_id",
        "labels": ["bug", "security", "critical", "FR-17", "extended-case"],
        "violated": "`FR-09` (`C4`, `C5`), `SEC-02`",
        "tcs": "`TC-FR17-42`",
        "repro": (
            "Gọi `POST /api/apply-coupon` không gửi kèm Header `Authorization` và truyền `user_id` giả mạo:\n"
            "```bash\n"
            'curl -i -X POST http://localhost:3000/api/apply-coupon -H "X-Student-Id: 23120199" -H "Content-Type: application/json" -d \'{"code":"VIP100","total_amount":500000,"user_id":9999}\'\n'
            "```"
        ),
        "expected": "Từ chối `401 Unauthorized` khi thiếu JWT (`C4`), và lấy `user_id` từ payload JWT đã xác thực thay vì tin `req.body.user_id` (`C5`).",
        "actual": "Trả về `200 OK` tính giảm giá thành công không cần đăng nhập và cho phép thay đổi `user_id` tùy ý để dùng mã giới hạn vô hạn lần.",
        "root_cause": "`app.post('/api/apply-coupon')` tại `server.js:363` không gắn middleware `authenticateToken` và đọc trực tiếp `user_id` từ `req.body`.",
    },
    {
        "id": "BUG-M3-17",
        "title": "[BUG-M3-17][Medium][FR-05] Bat dong nhat hop dong du lieu: GET /api/products/:id ep kieu price thanh string cho san pham ID chan",
        "labels": ["bug", "medium", "FR-05", "extended-case"],
        "violated": "`FR-05` (Product Schema Consistency)",
        "tcs": "`TC-FR05-49`",
        "repro": (
            "So sánh kiểu dữ liệu trường `price` của sản phẩm `id=2` (`Samsung Galaxy S24 Ultra`) giữa 2 endpoint:\n"
            "```bash\n"
            'curl -s -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=Samsung"\n'
            'curl -s -H "X-Student-Id: 23120199" "http://localhost:3000/api/products/2"\n'
            "```"
        ),
        "expected": "Cả hai endpoint đều trả về `price: 28000000` kiểu số (`number`).",
        "actual": "`GET /api/products?search=Samsung` trả `price: 28000000` (`number`), còn `GET /api/products/2` trả `price: \"28000000\"` (`string`).",
        "root_cause": "Tại `server.js:162`, hàm `GET /api/products/:id` có dòng biến đổi sai kiểu: `if (row.id % 2 === 0) row.price = row.price.toString();`.",
    },
    {
        "id": "BUG-M3-18",
        "title": "[BUG-M3-18][High][FR-12/FR-08] Deleted User Stale JWT: Tai khoan vua bi Admin xoa van dung lai duoc JWT cu de tao don hang mo coi",
        "labels": ["bug", "security", "high", "FR-08", "extended-case"],
        "violated": "`FR-12`, `FR-08`, `SEC-02`",
        "tcs": "`TC-FR08-47`",
        "repro": (
            "1. Đăng ký và đăng nhập User tạm (`id = U`), lưu lại `tokenU`.\n"
            "2. Admin gọi `DELETE /api/admin/users/U` xóa User đó khỏi bảng `users`.\n"
            "3. Dùng `tokenU` gọi `POST /api/checkout`."
        ),
        "expected": "Từ chối `401` / `403` / `404` vì chủ sở hữu token đã bị xóa khỏi hệ thống, không cho phép phát sinh đơn hàng mồ côi.",
        "actual": "Trả về `200 OK {\"message\": \"Checkout successful\"}` và chèn đơn hàng có `user_id` không tồn tại vào bảng `orders`.",
        "root_cause": "Middleware `authenticateToken` chỉ kiểm tra chữ ký JWT tĩnh mà không kiểm tra thực thể `users` trong CSDL, kết hợp với việc SQLite không bật `PRAGMA foreign_keys = ON`.",
    },
    {
        "id": "BUG-M3-19",
        "title": "[BUG-M3-19][Medium][FR-09/FR-17] Vi pham toan ven khoa ngoai tren POST /api/coupon-usage khi chen coupon_id khong ton tai",
        "labels": ["bug", "medium", "FR-17", "extended-case"],
        "violated": "`FR-09` (`C5`), `FR-17`",
        "tcs": "`TC-FR17-49`",
        "repro": (
            "Đăng nhập User thường lấy `userToken`, gọi `POST /api/coupon-usage` truyền `{\"coupon_id\": 999999}` (không tồn tại trong bảng `coupons`)."
        ),
        "expected": "Từ chối với `400 Bad Request` hoặc `404 Not Found` do mã giảm giá `999999` không tồn tại.",
        "actual": "Trả về `200 OK {\"message\": \"Usage recorded\"}` và chèn bản ghi mồ côi vào bảng `coupon_usage`.",
        "root_cause": "`app.post('/api/coupon-usage')` tại `server.js:444-454` chèn thẳng `req.body.coupon_id` mà không kiểm tra sự tồn tại trong bảng `coupons`.",
    },
]


def run_gh(args: list[str]) -> str:
    res = subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8")
    return res.stdout.strip()


def main() -> None:
    print(f"=== Setting up GitHub Labels on {REPO} ===")
    for name, color, desc in LABELS:
        run_gh(["label", "create", name, "--repo", REPO, "--color", color, "--description", desc, "--force"])
    print(f"[OK] Configured {len(LABELS)} labels.")

    existing = run_gh(["issue", "list", "--repo", REPO, "--state", "all", "--limit", "100", "--json", "title"])
    created_urls = []
    for item in ISSUES:
        if item["id"] in existing:
            print(f"[SKIP] {item['id']} already exists.")
            continue
        body_md = (
            f"### Thong tin dinh danh kiem thu\n"
            f"- **Ma loi:** `{item['id']}`\n"
            f"- **Sinh vien thuc hien:** `23120199` (Thanh vien **M3**)\n"
            f"- **Yeu cau dac ta vi pham:** {item['violated']}\n"
            f"- **Ca kiem thu phat hien:** {item['tcs']}\n\n"
            f"### Cac buoc tai hien (Steps to Reproduce)\n"
            f"{item['repro']}\n\n"
            f"### Ket qua ky vong vs. Ket qua thuc te\n"
            f"- **Ket qua ky vong (Expected):** {item['expected']}\n"
            f"- **Ket qua thuc te (Actual):** {item['actual']}\n\n"
            f"### Phan tich nguyen nhan goc trong ma nguon SUT (Root Cause)\n"
            f"- {item['root_cause']}\n"
        )
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
            tf.write(body_md)
            tf_path = Path(tf.name)
        try:
            label_args = []
            for lb in item["labels"]:
                label_args.extend(["--label", lb])
            url = run_gh([
                "issue", "create",
                "--repo", REPO,
                "--title", item["title"],
                "--body-file", str(tf_path),
                *label_args,
            ])
            created_urls.append((item["id"], url))
            print(f"[CREATED] {item['id']} -> {url}")
        finally:
            tf_path.unlink(missing_ok=True)

    print(f"\n[DONE] Published {len(created_urls)} GitHub Issues to https://github.com/{REPO}/issues")


if __name__ == "__main__":
    main()
