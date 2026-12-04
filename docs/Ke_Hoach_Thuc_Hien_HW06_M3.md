# KẾ HOẠCH THỰC HIỆN CHI TIẾT BÀI TẬP HW06 – API TESTING (DÀNH CHO THÀNH VIÊN M3)

> **Tài liệu tham chiếu gốc:** `2026.HW06.API Testing_En.md`  
> **Đối tượng thực hiện:** Thành viên **M3** (Bài tập cá nhân – phối hợp phân chia API không trùng lặp trong nhóm 5 người)  
> **Mục tiêu:** Hoàn thành trọn vẹn **100% yêu cầu đề bài** (đạt chuẩn Bloom-AI từ `G9.2` đến `G9.5`), đảm bảo tối đa hóa thang điểm **100/100** và loại bỏ hoàn toàn rủi ro bị **0 điểm** do thiếu sót tài liệu hoặc vi phạm quy chế.

---

## PHẦN 1. XÁC ĐỊNH PHẠM VI CÔNG VIỆC CỦA THÀNH VIÊN M3

Dựa trên bảng phân công nhóm 5 thành viên và quy tắc của Mục 5 đề bài (*mỗi thành viên chọn 3 API thuộc Pool A, Pool B, Pool C; không trùng bộ API với thành viên khác*), phạm vi của **M3** như sau:

| Thứ tự | Nhóm (Pool) | Mã chức năng | Endpoint chính cần kiểm thử | Tỷ trọng điểm |
| :---: | :--- | :---: | :--- | :---: |
| **API 1** | **Pool A** (Auth, Categories & Products) | **FR-05** | `GET /api/products?search=...` *(Danh sách & tìm kiếm sản phẩm, bao gồm các query params đi kèm trong `api_specification.md`)* | **30 điểm** |
| **API 2** | **Pool B** (Shopping Cart & Checkout) | **FR-08** | `POST /api/checkout` *(Thanh toán & tạo đơn hàng từ giỏ hàng, gắn liền trạng thái khởi tạo đơn hàng `FR-10`)* | **30 điểm** |
| **API 3** | **Pool C** (Web Admin) | **FR-17** | `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id` *(Quản lý mã giảm giá của Admin – đối chiếu thêm `api_specification.md` nếu có `GET`/`PUT` đi kèm)* | **30 điểm** |
| **Phần 4** | **Agent Skill (Mức G9.5 - Create)** | — | Thiết kế **AI-driven API Test Generator** (Sơ đồ tự vẽ + Mã giả + Khuyến khích cài đặt Agent Skill & quay video YouTube demo) | **10 điểm** |
| **Tổng** | | | **Trọn bộ hồ sơ, báo cáo, CI/CD, Git log, AI Audit & Critique** | **100 điểm** |

> **Lưu ý kiểm tra chéo:** Bộ 3 API của M3 (`FR-05`, `FR-08`, `FR-17`) tách biệt hoàn toàn với M1 (`FR-02, FR-10, FR-15`), M2 (`FR-01, FR-07, FR-14`), M4 (`FR-03, FR-09, FR-19`) và M5 (`FR-04, FR-11, FR-16`). Tuyệt đối **tự viết prompt riêng**, không dùng chung hoặc sao chép prompt của M1, M2, M4, M5 (vi phạm Mục 17 sẽ bị **0 điểm cả hai bên**).

---

## PHẦN 2. CÁC NGUYÊN TẮC SỐNG CÒN & RÀNG BUỘC CHỐNG GIAN LẬN (PHẢI TUÂN THỦ TỪ ĐẦU)

Trước khi bắt tay vào làm, cần thiết lập ngay quy trình để không vi phạm Mục 2, Mục 11, Mục 12 và Mục 17:

1. **Không dùng 1 câu Prompt tổng quát (AI-First có kỷ luật):** Không được yêu cầu AI *"Hãy sinh cho tôi 35 test cases cho API này"*. Phải chia nhỏ thành chuỗi nhiều bước dẫn dắt AI theo đúng kỹ thuật kiểm thử (Phân tích đặc tả $\rightarrow$ Phân vùng tương đương & Giá trị biên $\rightarrow$ Chuyển đổi trạng thái $\rightarrow$ Bảo mật `SEC-01..SEC-07` $\rightarrow$ JSON Schema Validation).
2. **Ghi nhật ký AI ngay khi tương tác (AI Audit Log):** Mọi lần chat với AI đều phải lưu lại đủ 4 thông tin: **Tên công cụ AI**, **Ngày giờ**, **Prompt đầy đủ của bạn**, và **Output nguyên bản của AI** (nên viết một script hoặc rule tự động lưu log vào thư mục `ai-audit/`).
3. **3 bằng chứng xác thực chống gian lận (Anti-AI-Cheat – Mục 11):**
   - Mọi HTTP request bắt buộc gắn header `X-Student-Id: <MSSV_của_bạn>` thông qua Pre-request Script và **chụp ảnh màn hình Postman Console** làm bằng chứng.
   - Báo cáo Newman HTML/CLI phải hiển thị rõ hostname thực thi là `localhost` hoặc `127.0.0.1` (hoặc server bạn tự deploy).
   - Sơ đồ thiết kế bộ sinh test AI (Mục 7) **bắt buộc tự thiết kế và tự vẽ tay trên công cụ vẽ** (như Draw.io / Excalidraw / Figma), **không** dùng AI sinh ảnh hoặc tự vẽ hộ sơ đồ.
4. **Kỷ luật Git Commit theo từng bước (Mục 12):** Không để làm xong hết mới commit 1 lần. Bắt buộc `git commit` sau **mỗi bước con** của từng API (ví dụ: setup, generate API 1, audit API 1, extend API 1, execute API 1...).

---

## PHẦN 3. LỘ TRÌNH THỰC HIỆN 8 GIAI ĐOẠN (ƯỚC TÍNH 10 GIỜ)

### Giai đoạn 0: Khởi tạo Môi trường, Repository & Đọc Đặc tả (1.0 giờ)
1. **Tạo GitHub Repository công khai (Public)** riêng cho bài nộp HW06 (ví dụ: `hw06-api-testing-<MSSV>`).
2. **Clone mã nguồn SUT:** Tải hệ thống EShop từ `https://github.com/ttbhanh/eshop-sut`, cài đặt dependencies, khởi chạy backend trên `localhost` (ví dụ `http://localhost:3000` hoặc cổng mặc định của dự án) và kiểm tra dữ liệu seed (tài khoản Admin, tài khoản User thường, danh sách sản phẩm mẫu).
3. **Nghiên cứu kỹ tài liệu `api_specification.md` trong repo SUT:**
   - Ghi chú toàn bộ tham số đầu vào (path, query, headers, body), kiểu dữ liệu, ràng buộc, mã trạng thái HTTP (`200`, `201`, `400`, `401`, `403`, `404`, `409`, `422`...) và cấu trúc JSON trả về của `FR-05`, `FR-08`, `FR-17`.
   - Đọc kỹ toàn bộ 7 yêu cầu bảo mật từ **`SEC-01` đến `SEC-07`** và máy trạng thái đơn hàng **`FR-10`** để áp dụng vào thiết kế test.
   - *(Tùy chọn cộng điểm chất lượng – Mục 14)*: Dùng AI hỗ trợ chuyển đổi phần đặc tả sang chuẩn **OpenAPI 3.0 (`.yaml`)**, sau đó **tự kiểm duyệt (audit)** và sửa lỗi sai lệch so với `api_specification.md`.
4. **Cài đặt công cụ kiểm thử:**
   - Cài đặt **Postman Desktop**, **Node.js**, **Newman** và gói xuất báo cáo HTML đẹp: `npm install -g newman newman-reporter-htmlextra`.
5. **Tạo công cụ/quy tắc lưu nhật ký AI tự động** (phục vụ AI Audit Report).
6. 📌 **Git Commit #1:** `chore: initialize repository structure, local SUT config, and AI audit template`

---

### Giai đoạn 1: Thực hiện trọn quy trình cho API 1 – Pool A (`FR-05: GET /api/products?search=`) (2.0 giờ)

#### Bước 1.1 – Dẫn dắt AI sinh Test Cases từng bước (Mục tiêu: $\ge 35$ test cases, khuyến nghị sinh 38–40 cases)
Thực hiện chuỗi **5 lượt Prompt riêng biệt** (không gộp chung):
- **Prompt 1 (Phân tích đặc tả):** Cung cấp phần đặc tả `FR-05` trong `api_specification.md`, yêu cầu AI liệt kê mọi tham số query (`search`, `category`, `minPrice`, `maxPrice`, `page`, `limit`, `sort`...), miền giá trị hợp lệ/không hợp lệ và các điều kiện biên.
- **Prompt 2 (Domain Partitioning & BVA – khoảng 15–18 cases):** Yêu cầu AI sinh test cases theo Phân vùng tương đương & Giá trị biên:
  - `search`: từ khóa khớp chính xác, khớp một phần, không khớp (trả mảng rỗng `[]`), chuỗi rỗng `""`, chỉ chứa khoảng trắng, tiếng Việt có dấu/không dấu, chữ hoa/thường, chuỗi cực dài (>255 ký tự), ký tự đặc biệt.
  - Các tham số kết hợp (nếu có trong spec): `page` (`0`, `-1`, `1`, vượt tổng trang, chữ `"abc"`), `limit` (`0`, `-5`, `1`, biên trên), `minPrice`/`maxPrice` (`0`, số âm, `minPrice > maxPrice`), `category` (ID hợp lệ, không tồn tại, sai kiểu), `sort` (giá tăng/giảm, giá trị không hợp lệ).
- **Prompt 3 (State Transitions – khoảng 5–6 cases):** Yêu cầu AI thiết kế test cases kiểm tra sự thay đổi trạng thái dữ liệu ảnh hưởng tới tìm kiếm:
  - Sản phẩm mới được Admin tạo $\rightarrow$ Tìm thấy ngay trên `GET /api/products?search=`.
  - Sản phẩm vừa được cập nhật tên/giá $\rightarrow$ Tìm theo tên cũ không ra, tìm theo tên mới phải khớp.
  - Sản phẩm hết hàng (`stock = 0`) hoặc bị Admin xóa/vô hiệu hóa $\rightarrow$ Kiểm tra trạng thái hiển thị theo đúng quy định của spec.
- **Prompt 4 (Security `SEC-01`..`SEC-07` – khoảng 8–10 cases):** Yêu cầu AI sinh test cases bảo mật:
  - SQL Injection / NoSQL Injection trong `search`, `category`, `sort` (ví dụ: `' OR '1'='1`, `'; DROP TABLE products;--`, `UNION SELECT username, password FROM users--`).
  - Reflected XSS payload trong tham số truy vấn (`<script>alert(1)</script>`).
  - Rò rỉ thông tin nhạy cảm trong response hoặc stack trace khi truyền tham số dị dạng (`SEC`).
  - Tấn công cạn kiệt tài nguyên / DoS qua phân trang (`limit=1000000` hoặc chuỗi regex phức tạp).
- **Prompt 5 (Schema Validation – khoảng 5–6 cases):** Yêu cầu AI sinh các ca kiểm thử xác thực JSON Schema nghiêm ngặt cho phản hồi `200 OK` (có kết quả & rỗng) và `400 Bad Request` (kiểu dữ liệu `id`, `name`, `price > 0`, cấu trúc `pagination`, không dư thừa trường ẩn).
- 📌 **Git Commit #2:** `feat(api1-fr05): generate raw AI test cases step-by-step for GET /api/products`

#### Bước 1.2 – Kiểm duyệt thủ công (Human Audit)
- Mở bảng Excel và file Markdown, chấm từng test case do AI sinh ra theo 3 nhãn:
  - `VALID`: Đúng đặc tả, dữ liệu đầu vào rõ ràng, expected status code & response chuẩn xác.
  - `INVALID`: AI bịa đặt tham số không có trong `api_specification.md`, đoán sai status code (ví dụ tìm không thấy sản phẩm nhưng AI kỳ vọng `404` thay vì `200` kèm mảng rỗng `[]`), sai endpoint.
  - `INCOMPLETE`: Thiếu dữ liệu tiền điều kiện (precondition), thiếu kiểm tra chi tiết body/schema, hoặc chỉ kiểm tra status code chung chung.
- Viết lý do cụ thể cho từng dòng và **chỉnh sửa toàn bộ** các ca `INVALID` / `INCOMPLETE` thành bản chuẩn để thực thi.
- 📌 **Git Commit #3:** `docs(api1-fr05): audit and refine AI-generated test cases`

#### Bước 1.3 – Tự mở rộng thêm $\ge 5$ Test Cases mà AI bỏ sót (Extend)
Thiết kế ít nhất **5–7 test cases nâng cao** kèm giải thích lý do AI bỏ sót (do AI thiên lệch về luồng đơn lẻ, thiếu ngữ cảnh cơ sở dữ liệu thực tế hoặc tiếng Việt):
1. **Ký tự đại diện SQL (`%` và `_`) trong `search`:** Nhập `%` hoặc `_` để kiểm tra xem backend có escape ký tự wildcard trong câu lệnh `LIKE '%...%'` hay không (nếu không escape, gõ `%` sẽ trả về toàn bộ sản phẩm dù không có dấu `%` trong tên).
2. **Bảng mã Unicode tiếng Việt (NFC vs NFD):** Tìm kiếm cùng một từ tiếng Việt dựng sẵn (NFC) và tổ hợp (NFD) để phát hiện lỗi bất đồng bộ chuẩn hóa chuỗi.
3. **SQL Injection qua tham số `sort` / `order`:** AI thường chỉ nhồi SQLi vào `search` (nơi hay dùng prepared statement) mà quên `ORDER BY` (nơi lập trình viên hay nối chuỗi trực tiếp gây lỗi `500` hoặc blind SQLi).
4. **Trạng thái chuyển tiếp đồng thời:** Sản phẩm nằm ở trang 1 vừa bị Admin xóa trước khi User chuyển sang trang 2 (kiểm tra tính nhất quán phân trang và trạng thái).
5. **Kiểm tra HTTP Method tampering & Header/Query pollution:** Gửi trùng lặp tham số `?search=a&search=b` (HTTP Parameter Pollution) để xem hệ thống xử lý mảng bất ngờ hay văng lỗi `500 Internal Server Error`.
- 📌 **Git Commit #4:** `feat(api1-fr05): add human-extended security and edge test cases`

---

### Giai đoạn 2: Thực hiện trọn quy trình cho API 2 – Pool B (`FR-08: POST /api/checkout`) (2.0 giờ)

#### Bước 2.1 – Dẫn dắt AI sinh Test Cases từng bước (Mục tiêu: $\ge 35$ test cases)
Tiếp tục dùng chuỗi **5 lượt Prompt riêng biệt**:
- **Prompt 1 (Phân tích đặc tả `FR-08` & mối liên hệ `FR-07`, `FR-09`, `FR-10`):** Trích xuất điều kiện tiên quyết (User đã đăng nhập, giỏ hàng có sản phẩm), payload đầu vào (thông tin người nhận, địa chỉ, SĐT, phương thức thanh toán, mã coupon...), công thức tính tổng tiền và trạng thái đơn hàng đầu ra.
- **Prompt 2 (Domain Partitioning & BVA – khoảng 12–15 cases):**
  - Thông tin nhận hàng: thiếu trường bắt buộc, địa chỉ trống/quá ngắn/quá dài, SĐT sai định dạng Việt Nam (chữ cái, thiếu số, ký tự lạ), phương thức thanh toán hợp lệ vs ngoài danh mục cho phép.
  - Giỏ hàng & Tồn kho: giỏ hàng có 1 sản phẩm, nhiều sản phẩm, số lượng bằng đúng tồn kho (`qty == stock` – biên hợp lệ), số lượng vượt tồn kho (`qty == stock + 1` – biên không hợp lệ).
  - Coupon khi checkout: không dùng coupon, dùng coupon hợp lệ (giảm %, giảm tiền mặt), coupon hết hạn, coupon chưa đạt giá trị đơn tối thiểu, coupon không tồn tại.
- **Prompt 3 (State Transitions gắn với `FR-10` – khoảng 8–10 cases):**
  - Luồng chuẩn: Giỏ hàng có đồ $\rightarrow$ `POST /api/checkout` thành công $\rightarrow$ Đơn hàng mới mang trạng thái `pending` (`FR-10`) + Giỏ hàng được làm rỗng + `stock` sản phẩm giảm đúng bằng số lượng mua + số lượt dùng coupon giảm 1.
  - Gọi `POST /api/checkout` khi giỏ hàng đang rỗng (hoặc gọi lặp lần 2 ngay sau khi vừa checkout xong) $\rightarrow$ Phải từ chối (`400`).
  - Trạng thái đơn hàng sau khi tạo (`pending` $\rightarrow$ User hủy đơn hoặc Admin chuyển `confirmed` $\rightarrow$ kiểm tra hoàn trả tồn kho / khóa thao tác checkout lại).
- **Prompt 4 (Security `SEC-01`..`SEC-07` – khoảng 8–10 cases):**
  - Xác thực & Phân quyền: Không gửi token (`401`), gửi token sai/hết hạn (`401`), gửi token của tài khoản đang bị khóa (`FR-02`).
  - **Mass Assignment / Price Tampering:** Tự chèn thêm trường `"total": 0`, `"price": 1`, `"discount": 999999` hoặc `"status": "delivered"` vào JSON body của `POST /api/checkout` xem server có tin tưởng dữ liệu client gửi lên không.
  - IDOR: Cố tình truyền `userId` hoặc `cartId` của người dùng khác trong body/query khi checkout.
  - Stored XSS & SQLi trong `shippingAddress`, `recipientName`, `note`, `couponCode`.
- **Prompt 5 (Schema Validation – khoảng 5 cases):** Kiểm tra cấu trúc JSON phản hồi đơn hàng (`201 Created` / `200 OK`) và phản hồi lỗi (`400`, `401`, `409`/`422`), đảm bảo các trường tiền tệ không âm, đúng kiểu số, đúng danh sách `items`.
- 📌 **Git Commit #5:** `feat(api2-fr08): generate raw AI test cases step-by-step for POST /api/checkout`

#### Bước 2.2 – Kiểm duyệt thủ công (Human Audit)
- Gán nhãn `VALID` / `INVALID` / `INCOMPLETE` cho toàn bộ $\ge 35$ ca kiểm thử của AI.
- Chú ý sửa các lỗi phổ biến của AI ở API Checkout: AI quên bước thiết lập Precondition (phải thêm hàng vào giỏ `POST /api/cart` trước mỗi lần test checkout), AI tính sai công thức giảm giá tối đa hoặc nhầm mã lỗi khi giỏ hàng rỗng.
- 📌 **Git Commit #6:** `docs(api2-fr08): audit and refine AI-generated test cases`

#### Bước 2.3 – Tự mở rộng thêm $\ge 5$ Test Cases mà AI bỏ sót (Extend)
1. **Race Condition (Double Checkout / Overselling):** Khi sản phẩm chỉ còn `stock = 1` (hoặc coupon chỉ còn `1` lượt dùng cuối), gửi đồng thời 2 request `POST /api/checkout` từ 2 tài khoản (hoặc 2 phiên của cùng 1 tài khoản) để phát hiện lỗi bán âm kho (`stock = -1`) hoặc dùng lố lượt coupon.
2. **Thay đổi trạng thái chéo giữa Admin và User (Cross-Actor State Transition):** User đã bỏ sản phẩm vào giỏ hàng $\rightarrow$ Admin xóa sản phẩm đó hoặc sửa giá tăng gấp đôi $\rightarrow$ User bấm `POST /api/checkout` (kiểm tra hệ thống lấy giá mới/báo lỗi hay vẫn cho mua sản phẩm đã bị xóa).
3. **State Transition với Coupon vừa bị Admin xóa (`FR-17` $\leftrightarrow$ `FR-08`):** User áp mã giảm giá hợp lệ, nhưng ngay trước khi gọi `POST /api/checkout`, Admin gọi `DELETE /api/admin/coupons/:id` xóa mã đó.
4. **Tổng tiền bị âm khi áp Coupon giảm tiền cố định (`Fixed Discount > Subtotal`):** Đơn hàng 50.000đ áp mã giảm 100.000đ (nếu `minOrderAmount` cho phép) $\rightarrow$ Kiểm tra hệ thống chặn ở `0đ` hay sinh ra đơn hàng âm `-50.000đ`.
5. **Kiểm tra Idempotency / Replay Request:** Gửi lại chính xác gói tin checkout vừa thành công để xem hệ thống có chống tạo đơn trùng lặp hay không.
- 📌 **Git Commit #7:** `feat(api2-fr08): add human-extended concurrency, state, and business logic tests`

---

### Giai đoạn 3: Thực hiện trọn quy trình cho API 3 – Pool C (`FR-17: POST/DELETE /api/admin/coupons`) (2.0 giờ)

#### Bước 3.1 – Dẫn dắt AI sinh Test Cases từng bước (Mục tiêu: $\ge 35$ test cases)
Thực hiện chuỗi **5 lượt Prompt riêng biệt** bao phủ cả thao tác tạo (`POST`) và xóa (`DELETE`) (cùng các thao tác liên quan của `FR-17` trong spec):
- **Prompt 1 (Phân tích đặc tả `FR-17` & phân quyền Admin `FR-12`):** Xác định rõ schema của Coupon (`code`, loại giảm giá `%` hay tiền mặt, giá trị giảm, đơn tối thiểu, số lượt tối đa, ngày hết hạn...) và quyền truy cập chỉ dành cho role `admin`.
- **Prompt 2 (Domain Partitioning & BVA – khoảng 14–16 cases):**
  - Với `POST /api/admin/coupons`: `code` hợp lệ, `code` rỗng/null, `code` trùng lặp đã tồn tại, `code` chứa khoảng trắng/ký tự lạ/quá dài; giá trị giảm phần trăm (`0%`, `-10%`, `1%`, `100%`, `101%`); giá trị giảm tiền mặt (`<= 0`, số cực lớn, chữ cái); `minOrderAmount` (`< 0`, `0`); `maxUses` (`0`, `-1`, số thực `1.5`); `expiresAt` (ngày tương lai hợp lệ, ngày trong quá khứ, sai định dạng ngày tháng).
  - Với `DELETE /api/admin/coupons/:id`: ID tồn tại hợp lệ, ID không tồn tại (`999999` $\rightarrow$ `404`), ID âm/chuỗi chữ/ký tự đặc biệt.
- **Prompt 3 (State Transitions – khoảng 6–8 cases):**
  - Vòng đời đầy đủ: Chưa có mã $\rightarrow$ Admin `POST` tạo mới thành công $\rightarrow$ User dùng được mã ở Checkout $\rightarrow$ Admin `DELETE` mã đó $\rightarrow$ User thử dùng lại bị từ chối $\rightarrow$ Admin gọi `DELETE` lại chính ID đó lần 2 phải nhận `404 Not Found`.
  - Tạo lại một coupon mới có cùng `code` với coupon vừa bị `DELETE` trước đó (kiểm tra chuyển trạng thái xóa cứng vs xóa mềm).
- **Prompt 4 (Security `SEC-01`..`SEC-07` – khoảng 8–10 cases):**
  - **Broken Function Level Authorization / Role Escalation (Trọng tâm Pool C):**
    - Khách vãng lai (không gửi JWT) gọi `POST` và `DELETE /api/admin/coupons` $\rightarrow$ Bắt buộc `401 Unauthorized`.
    - Người dùng thường (`role: customer/user`) dùng JWT hợp lệ của mình gọi `POST` và `DELETE /api/admin/coupons` $\rightarrow$ Bắt buộc `403 Forbidden` (nếu lọt `200`/`201` là bug bảo mật nghiêm trọng!).
    - Sửa payload JWT thành `"role": "admin"` với chữ ký sai (`alg: none` hoặc sai secret) $\rightarrow$ Bắt buộc `401`.
  - SQL Injection trong `code` khi `POST` và trong `:id` khi `DELETE` (ví dụ `DELETE /api/admin/coupons/1 OR 1=1` – nguy cơ xóa sạch bảng coupons!).
  - Stored XSS trong trường `code` hoặc `description` của coupon.
- **Prompt 5 (Schema Validation – khoảng 5 cases):** Xác thực JSON Schema phản hồi khi tạo coupon (`201`/`200`), xóa coupon (`200`/`204`), lỗi trùng mã (`409`/`400`) và lỗi phân quyền (`401`/`403`).
- 📌 **Git Commit #8:** `feat(api3-fr17): generate raw AI test cases step-by-step for admin coupons API`

#### Bước 3.2 – Kiểm duyệt thủ công (Human Audit)
- Gán nhãn `VALID` / `INVALID` / `INCOMPLETE`, ghi rõ lý do và hiệu chỉnh lại đúng chuẩn đặc tả `api_specification.md`.
- 📌 **Git Commit #9:** `docs(api3-fr17): audit and refine AI-generated test cases`

#### Bước 3.3 – Tự mở rộng thêm $\ge 5$ Test Cases mà AI bỏ sót (Extend)
1. **Ràng buộc toàn vẹn khóa ngoại khi xóa (`Referential Integrity State Bug`):** Tạo coupon $\rightarrow$ User đặt thành công 1 đơn hàng có dùng coupon đó $\rightarrow$ Admin gọi `DELETE /api/admin/coupons/:id`. Kiểm tra xem server có bị sập `500 Internal Server Error` (do lỗi khóa ngoại SQL) hoặc làm hỏng dữ liệu lịch sử đơn hàng của User hay không.
2. **Trùng lặp mã không phân biệt hoa thường (`Case-Sensitivity Bypass`):** Đã có mã `TET2026`, Admin tạo tiếp `tet2026` hoặc ` TET2026 ` (có khoảng trắng đầu/cuối) để xem logic kiểm tra trùng có đồng nhất với logic lúc áp mã hay không.
3. **Mâu thuẫn logic nghiệp vụ chéo giữa các trường:** Tạo coupon loại giảm tiền cố định `discountValue = 500000` nhưng `minOrderAmount = 100000` (cho phép giảm nhiều hơn cả giá trị tối thiểu của đơn hàng).
4. **Xóa hàng loạt qua Path Traversal / Wildcard ID:** Gửi `DELETE /api/admin/coupons/%20` hoặc `DELETE /api/admin/coupons/` (thiếu `:id`) hoặc `X-HTTP-Method-Override` từ tài khoản User thường.
5. **Token Admin bị thu hồi / tài khoản Admin vừa bị hạ quyền hoặc khóa:** Kiểm tra hiệu lực tức thời của cơ chế kiểm soát truy cập (`FR-12`).
- 📌 **Git Commit #10:** `feat(api3-fr17): add human-extended referential integrity and RBAC security tests`

---

### Giai đoạn 4: Xây dựng Postman Test Suite, Thực thi Newman & Tích hợp CI/CD (2.0 giờ)

#### Bước 4.1 – Vận dụng tối đa tính năng Postman (Mục 6 yêu cầu liệt kê vào báo cáo)
Thiết kế Postman Collection chuyên nghiệp sử dụng ít nhất **7–8 tính năng sau**:
1. **Postman Workspace:** Tạo Workspace riêng cho dự án `HW06-EShop-API-Testing-M3`.
2. **Collection & Folder Hierarchy:** Tổ chức phân cấp rõ ràng (`00_Setup_Auth`, `01_PoolA_FR05_Products_Search`, `02_PoolB_FR08_Checkout`, `03_PoolC_FR17_Admin_Coupons`, `04_DataDriven_Runner`).
3. **Environments (`local.postman_environment.json` & `ci.postman_environment.json`):** Quản lý `baseUrl` (`http://localhost:3000`), `studentId`, `adminEmail`, `adminPassword`, `userEmail`, `userPassword`.
4. **Collection / Dynamic Variables:** Lưu tự động `adminToken`, `userToken`, `createdCouponId`, `createdOrderId`, dùng biến động `{{$randomInt}}`, `{{$timestamp}}` tránh đụng độ dữ liệu khi chạy lặp.
5. **Collection-level Pre-request Script (BẮT BUỘC CHỐNG GIAN LẬN):**
   ```javascript
   // Tự động gắn X-Student-Id vào MỌI request trong toàn bộ Collection
   const studentId = pm.environment.get("studentId") || "<MSSV_CUA_BAN>";
   pm.request.headers.upsert({
       key: "X-Student-Id",
       value: studentId
   });
   console.log(`[Anti-Cheat Proof] Request to ${pm.request.url.toString()} with X-Student-Id: ${studentId}`);
   ```
   $\rightarrow$ **Chụp ảnh màn hình Postman Console** hiển thị rõ dòng log và Request Header `X-Student-Id: <MSSV>` ngay ở bước này!
6. **Post-response Test Scripts & JSON Schema Validation (`Ajv` / `pm.response.to.have.jsonSchema`):** Mọi test case đều có assertions kiểm tra Status Code, Response Time, Business Logic và JSON Schema.
7. **Data-Driven Testing (Collection Runner + CSV/JSON Data File):** Tạo file `data/search_and_coupon_partitions.csv` để chạy tự động hàng loạt phân vùng biên trên Collection Runner.
8. **Postman Mock Server & Postman Monitor:** Tạo 1 Mock Server từ collection (để mô phỏng phản hồi chuẩn theo spec) và cấu hình 1 Monitor kiểm tra sức khỏe API định kỳ, chụp ảnh màn hình đưa vào danh sách tính năng Postman đã dùng.
- 📌 **Git Commit #11:** `test(postman): build complete Postman collection, environments, and data-driven files`

#### Bước 4.2 – Thực thi Newman & Ghi nhận Bug Reports
1. Xuất file Collection (`.json`) và Environment (`.json`), chạy lệnh Newman trên máy local chống lại `localhost` / `127.0.0.1`:
   ```bash
   newman run postman/EShop_M3_Collection.json \
     -e postman/local.postman_environment.json \
     -r cli,htmlextra \
     --reporter-htmlextra-export reports/newman-report.html
   ```
2. **Kiểm tra báo cáo Newman:** Đảm bảo trong file HTML và output terminal hiện rõ URL `http://localhost:...` (hoặc `127.0.0.1`) và header `X-Student-Id`.
3. **Báo cáo lỗi (Bug Reporting – Mục 6.5):**
   - Với mọi lỗi thực tế phát hiện được trên SUT (nhấn mạnh rõ lỗi nào do test case AI phát hiện, lỗi nào do **test case tự mở rộng của bạn** phát hiện mà AI bỏ sót):
     - Tạo Issue trực tiếp trên tab **GitHub Issues** của repo công khai của bạn (Tiêu đề rõ ràng, Steps to Reproduce, Request/Response thực tế, Expected vs Actual, Severity, nhãn `bug` / `security` / `missed-by-ai`, **đính kèm ảnh chụp màn hình bằng chứng vào từng Issue**).
     - Chụp ảnh trang tổng hợp GitHub Issues và chi tiết từng Issue đưa vào file `Bug_Report.md`.
- 📌 **Git Commit #12:** `test(execution): execute Newman suite against localhost and record bug reports`

#### Bước 4.3 – Tích hợp CI/CD với GitHub Actions (2 lần chạy mẫu bắt buộc)
1. Tạo file `.github/workflows/api-tests.yml` thực hiện tự động:
   - Checkout repo & khởi chạy backend `eshop-sut` dưới nền trên `http://127.0.0.1:...` (chờ healthcheck sẵn sàng).
   - Cài đặt `newman` + `newman-reporter-htmlextra` và chạy toàn bộ API test cases.
   - Upload `newman-report.html` làm GitHub Actions Artifact.
2. **Thực hiện 2 Commit mẫu theo đúng yêu cầu Mục 6 & Mục 14:**
   - **Commit mẫu A (Pipeline FAIL 1 test case):** Giữ 1 assertion chuẩn đặc tả bắt trúng 1 bug thực tế của SUT (hoặc 1 ca kiểm thử thất bại có chủ đích minh họa lỗi) $\rightarrow$ Push lên GitHub $\rightarrow$ Pipeline báo đỏ (1 test case failed) $\rightarrow$ Chụp màn hình & lưu link URL của lần chạy Actions này.
   - **Commit mẫu B (Pipeline PASS 100% test cases):** Tinh chỉnh suite hồi quy (ví dụ tách riêng ca tái hiện bug đã biết hoặc cấu hình bộ regression suite kỳ vọng hành vi đã xác minh) sao cho toàn bộ test cases trong pipeline chạy **xanh 100% (all passing)** $\rightarrow$ Push lên GitHub $\rightarrow$ Chụp màn hình & lưu link URL của lần chạy Actions này.
3. Viết báo cáo ngắn `CICD_Report.md` mô tả cấu hình `.yml`, giải thích 2 commit mẫu kèm ảnh chụp màn hình và đường dẫn trực tiếp.
- 📌 **Git Commit #13 & #14:** Hai commit minh chứng CI/CD (`ci: trigger pipeline run with 1 failing test case` và `ci: verify pipeline run with all API tests passing`)

---

### Giai đoạn 5: Thiết kế & Hiện thực Agent Skill – AI-Driven Test Generator (1.0 giờ – 10 điểm)

Đây là phần quyết định trọn vẹn **10 điểm mức Create (G9.5)** ở Mục 7:

1. **Thiết kế kiến trúc bộ sinh test tự động cho SUT:**
   - Đầu vào: Tài liệu `api_specification.md` (hoặc OpenAPI YAML) + Tên/Mã Endpoint cần sinh test.
   - Các mô-đun xử lý tuần tự (Pipeline đa pha, không phải 1 prompt đơn):
     1. *Spec Parser Module:* Trích xuất endpoint, method, auth role, tham số, kiểu dữ liệu, business rules và mã `SEC-01..SEC-07`.
     2. *Multi-Strategy Test Planner:* Phân nhánh tạo ma trận kiểm thử theo 4 chiều: (a) Equivalence & Boundary Generator, (b) State Machine Graph Traverser, (c) Security Payload Injector (`SEC-01..07`), (d) JSON Schema Synthesizer.
     3. *Self-Critique & Deduplication Validator:* Kiểm tra chéo với spec để loại bỏ tham số ảo (hallucination), đảm bảo đủ $\ge 35$ ca kiểm thử và xuất ra bảng Markdown/Excel + Postman Collection JSON (tự động chèn `X-Student-Id`).
2. **Tự vẽ Sơ đồ kiến trúc (BẮT BUỘC TỰ VẼ – Mục 7 & 11):**
   - Mở **Draw.io (diagrams.net)** hoặc **Excalidraw**, tự tay bố cục các khối, mũi tên luồng dữ liệu, cổng kiểm duyệt và xuất ra ảnh `generator_architecture.png` (kèm file gốc `.drawio` / `.excalidraw` để chứng minh chính chủ khi vấn đáp, có thể đính kèm thêm phiên bản Mermaid trong `.md`).
3. **Viết Mã giả (Pseudocode) & Hiện thực Agent Skill (Khuyến khích mạnh):**
   - Viết mã giả rõ ràng trong `.agents/skills/eshop-api-test-generator/references/design_and_pseudocode.md` và script mẫu `.agents/skills/eshop-api-test-generator/scripts/generator.py`.
   - Đóng gói thành một **Agent Skill** hoàn chỉnh (thư mục `.agents/skills/eshop-api-test-generator/SKILL.md` + script hỗ trợ) và **quay 1 video ngắn (2–3 phút) đăng lên YouTube (Unlisted/Public)** trình diễn cảnh gọi Skill tự động sinh bộ test từ `api_specification.md` cho 1 API $\rightarrow$ Chèn link YouTube vào báo cáo để lấy trọn điểm tuyệt đối phần 4!
- 📌 **Git Commit #15:** `feat(agent-skill): add self-drawn architecture diagram, pseudocode, and reusable test generator skill`

---

### Giai đoạn 6: Viết AI Critique, Hoàn thiện AI Audit Report & Tổng hợp Báo cáo (1.0 giờ)

1. **Viết đoạn văn AI Critique (Bắt buộc từ 200 – 300 từ tiếng Anh hoặc song ngữ rõ ràng, đếm đúng số từ!):**
   - Trả lời trực diện đủ 3 câu hỏi của Mục 10:
     - *Câu 1 (AI sai/thiếu/thiên lệch ở đâu?):* Dẫn chứng thực tế từ 3 API của M3 (ví dụ: AI đoán sai HTTP status code so với `api_specification.md`, quên thiết lập trạng thái giỏ hàng trước `POST /api/checkout`, bỏ sót lỗi khóa ngoại khi `DELETE /api/admin/coupons/:id` đã gắn đơn hàng, hoặc chỉ test SQLi ở `search` mà bỏ qua `sort` và race condition).
     - *Câu 2 (Tại sao AI thất bại trong việc tự phát hiện?):* Do LLM sinh văn bản dựa trên xác suất mẫu phổ biến, không trực tiếp thực thi trên trạng thái DB thực tế của SUT, thiếu tư duy đối kháng liên endpoint (cross-endpoint state mutation).
     - *Câu 3 (Nguyên tắc rút ra khi cộng tác với AI):* Chia nhỏ kỹ thuật dẫn dắt từng bước (disciplined step-by-step prompting), luôn đối chiếu đặc tả gốc (human-in-the-loop verification), và dùng con người tập trung vào logic nghiệp vụ chéo & bảo mật trạng thái.
   - *Kiểm tra bộ đếm từ (Word Count):* Đảm bảo đoạn văn nằm khít trong khoảng **200–300 từ** (tốt nhất khoảng **240–270 từ**).
2. **Hoàn thiện AI Audit Report (Mục 9):**
   - Mở đầu bằng câu khai báo bắt buộc: `"I use AI tools for the following tasks:"`
   - Liệt kê đầy đủ công cụ đã dùng và bảng log chi tiết mọi phiên tương tác (Công cụ, Ngày giờ, Prompt, Output).
3. **Tổng hợp File Excel (`TestCases_And_Summary_M3.xlsx`):**
   - Sheet 1 `Summary`: Thống kê tổng quan theo từng API (`FR-05`, `FR-08`, `FR-17`) và tổng cộng toàn bài (Số lượng sinh bởi AI, VALID/INVALID/INCOMPLETE, Số lượng tự mở rộng, Đã thực thi, Pass, Fail, Số lượng Bugs).
   - Sheet 2, 3, 4: Chi tiết toàn bộ test cases của API 1, API 2, API 3 (có cột phân loại kỹ thuật, nguồn gốc AI hay Human-Extended, nhãn Audit, Lý do Audit, Kết quả thực tế).
4. **Hoàn thiện `README.md` và Báo cáo chính (`Main_Report.md` $\rightarrow$ xuất thêm bản `.pdf`), `AI_Audit_And_Critique.md` $\rightarrow$ xuất thêm bản `.pdf`.**
5. **Xuất Git Commit Log ra file text (Mục 12 & 14):**
   ```bash
   git log --stat --pretty=format:"%h - %an, %ad : %s" > git_commit_log.txt
   ```

---

## PHẦN 4. CẤU TRÚC THƯ MỤC ĐÓNG GÓI FILE `.ZIP` NỘP BÀI (CHECKLIST CHỐNG 0 ĐIỂM)

Theo Mục 17: **"Thiếu bất kỳ tài liệu bắt buộc nào sẽ bị 0 điểm"**. Trước khi nén file nộp lên Moodle, hãy kiểm tra từng mục trong cấu trúc chuẩn dưới đây:

**Tên file nén bắt buộc:** `<StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip`  
*(Ví dụ: `22120001_HW06_AI_API_095.zip` — điểm tự đánh giá phải đủ 3 chữ số từ `000` đến `100`)*

```text
<StudentID>_HW06_AI_API_<SelfAssessedGrade>/
├── README.md                                  # [Bắt buộc] Link GitHub Public + Bảng tự đánh giá điểm + Bảng Test Summary
├── reports/
│   ├── Main_Report.md                         # [Bắt buộc] Báo cáo chính đầy đủ quy trình 3 API + Postman features + Phụ lục
│   ├── Main_Report.pdf                        # [Bắt buộc] Bản xuất PDF của Báo cáo chính
│   ├── CICD_Report.md                         # [Bắt buộc] Cấu hình pipeline + ảnh chụp & link 2 lần chạy (1 All-Pass, 1 có Fail)
│   ├── Bug_Report.md                          # [Bắt buộc] Chi tiết các bugs + ảnh chụp màn hình trang GitHub Issues
│   ├── AI_Critique_and_Audit_Report.md        # [Bắt buộc] Khai báo AI + AI Critique (200-300 từ) + Log toàn bộ tương tác AI
│   └── AI_Critique_and_Audit_Report.pdf       # [Bắt buộc] Bản xuất PDF của AI Critique & AI Audit Report
├── test-cases/
│   └── TestCases_And_Summary_M3.xlsx          # [Bắt buộc] File Excel chứa Test Summary và toàn bộ Test Cases (≥120 cases)
├── postman/
│   ├── EShop_M3_Collection.json               # [Bắt buộc] Postman Collection có Pre-request Script gắn X-Student-Id
│   ├── local.postman_environment.json         # Environment chạy local (localhost / 127.0.0.1)
│   ├── data_partitions.csv                    # File dữ liệu cho Data-Driven Collection Runner
│   ├── newman-report.html                     # [Bắt buộc] Báo cáo HTML xuất từ Newman (khớp localhost/127.0.0.1)
│   └── evidence_screenshots/                  # [Bắt buộc] Ảnh chụp Console chứng minh X-Student-Id, Mock Server, Monitor...
├── .agents/skills/eshop-api-test-generator/                   # [Bắt buộc] Agent Skill mức G9.5
│   ├── SKILL.md                                               # Quy trình kích hoạt & hướng dẫn Agent Skill
│   ├── scripts/generator.py                                   # Code bộ sinh test tự động
│   ├── references/
│   │   ├── generator_architecture.png                         # [Bắt buộc] Sơ đồ AI Test Generator TỰ VẼ (không dùng AI vẽ)
│   │   ├── generator_architecture.drawio                      # File gốc sơ đồ tự vẽ
│   │   └── design_and_pseudocode.md                           # [Bắt buộc] Thiết kế chi tiết, Mermaid & Mã giả + Link video YouTube demo
│   └── examples/                                              # Bộ test mẫu sinh tự động từ generator.py
├── openapi/                                   # [Tùy chọn cộng điểm]
│   ├── eshop_m3_openapi.yaml                  # Đặc tả chuyển sang OpenAPI
│   └── openapi_audit_notes.md                 # Ghi chú kiểm duyệt file OpenAPI
└── git_commit_log.txt                         # [Bắt buộc] Lịch sử Git commit theo từng bước thực hiện
```

---

## PHẦN 5. BẢNG KIỂM TRA CHẤT LƯỢNG CUỐI CÙNG & CHUẨN BỊ VẤN ĐÁP (MỤC 13)

### 1. Danh mục tự rà soát trước giờ nộp (Final Verification)
- [ ] Mỗi API (`FR-05`, `FR-08`, `FR-17`) đã có **$\ge 35$ test cases do AI sinh** (tổng $\ge 105$) + **$\ge 5$ test cases tự mở rộng** (tổng $\ge 15$) = **Tổng cộng tối thiểu $\ge 120$ test cases**?
- [ ] Cả 3 API đều có đủ 4 nhóm kỹ thuật: **Domain Partitions**, **State Transitions**, **Security (`SEC-01..SEC-07`)**, và **Schema Validation**?
- [ ] Mọi ca kiểm thử của AI đều đã được gán nhãn `VALID` / `INVALID` / `INCOMPLETE` kèm lý do và đã sửa lại các ca lỗi?
- [ ] Đã có ảnh chụp màn hình **Postman Console** chứng minh header `X-Student-Id: <MSSV>`?
- [ ] Báo cáo Newman HTML hiển thị đúng `localhost` / `127.0.0.1`?
- [ ] Sơ đồ bộ sinh test AI là **hình tự vẽ** (không phải ảnh sinh bởi AI)?
- [ ] GitHub Repository đã để chế độ **Public**, có đủ Issues kèm ảnh chụp màn hình và 2 lần chạy GitHub Actions (1 xanh hoàn toàn, 1 đỏ 1 test case)?
- [ ] Đoạn **AI Critique** đã đếm đúng trong khoảng **200 – 300 từ** và trả lời đủ 3 câu hỏi?
- [ ] Đã xuất đủ cả **`.md` lẫn `.pdf`** cho Main Report và AI Critique + Audit Report?
- [ ] Tên file `.zip` đúng chính xác cú pháp `<StudentID>_HW06_AI_API_<SelfAssessedGrade>.zip` và nộp trước hạn trên Moodle?

### 2. Chuẩn bị cho buổi Vấn đáp 5–7 phút (30% xác suất được gọi – Mục 13)
Nếu được chọn vấn đáp, bạn chỉ cần mở sẵn trên máy và nắm chắc 4 ý cốt lõi sau:
1. **Chạy trực tiếp tại chỗ (Live Run):** Sẵn sàng chạy lại 1 lệnh `newman run` hoặc Postman Runner trên `localhost` cho trợ giảng thấy header `X-Student-Id` và các assertions hoạt động thật.
2. **Giải thích quy trình dẫn dắt AI & Audit:** Chỉ ra ngay 2–3 ví dụ cụ thể nơi AI sinh test case bị `INVALID`/`INCOMPLETE` ở `POST /api/checkout` hoặc `DELETE /api/admin/coupons` và cách bạn đã sửa lại.
3. **Điểm sáng cá nhân (Human Value-Add):** Trình bày mạch lạc 5 ca kiểm thử bạn tự mở rộng mà AI không nghĩ tới (ví dụ: Race condition mua vượt tồn kho ở `FR-08`, lỗi khóa ngoại khi xóa coupon đã gắn đơn hàng ở `FR-17`, SQLi ở `sort` hoặc wildcard `%` ở `FR-05`).
4. **Thiết kế Agent Skill:** Giải thích rõ luồng hoạt động trên sơ đồ tự vẽ của bạn vì sao kiến trúc tách bước của bạn sinh test tốt hơn việc ném 1 prompt thô cho LLM.
