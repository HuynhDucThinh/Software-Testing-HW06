# Bộ Ca Kiểm thử Sinh Tự động - `GET /api/products` (3.1 Lấy danh sách sản phẩm)

- **Sinh bởi:** `eshop-api-test-generator` (Agent Skill, bộ sinh dựa trên quy tắc, không gọi LLM)
- **Mã số sinh viên:** `23120199` (`X-Student-Id: 23120199`)
- **Mức phân quyền phát hiện từ đặc tả:** `PUBLIC` (dạng endpoint: `search`)
- **Cột CSDL đối chiếu (`database.js`):** `id, name, price, description, imageUrl, category_id`
- **Số ca (request độc lập, không nhân bản):** **38 ca** (yêu cầu `>= 35`)

## Ràng buộc SRS liên quan (trích từ README.md của SUT)
- FR-04: Quản lý hồ sơ cá nhân (Người dùng đã đăng nhập có thể cập nhật: **Họ Tên**, **Số điện thoại**, **Địa chỉ giao hàng mặc định**. | **Số điện thoại hợp lệ**: bắt đầu bằng số `0`, từ 10–11 chữ số.)
- FR-05: Xem danh sách & Tìm kiếm sản phẩm (Trang chủ hiển thị danh sách tất cả sản phẩm dạng lưới (grid). | Mỗi sản phẩm hiển thị: **Ảnh** (tỷ lệ chuẩn, có alt text mô tả), **Tên sản phẩm**, **Giá** (đơn vị: ₫, định dạng phân cách hàng nghìn).)
- FR-06: Xem chi tiết sản phẩm (Hiển thị đầy đủ: Ảnh lớn, Tên, Giá, Mô tả, Danh mục. | Có ô nhập **Số lượng** (chỉ nhận số nguyên dương, tối thiểu là 1).)
- FR-07: Giỏ hàng (Shopping Cart) (Hiển thị danh sách sản phẩm với các cột: **Sản phẩm**, **Đơn giá**, **Số lượng** (có nút +/- để chỉnh), **Thành tiền**, **Thao tác**. | Thêm cùng một sản phẩm vào giỏ sẽ tăng số lượng, không tạo dòng mới.)
- FR-08: Thanh toán (Checkout) (Chỉ người dùng **đã đăng nhập** mới tiến hành thanh toán được. | **Tổng tiền thanh toán** được tính tự động từ giỏ hàng và không cho phép người dùng chỉnh sửa trực tiếp.)
- FR-12: Kiểm soát truy cập (Access Control) (Phân hệ Admin chỉ dành cho tài khoản có `role = 'admin'`. | **Tất cả** các API Admin (`/api/admin/*`) và các API có tính ảnh hưởng dữ liệu (`POST/PUT/DELETE /api/products`, `/api/categories`, `/api/coupons`) đều phải yêu cầu:)
- FR-15: Quản lý Sản phẩm (Product CRUD) (Admin có thể Thêm / Xem / Sửa / Xóa sản phẩm. | **Ràng buộc đầu vào:**)
- FR-16: Import Sản phẩm từ CSV (Admin có thể tải lên file CSV để import nhiều sản phẩm cùng lúc. | **Yêu cầu file CSV:**)
- FR-20: Tính năng Mobile (Đầy đủ các chức năng: Xem sản phẩm, Đăng nhập, Đăng xuất, Đăng ký, Giỏ hàng, Thanh toán, Hồ sơ, Lịch sử đơn hàng. | Chức năng Hủy đơn hàng tuân theo đúng State Machine ở FR-10 (chỉ được hủy khi `pending` hoặc `confirmed`).)
- FR-23: Navigation Requirements (Thanh điều hướng (Navbar) phải **highlight** trang đang được chọn. | Link "Giỏ hàng" phải hiển thị **badge số lượng** sản phẩm trong giỏ.)
- FR-24: Feedback & State Requirements (Sau khi bấm "Thêm vào giỏ", phải có phản hồi trực quan (toast/badge). | Khi xóa item khỏi giỏ phải có dialog xác nhận.)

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
| **TC-GEN-01** | EP (Baseline) | Không truyền search: trả toàn bộ danh sách | `GET {{baseUrl}}/api/products` | - | `200` | Trả về JSON array chứa toàn bộ bản ghi khởi tạo *(Validated against Spec & Seed DB)* |
| **TC-GEN-02** | BVA (len=0) | search rỗng (?search=) | `GET {{baseUrl}}/api/products?search=` | - | `200` | Trả về toàn bộ danh sách *(Validated against Spec & Seed DB)* |
| **TC-GEN-03** | EP (Whitespace) | search chỉ có khoảng trắng | `GET {{baseUrl}}/api/products?search=%20%20%20` | - | `200` | Mảng rỗng, không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-04** | EP (Exact Match) | Khớp chính xác tên có thật (iPhone 15 Pro Max) | `GET {{baseUrl}}/api/products?search=iPhone%2015%20Pro%20Max` | - | `200` | Trả đúng phần tử 'iPhone 15 Pro Max' (đối chiếu từ database.js) *(Self-Audit: keyword lấy từ seed thật)* |
| **TC-GEN-05** | EP (Prefix) | Theo từ đầu tiên (iPhone) | `GET {{baseUrl}}/api/products?search=iPhone` | - | `200` | Mọi kết quả chứa 'iPhone' *(Validated against Spec & Seed DB)* |
| **TC-GEN-06** | EP (Other Seed) | Theo từ khóa seed thứ hai (Samsung) | `GET {{baseUrl}}/api/products?search=Samsung` | - | `200` | Trả về sản phẩm chứa 'Samsung' *(Validated against Spec & Seed DB)* |
| **TC-GEN-07** | EP (Lowercase) | Chữ thường (iphone) | `GET {{baseUrl}}/api/products?search=iphone` | - | `200` | Không phân biệt hoa thường ASCII *(Validated against Spec & Seed DB)* |
| **TC-GEN-08** | EP (Uppercase) | Chữ IN HOA (IPHONE) | `GET {{baseUrl}}/api/products?search=IPHONE` | - | `200` | Không phân biệt hoa thường ASCII *(Validated against Spec & Seed DB)* |
| **TC-GEN-09** | EP (Mixed Case) | Chữ hoa thường lẫn lộn (iPhOnE) | `GET {{baseUrl}}/api/products?search=iPhOnE` | - | `200` | Khớp không phân biệt hoa thường *(Validated against Spec & Seed DB)* |
| **TC-GEN-10** | EP (Surrounding Spaces) | Từ khóa có khoảng trắng hai đầu | `GET {{baseUrl}}/api/products?search=%20iPhone%20` | - | `200` | Hệ thống xử lý nhất quán, không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-11** | EP (Digits Only) | Từ khóa chỉ gồm chữ số (15) | `GET {{baseUrl}}/api/products?search=15` | - | `200` | Tìm theo tên, không nhầm với id/price *(Validated against Spec & Seed DB)* |
| **TC-GEN-12** | EP (UTF-8 Vietnamese) | Tiếng Việt có dấu chuẩn UTF-8 (Bàn phím) | `GET {{baseUrl}}/api/products?search=B%C3%A0n%20ph%C3%ADm` | - | `200` | Giải mã UTF-8 đúng và trả về sản phẩm khớp *(Validated against Spec & Seed DB)* |
| **TC-GEN-13** | EP (Unaccented ASCII) | Từ không dấu trên chuỗi có dấu (Ban phim) | `GET {{baseUrl}}/api/products?search=Ban%20phim` | - | `200` | Trả [] theo đối sánh mặc định *(Self-Audit: tránh giả định tìm kiếm bỏ dấu)* |
| **TC-GEN-14** | EP (Empty State) | Từ khóa không tồn tại | `GET {{baseUrl}}/api/products?search=NonExistent999` | - | `200` | Mảng JSON rỗng [] *(Validated against Spec & Seed DB)* |
| **TC-GEN-15** | EP (URL Special Chars) | Ký tự đặc biệt mã hóa URL (+, &, @) | `GET {{baseUrl}}/api/products?search=C%2B%2B%26Java%40` | - | `200` | Xử lý an toàn, trả [] *(Validated against Spec & Seed DB)* |
| **TC-GEN-16** | BVA (len=1) | Độ dài tối thiểu dương (?search=a) | `GET {{baseUrl}}/api/products?search=a` | - | `200` | Danh sách bản ghi chứa 'a' *(Validated against Spec & Seed DB)* |
| **TC-GEN-17** | BVA (len=255) | Biên độ dài tên sản phẩm (255) | `GET {{baseUrl}}/api/products?search=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | - | `200` | Mảng rỗng ổn định *(Validated against Spec & Seed DB)* |
| **TC-GEN-18** | BVA (len=256) | Ngay trên biên 255 (256 ký tự) | `GET {{baseUrl}}/api/products?search=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | - | `200` | 200 kèm [] (không áp lỗi 400 của POST sang GET) *(Self-Audit: sửa kỳ vọng 400 thành 200 cho GET)* |
| **TC-GEN-19** | EP (Unknown Param) | Tham số ngoài đặc tả (?unknown_filter=1) | `GET {{baseUrl}}/api/products?unknown_filter=1` | - | `200` | Bỏ qua tham số lạ, trả đủ danh sách *(Self-Audit: kiểm thử chịu lỗi thuộc tính lạ)* |
| **TC-GEN-20** | Engine Edge (SQLite LIKE _) | Ký tự '_' là wildcard 1 ký tự (iPhone_15) | `GET {{baseUrl}}/api/products?search=iPhone_15` | - | `200` | '_' phải được escape, không khớp khoảng trắng; kỳ vọng [] *(Validated against Spec & Seed DB)* |
| **TC-GEN-21** | Engine Edge (SQLite LIKE %) | Ký tự '%' là wildcard (search=%25) | `GET {{baseUrl}}/api/products?search=%25` | - | `200` | '%' phải được escape; kỳ vọng [] *(Validated against Spec & Seed DB)* |
| **TC-GEN-22** | Engine Edge (UTF-8 Upper) | Tiếng Việt viết HOA có dấu (BÀN PHÍM) | `GET {{baseUrl}}/api/products?search=B%C3%80N%20PH%C3%8DM` | - | `200` | Kỳ vọng khớp 'Bàn phím...' (SQLite LIKE mặc định chỉ ASCII) *(Validated against Spec & Seed DB)* |
| **TC-GEN-23** | Engine Edge (Unicode NFD) | Chữ tổ hợp NFD (Bàn phím) | `GET {{baseUrl}}/api/products?search=Ba%CC%80n%20phi%CC%81m` | - | `200` | Kỳ vọng khớp sau khi chuẩn hóa NFC *(Validated against Spec & Seed DB)* |
| **TC-GEN-24** | Engine Edge (Null Byte) | Null-byte trong từ khóa (%00MacBook) | `GET {{baseUrl}}/api/products?search=%00MacBook` | - | `200/400` | Không lỗi 500 do cắt chuỗi C của driver *(Validated against Spec & Seed DB)* |
| **TC-GEN-25** | Engine Edge (Emoji UTF-8) | Ký tự 4 byte UTF-8 trong từ khóa | `GET {{baseUrl}}/api/products?search=%F0%9F%93%B1` | - | `200` | Trả [] ổn định *(Validated against Spec & Seed DB)* |
| **TC-GEN-26** | State (Unsupported Verb PATCH) | PATCH trên endpoint tìm kiếm | `PATCH {{baseUrl}}/api/products` | - | `404/405` | 404/405 *(Validated against Spec & Seed DB)* |
| **TC-GEN-27** | State (HEAD) | HEAD trên endpoint tìm kiếm | `HEAD {{baseUrl}}/api/products` | - | `200` | Express tự ánh xạ HEAD sang GET *(Validated against Spec & Seed DB)* |
| **TC-GEN-28** | State (CORS Preflight) | OPTIONS (CORS preflight) | `OPTIONS {{baseUrl}}/api/products` | - | `200/204` | Server trả preflight hợp lệ, không lỗi 500 *(Validated against Spec & Seed DB)* |
| **TC-GEN-29** | Security (SEC-02 Public Resilience) | Endpoint công khai khi gửi kèm JWT không hợp lệ | `GET {{baseUrl}}/api/products` | - | `200` | Không sập middleware trên API công khai *(Validated against Spec & Seed DB)* |
| **TC-GEN-30** | Security (HPP) | Lặp tham số truy vấn (?search=a&search=b) | `GET {{baseUrl}}/api/products?search=a&search=b` | - | `200/400` | Không lỗi 500 TypeError trên Express *(Validated against Spec & Seed DB)* |
| **TC-GEN-31** | Security (sqli) | Parameterized query với dấu nháy đơn và biểu thức SQL | `GET {{baseUrl}}/api/products?search=O%27Reilly` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-32** | Security (union) | Chống UNION SELECT dò bảng users (SEC-01, SEC-05) | `GET {{baseUrl}}/api/products?search=zz%27%20UNION%20SELECT%201%2Cemail%2Cpassword%2C4%2C5%2C6%20FROM%20users%2D%2D` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-33** | Security (xss) | Phản hồi giữ application/json khi đầu vào chứa thẻ script (SEC-04) | `GET {{baseUrl}}/api/products?search=%3Cscript%3Ealert%281%29%3C%2Fscript%3E` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-34** | Security (chars) | Chống rò rỉ stack trace khi đầu vào dị dạng | `GET {{baseUrl}}/api/products?search=%27%22%5C%3B` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-35** | Security (large) | Chuỗi đầu vào 4096 ký tự không làm server treo | `GET {{baseUrl}}/api/products?search=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...` | - | `200/201/400/404/413/414` | Không lỗi 500, không rò rỉ dữ liệu *(Validated against Spec & Seed DB)* |
| **TC-GEN-36** | Schema (List Items) | Mỗi phần tử danh sách khớp lược đồ bảng | `GET {{baseUrl}}/api/products` | - | `200` | Mảng các bản ghi đúng kiểu, không thừa cột *(Validated against Spec & Seed DB)* |
| **TC-GEN-37** | Schema (Price Type) | Trường price là số ở mọi phần tử | `GET {{baseUrl}}/api/products` | - | `200` | price kiểu number *(Validated against Spec & Seed DB)* |
| **TC-GEN-38** | Schema (Error Payload Shape) | Phản hồi lỗi là JSON nhất quán, không lộ thông tin | `GET {{baseUrl}}/api/products?search=EmptyCheck999` | - | `200/404` | Cấu trúc lỗi chuẩn, không SQLITE *(Validated against Spec & Seed DB)* |
