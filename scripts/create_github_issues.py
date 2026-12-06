#!/usr/bin/env python3
"""
Creates standardized labels and publishes or updates all 19 Genuine SUT Bugs (BUG-M3-01 .. BUG-M3-19)
for Member M3 (Student ID: 23120199) directly onto GitHub Issues via gh CLI using full Vietnamese diacritics.
Zero emoji characters are used.
"""

from __future__ import annotations

import json
import subprocess
import tempfile
from pathlib import Path

REPO = "HuynhDucThinh/Software-Testing-HW06"

LABELS = [
    ("bug", "d73a4a", "Lỗi phần mềm thực tế được tái hiện trên hệ thống EShop SUT"),
    ("security", "b60205", "Lỗ hổng bảo mật vi phạm đặc tả SEC-01..SEC-07 hoặc FR-12"),
    ("critical", "8b0000", "Mức độ Nghiêm trọng cao nhất (SQLi, vượt quyền RBAC, IDOR, thao túng giá)"),
    ("high", "d93f0b", "Mức độ Cao (lỗi nghiệp vụ cốt lõi hoặc máy trạng thái đơn hàng)"),
    ("medium", "fbca04", "Mức độ Trung bình (lỗi kiểm tra đầu vào, bảng mã hoặc hợp đồng dữ liệu)"),
    ("low", "0e8a16", "Mức độ Thấp (sai mã trạng thái phản hồi HTTP)"),
    ("extended-case", "1d76db", "Phát hiện hoặc mở rộng từ bộ ca kiểm thử nâng cao (TC-39..49)"),
    ("FR-05", "5319e7", "Pool A - API Danh sách và Tìm kiếm sản phẩm"),
    ("FR-08", "006b75", "Pool B - API Thanh toán và Vòng đời đơn hàng"),
    ("FR-17", "c2e0c6", "Pool C - API Quản trị mã giảm giá của Admin"),
]

ISSUES = [
    {
        "id": "BUG-M3-01",
        "title": "[BUG-M3-01][Critical][FR-05] Lỗ hổng SQL Injection và cắt chuỗi Null-Byte trên GET /api/products?search= làm lộ mật khẩu bảng users",
        "labels": ["bug", "security", "critical", "FR-05", "extended-case"],
        "violated": "`SEC-01`, `SEC-04`, `SEC-05`",
        "tcs": "`TC-FR05-25`, `TC-FR05-26`, `TC-FR05-27`, `TC-FR05-30`, `TC-FR05-48`",
        "repro": (
            "1. Khởi chạy máy chủ EShop Backend tại `http://localhost:3000`.\n"
            "2. Gửi truy vấn `UNION SELECT` trích xuất bảng `users`:\n"
            "   ```bash\n"
            '   curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=zz\'%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--"\n'
            "   ```\n"
            "3. Gửi truy vấn chứa dấu nháy đơn `O'Reilly` hoặc ký tự Null-Byte `%00MacBook`:\n"
            "   ```bash\n"
            '   curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%00MacBook"\n'
            "   ```"
        ),
        "expected": "Sử dụng truy vấn tham số hóa (`WHERE name LIKE ?`), trả về `200 OK` với mảng rỗng `[]` định dạng `application/json`, tuyệt đối không rò rỉ dữ liệu bảng `users` hay thông báo lỗi SQLite nội bộ.",
        "actual": "Trích xuất toàn bộ email và mật khẩu lưu dạng văn bản thuần (`admin@eshop.com` / `Admin123!`, `test@eshop.com` / `Test1234!`) với mã `200 OK`; với `O'Reilly` và `%00MacBook`, chuỗi C-string của SQLite bị ngắt đột ngột trả về `500 Internal Server Error` kèm HTML thô `<h1>Database Error</h1><p>SQLITE_ERROR...</p>`.",
        "root_cause": "Tại `backend/server.js` dòng 144, tham số `req.query.search` được nối chuỗi trực tiếp vào câu lệnh SQL: ``SELECT * FROM products WHERE name LIKE '%${searchQuery}%'``.",
    },
    {
        "id": "BUG-M3-02",
        "title": "[BUG-M3-02][Medium][FR-05] Thiếu xử lý thoát ký tự đại diện '%' và '_' trong mệnh đề SQL LIKE của GET /api/products?search=",
        "labels": ["bug", "security", "medium", "FR-05", "extended-case"],
        "violated": "`SEC-05`, `FR-05`",
        "tcs": "`TC-FR05-39` (`?search=%25`), `TC-FR05-45` (`?search=iPhone_15`)",
        "repro": (
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=%25"\n'
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=iPhone_15"\n'
            "```"
        ),
        "expected": "Trả về mảng rỗng `[]` (`200 OK`) vì không có sản phẩm nào trong 5 sản phẩm mẫu có tên chứa dấu phần trăm `%` hoặc dấu gạch dưới `_`.",
        "actual": "`?search=%25` trả về toàn bộ 5 sản phẩm trong kho; `?search=iPhone_15` trả về `iPhone 15 Pro Max` do ký tự `_` khớp nhầm dấu khoảng trắng `' '`.",
        "root_cause": "Truy vấn `LIKE` tại `backend/server.js:144` không thoát ký tự đại diện `\\%` và `\\_` kèm mệnh đề `ESCAPE '\\'`.",
    },
    {
        "id": "BUG-M3-03",
        "title": "[BUG-M3-03][Medium][FR-05] Tìm kiếm tiếng Việt viết HOA ('BÀN PHÍM') và bảng mã tổ hợp Unicode NFD trả về mảng rỗng []",
        "labels": ["bug", "medium", "FR-05", "extended-case"],
        "violated": "`FR-05` (Tìm kiếm sản phẩm theo tên không phân biệt chữ hoa chữ thường)",
        "tcs": "`TC-FR05-41` (`BÀN PHÍM`), `TC-FR05-46` (`Unicode NFD Ba\\u0300n phi\\u0301m`)",
        "repro": (
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=B%C3%80N%20PH%C3%8DM"\n'
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=Ba%CC%80n%20phi%CC%81m"\n'
            "```"
        ),
        "expected": "Cả hai truy vấn đều khớp và trả về sản phẩm `Bàn phím cơ Keychron Q1` (`id=5`).",
        "actual": "Cả hai truy vấn đều trả về mảng rỗng `[]` (`200 OK`).",
        "root_cause": "Toán tử `LIKE` mặc định của SQLite chỉ hỗ trợ không phân biệt hoa thường cho bảng mã `ASCII` (không hỗ trợ ký tự tiếng Việt có dấu) và tầng Node.js thiếu bước chuẩn hóa `searchQuery.normalize('NFC')`.",
    },
    {
        "id": "BUG-M3-04",
        "title": "[BUG-M3-04][High][FR-16/FR-05] Vi phạm tính nguyên tử giao dịch (Atomic Rollback) khi nhập hàng loạt sản phẩm có dòng dữ liệu lỗi",
        "labels": ["bug", "high", "FR-05"],
        "violated": "`FR-16`, `FR-05`",
        "tcs": "`TC-FR05-23`",
        "repro": (
            "1. Đăng nhập tài khoản Admin để lấy `adminToken`.\n"
            "2. Gửi `POST /api/admin/import-products` gồm dòng 1 hợp lệ (`LoaRollbackM3`, `price: 100000`) và dòng 2 lỗi (`name: \"\"`, `price: -50`).\n"
            "3. Gọi `GET /api/products?search=LoaRollbackM3` để kiểm tra cơ sở dữ liệu."
        ),
        "expected": "Toàn bộ tiến trình nhập hàng loạt phải được hoàn tác nguyên tử (`all-or-nothing` theo đặc tả `FR-16`), tìm kiếm `LoaRollbackM3` phải trả về `[]`.",
        "actual": "Dòng 1 vẫn được ghi vĩnh viễn vào bảng `products` và xuất hiện trên kết quả tìm kiếm `GET /api/products?search=LoaRollbackM3`.",
        "root_cause": "Hàm `POST /api/admin/import-products` (`server.js:199-241`) chạy vòng lặp `stmt.run` độc lập cho từng phần tử mà không bọc trong giao dịch `BEGIN TRANSACTION ... ROLLBACK` khi phát hiện dòng lỗi.",
    },
    {
        "id": "BUG-M3-05",
        "title": "[BUG-M3-05][Critical][FR-12/SEC-03] Hỏng kiểm soát truy cập: POST, PUT, DELETE /api/products thiếu xác thực JWT và phân quyền Admin",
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
        "actual": "Cả `POST` và `DELETE` đều trả về `200 OK`, cho phép người dùng thường hoặc khách ẩn danh tự ý thêm sản phẩm giả, sửa giá hoặc xóa sản phẩm trong danh mục.",
        "root_cause": "Các điểm cuối `app.post('/api/products')`, `app.put('/api/products/:id')` và `app.delete('/api/products/:id')` tại `server.js:167-196` không gắn tầng trung gian `authenticateToken` và không kiểm tra quyền Admin.",
    },
    {
        "id": "BUG-M3-06",
        "title": "[BUG-M3-06][Critical][FR-08/SEC-06] Thao túng giá và nhầm lẫn kiểu dữ liệu: POST /api/checkout lưu mù quáng total_amount từ phía client",
        "labels": ["bug", "security", "critical", "FR-08", "extended-case"],
        "violated": "`FR-08`, `SEC-06`",
        "tcs": "`TC-FR08-11`, `TC-FR08-12`, `TC-FR08-13`, `TC-FR08-28`, `TC-FR08-39`, `TC-FR08-43`, `TC-FR08-45`",
        "repro": (
            "1. Người dùng thêm `MacBook Pro M3` (`price: 45000000`) vào giỏ qua `POST /api/cart`.\n"
            "2. Gọi `POST /api/checkout` truyền `{\"total_amount\": 1, \"shipping_address\": \"123 Lê Lợi, Quận 1\"}` (hoặc `-500000`, `0`, bỏ trống, truyền chuỗi chữ `\"bon_trieu_dong\"`, hoặc sửa `price: 1000` ngay từ giỏ hàng).\n"
            "3. Đối chiếu đơn hàng vừa tạo qua `GET /api/orders/:orderId`."
        ),
        "expected": "Máy chủ phải tự truy xuất đơn giá gốc từ bảng `products`, từ chối số lượng âm hoặc sai kiểu dữ liệu và lưu chính xác `total_amount = 45000000`.",
        "actual": "Máy chủ trả `200 OK` và lưu nguyên giá trị giả mạo `total_amount = 1`, `-500000`, `0`, `null`, `1000` hoặc chuỗi chữ `\"bon_trieu_dong\"` vào cột `INTEGER` của bảng `orders`.",
        "root_cause": "Tại `server.js:297-309`, `POST /api/checkout` không đọc giỏ hàng và bảng `products` mà ghi trực tiếp `req.body.total_amount` vào câu lệnh `INSERT INTO orders`.",
    },
    {
        "id": "BUG-M3-07",
        "title": "[BUG-M3-07][High][FR-08] Lỗi quản lý trạng thái giỏ hàng: cho phép thanh toán khi giỏ trống hoặc quantity=0, không xóa giỏ sau đặt hàng và mua được sản phẩm đã xóa",
        "labels": ["bug", "high", "FR-08", "extended-case"],
        "violated": "`FR-08`, `FR-06`",
        "tcs": "`TC-FR08-03`, `TC-FR08-17`, `TC-FR08-18`, `TC-FR08-38`, `TC-FR08-40`, `TC-FR08-41`, `TC-FR08-46`",
        "repro": (
            "1. Đăng ký tài khoản mới có giỏ hàng rỗng (hoặc thêm sản phẩm có `quantity: 0`), gọi `POST /api/checkout`.\n"
            "2. Sau khi đặt hàng thành công, gọi `GET /api/cart` và gọi tiếp `POST /api/checkout` lần thứ hai.\n"
            "3. Thêm sản phẩm tạm vào giỏ, Admin xóa sản phẩm đó khỏi cơ sở dữ liệu, sau đó người dùng gọi `POST /api/checkout`."
        ),
        "expected": "Giỏ hàng rỗng hoặc `quantity <= 0` phải bị từ chối với `400 Bad Request`; sau khi đặt hàng thành công `userCarts[userId]` phải được làm rỗng `[]`; sản phẩm đã xóa khỏi cơ sở dữ liệu không được phép thanh toán.",
        "actual": "Tất cả trường hợp đều trả về `200 OK`; `userCarts[userId]` không bao giờ được làm rỗng sau khi thanh toán, dẫn đến gửi lặp hoặc gửi đồng thời tạo ra hàng loạt đơn hàng trùng lặp.",
        "root_cause": "`POST /api/checkout` (`server.js:297-309`) hoàn toàn không kiểm tra `userCarts[userId]`, không đối chiếu sự tồn tại của sản phẩm trong bảng `products` và không gán `userCarts[userId] = []` sau khi tạo đơn.",
    },
    {
        "id": "BUG-M3-08",
        "title": "[BUG-M3-08][Medium][FR-08] Thiếu toàn bộ kiểm tra tính hợp lệ cho trường bắt buộc shipping_address trên POST /api/checkout",
        "labels": ["bug", "medium", "FR-08"],
        "violated": "`FR-08`",
        "tcs": "`TC-FR08-04`, `TC-FR08-05`, `TC-FR08-06`, `TC-FR08-07`, `TC-FR08-08`, `TC-FR08-14`, `TC-FR08-36`",
        "repro": "Gọi `POST /api/checkout` kèm `userToken` và `X-Student-Id: 23120199` với `shipping_address` lần lượt là chuỗi rỗng `\"\"`, toàn khoảng trắng `\"     \"`, `null`, kiểu mảng `[\"123 Lê Lợi\"]`, hoặc gửi thân yêu cầu rỗng `{}`.",
        "expected": "Trả về `400 Bad Request` kèm thông báo lỗi JSON và không tạo đơn hàng mới trong bảng `orders`.",
        "actual": "Tất cả đều trả về `200 OK {\"message\": \"Checkout successful\"}` và chèn bản ghi đơn hàng thiếu địa chỉ giao hàng vào cơ sở dữ liệu.",
        "root_cause": "`server.js:299` giải cấu trúc `const { total_amount, shipping_address } = req.body` nhưng không kiểm tra kiểu chuỗi khác rỗng trước khi thực thi `db.run`.",
    },
    {
        "id": "BUG-M3-09",
        "title": "[BUG-M3-09][Medium][FR-07/FR-08] Thêm trùng một sản phẩm vào giỏ hàng tạo nhiều phần tử rời rạc thay vì cộng dồn số lượng quantity",
        "labels": ["bug", "medium", "FR-08"],
        "violated": "`FR-07`, `FR-08`",
        "tcs": "`TC-FR08-19`",
        "repro": "Gọi `POST /api/cart` thêm sản phẩm `id=5` (`quantity: 1`), tiếp tục gọi `POST /api/cart` thêm `id=5` (`quantity: 2`), sau đó kiểm tra lại qua `GET /api/cart`.",
        "expected": "Giỏ hàng phải gộp thành 1 dòng sản phẩm `id=5` duy nhất có tổng số lượng `quantity = 3` theo đúng đặc tả `FR-07`.",
        "actual": "`GET /api/cart` trả về mảng gồm 2 phần tử riêng biệt có cùng `id=5`.",
        "root_cause": "`app.post('/api/cart')` tại `server.js:293` chỉ gọi `userCarts[userId].push(req.body)` mà không kiểm tra phần tử trùng `id` để cộng dồn `quantity`.",
    },
    {
        "id": "BUG-M3-10",
        "title": "[BUG-M3-10][High][FR-10] Lỗi máy trạng thái đơn hàng: cho phép khách hủy đơn đang giao ('shipping') và Admin chuyển đơn đã hủy ('canceled') sang đã giao ('delivered')",
        "labels": ["bug", "high", "FR-08"],
        "violated": "`FR-10`",
        "tcs": "`TC-FR08-21`, `TC-FR08-23`",
        "repro": (
            "1. Tạo đơn hàng mới (`pending`), Admin chuyển trạng thái sang `confirmed` -> `shipping`, sau đó khách hàng gọi `PUT /api/orders/:id/cancel`.\n"
            "2. Tạo đơn hàng mới (`pending`), khách hàng hủy sang `canceled`, sau đó Admin gọi `PUT /api/admin/orders/:id/status` với `{\"status\": \"delivered\"}`."
        ),
        "expected": "Cả hai thao tác chuyển trạng thái vi phạm quy tắc vòng đời `FR-10` đều phải bị từ chối với `400 Bad Request`.",
        "actual": "Cả hai yêu cầu đều trả về `200 OK` và cập nhật trạng thái trái phép trong cơ sở dữ liệu.",
        "root_cause": "Tại `server.js:329`, API hủy đơn chỉ chặn trạng thái `delivered`/`canceled` (bỏ sót `shipping`); tại `server.js:550`, API của Admin tồn tại nhánh điều kiện sai `if (currentStatus === 'canceled' && status === 'delivered') isValidTransition = true`.",
    },
    {
        "id": "BUG-M3-11",
        "title": "[BUG-M3-11][Critical][FR-11/SEC-02] Lỗ hổng IDOR không cần xác thực trên GET /api/orders/:id làm lộ thông tin đơn hàng cá nhân của khách hàng khác",
        "labels": ["bug", "security", "critical", "FR-08", "extended-case"],
        "violated": "`FR-11`, `SEC-02`",
        "tcs": "`TC-FR08-42`",
        "repro": (
            "Người dùng A đặt hàng tạo `orderId = X`. Dùng tài khoản Người dùng B (hoặc không gửi kèm Header `Authorization`) gọi:\n"
            "```bash\n"
            'curl -i -H "X-Student-Id: 23120199" "http://localhost:3000/api/orders/1"\n'
            "```"
        ),
        "expected": "Từ chối với `401 Unauthorized` khi thiếu JWT và `403 Forbidden` (hoặc `404 Not Found`) khi `order.user_id !== req.user.id`.",
        "actual": "Trả về `200 OK` kèm toàn bộ thông tin nhạy cảm `user_id`, `total_amount`, `shipping_address`, `status` trong đơn hàng của Người dùng A.",
        "root_cause": "`app.get('/api/orders/:id')` tại `server.js:344-349` không gắn `authenticateToken` và câu truy vấn `SELECT * FROM orders WHERE id = ?` không kiểm tra quyền sở hữu đơn hàng.",
    },
    {
        "id": "BUG-M3-12",
        "title": "[BUG-M3-12][Critical][FR-12/SEC-03] Lỗi phân quyền mức chức năng: Người dùng thường tự tạo mới, xem toàn bộ và xóa được mã giảm giá của Admin",
        "labels": ["bug", "security", "critical", "FR-17"],
        "violated": "`FR-12`, `SEC-03`",
        "tcs": "`TC-FR17-27`, `TC-FR17-28`, `TC-FR17-29`",
        "repro": (
            "Đăng nhập tài khoản khách hàng thường `test@eshop.com` (`role='user'`), dùng `userToken` gọi lần lượt:\n"
            "1. `POST /api/admin/coupons` để tự tạo mã giảm giá `100%`.\n"
            "2. `GET /api/coupons` để liệt kê toàn bộ mã giảm giá nội bộ của hệ thống.\n"
            "3. `DELETE /api/admin/coupons/:id` để xóa mã giảm giá bất kỳ."
        ),
        "expected": "Cả 3 yêu cầu đều phải bị chặn với `403 Forbidden` vì JWT có vai trò `role === 'user'` (`SEC-03`, `FR-12`).",
        "actual": "Cả 3 yêu cầu đều trả về `200 OK` và thực thi thành công.",
        "root_cause": "Các điểm cuối tại `server.js:356, 457, 483` chỉ gắn `authenticateToken` mà thiếu hoàn toàn bước kiểm tra vai trò `req.user.role === 'admin'`.",
    },
    {
        "id": "BUG-M3-13",
        "title": "[BUG-M3-13][Medium][FR-17] Thiếu kiểm tra dữ liệu đầu vào trên POST /api/admin/coupons và lộ lỗi 500 SQLITE_CONSTRAINT khi trùng mã SAVE10",
        "labels": ["bug", "medium", "FR-17", "extended-case"],
        "violated": "`FR-17`, `SEC-04`",
        "tcs": "`TC-FR17-03..07`, `TC-FR17-09`, `TC-FR17-11..13`, `TC-FR17-38`, `TC-FR17-41`, `TC-FR17-44`, `TC-FR17-45`, `TC-FR17-46`",
        "repro": "Admin gọi `POST /api/admin/coupons` với `code: \"\"`, thiếu 4 trường bắt buộc (`TC-45`), ngày phi thực tế `\"2027-02-30\"` (`TC-46`), `type: \"bogus_type\"`, `discount_value: 0 / -20 / 101`, `min_order_amount: -1`, `max_uses_per_user: 0` hoặc số thực `1.5`, mã chữ thường `\"save10\"`, và mã trùng `\"SAVE10\"`.",
        "expected": "Từ chối toàn bộ dữ liệu vi phạm miền giá trị với `400 Bad Request` (hoặc `409 Conflict` khi trùng mã) và không làm lộ thông báo lỗi SQLite thô.",
        "actual": "Toàn bộ dữ liệu không hợp lệ đều được ghi vào bảng `coupons` với `200 OK`; riêng trường hợp trùng mã `SAVE10` trả về `500 Internal Server Error` làm lộ nguyên văn lỗi `SQLITE_CONSTRAINT: UNIQUE constraint failed: coupons.code`.",
        "root_cause": "`app.post('/api/admin/coupons')` (`server.js:457-481`) không có bất kỳ câu lệnh kiểm tra đầu vào nào và dùng toán tử `max_uses_per_user || 1` khiến giá trị `0` bị tự động đổi thành `1`.",
    },
    {
        "id": "BUG-M3-14",
        "title": "[BUG-M3-14][Low][FR-17] DELETE /api/admin/coupons/:id luôn trả về 200 OK cho ID không tồn tại (99999), âm hoặc bằng 0 (-1, 0), sai kiểu ('abc') và xóa lặp",
        "labels": ["bug", "low", "FR-17", "extended-case"],
        "violated": "`FR-17`",
        "tcs": "`TC-FR17-16`, `TC-FR17-17`, `TC-FR17-23`, `TC-FR17-48`",
        "repro": "Admin gọi lần lượt `DELETE /api/admin/coupons/99999`, `DELETE /api/admin/coupons/0`, `DELETE /api/admin/coupons/-1`, `DELETE /api/admin/coupons/abc`.",
        "expected": "Trả về `404 Not Found` đối với mã định danh không tồn tại và `400 Bad Request` đối với định dạng tham số không hợp lệ.",
        "actual": "Luôn trả về `200 OK {\"message\": \"Coupon deleted\"}` trong mọi trường hợp.",
        "root_cause": "`server.js:483-488` không kiểm tra định dạng tham số `:id` và không kiểm tra `this.changes === 0` sau khi thực thi câu lệnh `DELETE FROM coupons WHERE id = ?`.",
    },
    {
        "id": "BUG-M3-15",
        "title": "[BUG-M3-15][High][FR-09/FR-17] Sai công thức tính giảm giá theo phần trăm ('percent'), sai dấu biên min_order_amount ('>' thay vì '>=') và làm âm hóa đơn với mã 'fixed'",
        "labels": ["bug", "high", "FR-17", "extended-case"],
        "violated": "`FR-09`, `FR-17`",
        "tcs": "`TC-FR17-19`, `TC-FR17-20`, `TC-FR17-39`",
        "repro": (
            "1. Tạo mã loại `percent` giảm `20%` (`min_order_amount: 300000`), áp dụng cho đơn hàng `500000` qua `POST /api/apply-coupon`.\n"
            "2. Áp dụng mã có `min_order_amount = 300000` cho đơn hàng đúng bằng giá trị biên `300000`.\n"
            "3. Tạo mã loại `fixed` giảm `500000` (`min_order_amount: 100000`), áp dụng cho đơn hàng `150000`."
        ),
        "expected": "(1) `discount_amount = 100000`, `final_amount = 400000`; (2) Chấp nhận `200 OK` tại đúng giá trị biên `300000` (`>=`); (3) Chặn sàn `final_amount >= 0`.",
        "actual": "(1) Trả về `discount_amount = -9500000`, buộc khách trả `final_amount = 10000000`; (2) Từ chối `400 Bad Request` tại biên `300000`; (3) Trả về tổng tiền hóa đơn bị âm `final_amount = -350000`.",
        "root_cause": "Tại `server.js:379, 399-406`, điều kiện biên viết sai thành `total_amount > coupon.min_order_amount`, công thức phần trăm viết sai thành `total_amount * (1 - coupon.discount_value)` thay vì `total_amount * coupon.discount_value / 100`, và thiếu hàm chặn dưới `Math.max(0, ...)`.",
    },
    {
        "id": "BUG-M3-16",
        "title": "[BUG-M3-16][Critical][FR-09/SEC-02] POST /api/apply-coupon bỏ qua xác thực JWT (C4) và bị vượt giới hạn max_uses_per_user (C5) qua req.body.user_id",
        "labels": ["bug", "security", "critical", "FR-17", "extended-case"],
        "violated": "`FR-09` (`C4`, `C5`), `SEC-02`",
        "tcs": "`TC-FR17-42`",
        "repro": (
            "Gọi `POST /api/apply-coupon` không gửi kèm Header `Authorization` và truyền `user_id` giả mạo trong thân yêu cầu:\n"
            "```bash\n"
            'curl -i -X POST http://localhost:3000/api/apply-coupon -H "X-Student-Id: 23120199" -H "Content-Type: application/json" -d \'{"code":"VIP100","total_amount":500000,"user_id":9999}\'\n'
            "```"
        ),
        "expected": "Từ chối `401 Unauthorized` khi thiếu JWT (`C4`), đồng thời trích xuất `user_id` trực tiếp từ JWT đã xác thực thay vì tin tưởng `req.body.user_id` (`C5`).",
        "actual": "Trả về `200 OK` tính giảm giá thành công không cần đăng nhập và cho phép kẻ tấn công đổi `user_id` tùy ý để sử dụng mã giới hạn số lần vô hạn.",
        "root_cause": "`app.post('/api/apply-coupon')` tại `server.js:363` không gắn tầng trung gian `authenticateToken` và đọc trực tiếp `user_id` từ `req.body`.",
    },
    {
        "id": "BUG-M3-17",
        "title": "[BUG-M3-17][Medium][FR-05] Bất đồng nhất hợp đồng dữ liệu: GET /api/products/:id ép kiểu trường price thành chuỗi ký tự đối với sản phẩm có ID chẵn",
        "labels": ["bug", "medium", "FR-05", "extended-case"],
        "violated": "`FR-05` (Tính nhất quán lược đồ dữ liệu sản phẩm)",
        "tcs": "`TC-FR05-49`",
        "repro": (
            "So sánh kiểu dữ liệu trường `price` của sản phẩm `id=2` (`Samsung Galaxy S24 Ultra`) giữa hai điểm cuối:\n"
            "```bash\n"
            'curl -s -H "X-Student-Id: 23120199" "http://localhost:3000/api/products?search=Samsung"\n'
            'curl -s -H "X-Student-Id: 23120199" "http://localhost:3000/api/products/2"\n'
            "```"
        ),
        "expected": "Cả hai điểm cuối đều phải trả về `price: 28000000` dưới dạng kiểu số (`number`).",
        "actual": "`GET /api/products?search=Samsung` trả về `price: 28000000` (`number`), trong khi `GET /api/products/2` trả về `price: \"28000000\"` (`string`).",
        "root_cause": "Tại `server.js:162`, hàm xử lý `GET /api/products/:id` chứa dòng biến đổi sai kiểu dữ liệu: `if (row.id % 2 === 0) row.price = row.price.toString();`.",
    },
    {
        "id": "BUG-M3-18",
        "title": "[BUG-M3-18][High][FR-12/FR-08] Mã JWT cũ của tài khoản vừa bị Admin xóa vẫn tiếp tục gọi POST /api/checkout tạo ra đơn hàng mồ côi",
        "labels": ["bug", "security", "high", "FR-08", "extended-case"],
        "violated": "`FR-12`, `FR-08`, `SEC-02`",
        "tcs": "`TC-FR08-47`",
        "repro": (
            "1. Đăng ký và đăng nhập tài khoản người dùng tạm (`id = U`), lưu lại `tokenU`.\n"
            "2. Admin gọi `DELETE /api/admin/users/U` để xóa người dùng đó khỏi bảng `users`.\n"
            "3. Dùng lại `tokenU` vừa lưu gọi `POST /api/checkout`."
        ),
        "expected": "Từ chối với `401 Unauthorized` / `403 Forbidden` / `404 Not Found` vì chủ sở hữu token đã bị xóa khỏi hệ thống, không cho phép phát sinh đơn hàng mồ côi.",
        "actual": "Trả về `200 OK {\"message\": \"Checkout successful\"}` và chèn bản ghi đơn hàng mang `user_id` không còn tồn tại vào bảng `orders`.",
        "root_cause": "Tầng trung gian `authenticateToken` chỉ kiểm tra chữ ký JWT tĩnh mà không đối chiếu sự tồn tại của người dùng trong bảng `users`, kết hợp với việc SQLite chưa bật `PRAGMA foreign_keys = ON`.",
    },
    {
        "id": "BUG-M3-19",
        "title": "[BUG-M3-19][Medium][FR-09/FR-17] Vi phạm toàn vẹn khóa ngoại trên POST /api/coupon-usage khi chèn mã định danh coupon_id không tồn tại",
        "labels": ["bug", "medium", "FR-17", "extended-case"],
        "violated": "`FR-09` (`C5`), `FR-17`",
        "tcs": "`TC-FR17-49`",
        "repro": (
            "Đăng nhập tài khoản người dùng thường lấy `userToken`, gọi `POST /api/coupon-usage` truyền `{\"coupon_id\": 999999}` (không tồn tại trong bảng `coupons`)."
        ),
        "expected": "Từ chối với `400 Bad Request` hoặc `404 Not Found` do mã giảm giá có định danh `999999` không tồn tại.",
        "actual": "Trả về `200 OK {\"message\": \"Usage recorded\"}` và chèn bản ghi mồ côi vào bảng `coupon_usage`.",
        "root_cause": "`app.post('/api/coupon-usage')` tại `server.js:444-454` chèn trực tiếp `req.body.coupon_id` mà không kiểm tra sự tồn tại của mã giảm giá trong bảng `coupons`.",
    },
]


def run_gh(args: list[str]) -> str:
    res = subprocess.run(["gh", *args], check=True, capture_output=True, text=True, encoding="utf-8")
    return res.stdout.strip()


def build_body(item: dict) -> str:
    img_url = f"https://github.com/{REPO}/blob/main/postman/evidence_screenshots/issues/{item['id']}.png?raw=true"
    return (
        f"### Thông tin định danh kiểm thử\n"
        f"- **Mã lỗi:** `{item['id']}`\n"
        f"- **Sinh viên thực hiện:** `23120199` (Thành viên **M3**)\n"
        f"- **Yêu cầu đặc tả vi phạm:** {item['violated']}\n"
        f"- **Ca kiểm thử phát hiện:** {item['tcs']}\n\n"
        f"### Các bước tái hiện lỗi (Steps to Reproduce)\n"
        f"{item['repro']}\n\n"
        f"### Kết quả kỳ vọng và Kết quả thực tế\n"
        f"- **Kết quả kỳ vọng (Expected):** {item['expected']}\n"
        f"- **Kết quả thực tế (Actual):** {item['actual']}\n\n"
        f"### Phân tích nguyên nhân gốc trong mã nguồn SUT (Root Cause)\n"
        f"- {item['root_cause']}\n\n"
        f"### Ảnh chụp minh chứng thực thi (Execution Screenshot — X-Student-Id: 23120199)\n"
        f"![Minh chứng thực thi {item['id']}]({img_url})\n"
    )


def main() -> None:
    print(f"=== Cập nhật nhãn phân loại (Labels) trên {REPO} ===")
    for name, color, desc in LABELS:
        run_gh(["label", "create", name, "--repo", REPO, "--color", color, "--description", desc, "--force"])
    print(f"[OK] Đã cấu hình {len(LABELS)} nhãn phân loại.")

    raw_existing = run_gh(["issue", "list", "--repo", REPO, "--state", "all", "--limit", "100", "--json", "number,title"])
    existing_items = json.loads(raw_existing)
    id_to_number: dict[str, int] = {}
    for ex in existing_items:
        for item in ISSUES:
            if f"[{item['id']}]" in ex["title"] or item["id"] in ex["title"]:
                id_to_number[item["id"]] = ex["number"]

    updated_count = 0
    created_count = 0
    for item in ISSUES:
        body_md = build_body(item)
        with tempfile.NamedTemporaryFile("w", suffix=".md", encoding="utf-8", delete=False) as tf:
            tf.write(body_md)
            tf_path = Path(tf.name)
        try:
            if item["id"] in id_to_number:
                num = id_to_number[item["id"]]
                run_gh([
                    "issue", "edit", str(num),
                    "--repo", REPO,
                    "--title", item["title"],
                    "--body-file", str(tf_path),
                ])
                updated_count += 1
                print(f"[UPDATED] #{num} ({item['id']}) -> {item['title']}")
            else:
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
                created_count += 1
                print(f"[CREATED] {item['id']} -> {url}")
        finally:
            tf_path.unlink(missing_ok=True)

    print(f"\n[DONE] Đã cập nhật {updated_count} và tạo mới {created_count} GitHub Issues tại https://github.com/{REPO}/issues")


if __name__ == "__main__":
    main()
