# Báo cáo Phê bình AI (AI Critique) & Nhật ký Kiểm toán AI (AI Audit Report)

- **Mã số sinh viên (Student ID):** `23120199`
- **Bài tập:** `HW06-AI — API Testing`
- **Vai trò phân công nhóm:** Thành viên `M3` (`FR-05`, `FR-08`, `FR-17`)

---

## Phần 1. Bài Phê bình AI — AI Critique (261 từ — Chuẩn khung 200–300 từ)

Trong quá trình cộng tác sinh 114 ca kiểm thử cho ba API của EShop (`FR-05`, `FR-08`, `FR-17`), AI bộc lộ ba điểm sai lệch và thiếu sót rõ rệt: bịa đặt tham số ngoài đặc tả (10 ca `INVALID` như tự thêm `coupon_code`, `payment_method` vào `POST /api/checkout`, gọi `PUT /api/admin/coupons/:id` không tồn tại, lọc `?category_id=1`), lệch ngữ cảnh thực tế (tìm từ khóa `Áo` trên cửa hàng công nghệ, chép ngày quá hạn `2025-01-31` khi hệ thống chạy năm `2026`), và tạo 28 ca `INCOMPLETE` thiếu bước `Teardown DELETE` trên bảng `UNIQUE` gây ô nhiễm dữ liệu. Nghiêm trọng hơn, AI bỏ sót 8 trên 16 lỗi thực tế hiểm hóc chỉ phát hiện được nhờ 18 ca tự mở rộng, tiêu biểu là lỗ hổng `Unauthenticated IDOR` trên `GET /api/orders/:id`, thao túng giá gián tiếp qua giỏ hàng, bỏ qua `JWT` kèm giả mạo `user_id` ở `POST /api/apply-coupon`, ký tự đại diện phần trăm `SQL LIKE` và giới hạn chữ hoa tiếng Việt của `SQLite`. Nguyên nhân cốt lõi là mô hình sinh văn bản theo xác suất quy ước `REST` phổ biến thay vì thực thi trên cơ sở dữ liệu thật, đồng thời bị đóng khung trong từng endpoint đơn lẻ nên mù trước luồng trạng thái đa bước. Từ đó, nguyên tắc cốt lõi rút ra là không bao giờ dùng AI như hộp đen một bước, mà phải dẫn dắt từng pha kỹ thuật, kiểm chứng chéo với đặc tả gốc và dành tư duy con người cho kiểm thử đối kháng liên phân hệ.

---

## Phần 2. Khai báo Bắt buộc & Công cụ Sử dụng (Mandatory Declaration)

**Câu khai báo theo đúng mẫu Mục 9 đề bài:**  
> "I use AI tools for the following tasks:"

**Danh sách công cụ sử dụng:**
1. **Công cụ AI:** Google Antigravity (Gemini) — hỗ trợ phân tích đặc tả API theo từng bước, sinh test cases theo kỹ thuật Phân vùng tương đương (`EP`), Giá trị biên (`BVA`), Chuyển đổi trạng thái (`State Transitions`), Bảo mật (`SEC-01`–`SEC-07`), Kiểm tra lược đồ (`JSON Schema Validation`), hỗ trợ khung script Postman và định dạng nhật ký AI Audit.
2. **Công cụ thực thi API Testing:** Postman Desktop + Newman CLI (`newman`, `newman-reporter-htmlextra`).
3. **Nền tảng CI/CD:** GitHub Actions.

---

## Phần 3. Nhật ký Tương tác AI Đầy đủ (Complete AI Interaction Log)

### Interaction #01 — Đọc hiểu và tóm tắt toàn bộ đề bài HW06
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 12:53:23 +07:00`
- **Prompt:**
  ```text
  @[d:\KCPM\API-Testing\2026.HW06.API Testing_En.md] Đọc kĩ nội dung đề bài, sau đó, trình bày các nội dung trên đề bài. Phải đọc TOÀN BỘ NỘI DUNG ĐỀ BÀI rồi trình bày trên này
  ```
- **AI Output:**
  Đọc toàn bộ 337 dòng của `2026.HW06.API Testing_En.md` và trình bày chi tiết tiếng Việt đủ 17 mục của đề bài: thông tin chung, nguyên tắc AI-First có kỷ luật, chuẩn đầu ra, các Pool tính năng A–D của EShop SUT, quy tắc chọn 3 API không trùng lặp, quy trình 5 bước mỗi API ($\ge 35$ ca AI + Audit + $\ge 5$ ca tự mở rộng + chạy Newman kèm `X-Student-Id` + báo cáo Bug), tích hợp CI/CD, Agent Skill (`G9.5`), ràng buộc chống gian lận AI, Git commit log và quy cách nộp file `.zip`.

---

### Interaction #02 — Lập kế hoạch thực hiện chi tiết 100% yêu cầu cho thành viên M3
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 12:55:29 +07:00`
- **Prompt:**
  ```text
  Tui là thành viên M3 theo bảng chia việc bên trên. Giờ hãy dựa vào đề bài, viết cho tôi kế hoạch thực hiện hoàn thành trọn vẹn 100% yêu cầu bài tập này. Xuất file md mới giúp tôi (Tiếng việt)
  ```
  *(Đính kèm ảnh bảng phân công nhóm 5 người, trong đó M3 phụ trách `FR-05: GET /api/products?search=`, `FR-08: POST /api/checkout`, `FR-17: POST/DELETE /api/admin/coupons`).*
- **AI Output:**
  Tạo file `docs/Ke_Hoach_Thuc_Hien_HW06_M3.md` trình bày lộ trình 8 giai đoạn thực hiện cho thành viên M3, kiểm chứng không trùng API với M1/M2/M4/M5, thiết kế chuỗi 5 bước prompt cho từng API, checklist tính năng Postman, kế hoạch 2 commit CI/CD, kiến trúc Agent Skill tự vẽ và cây thư mục đóng gói `.zip`.

---

### Interaction #03 — Thiết lập Giai đoạn 0, trích xuất đặc tả SUT & khởi tạo Git Repository
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 13:16:07 +07:00`
- **Prompt:**
  ```text
  1. 23120199
  2. git remote add origin https://github.com/HuynhDucThinh/Software-Testing-HW06.git
     git branch -M main
     git push -u origin main
  3. postman có tải rồi. repo tui vẫn để private => làm xong tui mới public nhé. Làm giúp tôi bước 0
  ```
- **AI Output:**
  Clone mã nguồn `https://github.com/ttbhanh/eshop-sut.git`, cài đặt dependencies cho Backend, khởi tạo CSDL SQLite (`database.js`), cài đặt `newman` + `newman-reporter-htmlextra`, tổng hợp đặc tả chi tiết 3 API của M3 vào `docs/M3_API_Specification_Summary.md` (làm rõ quy tắc `FR-08` Backend tự tính `total_amount` và `SEC-03` kiểm tra `role = 'admin'` cho `FR-17`), tạo `postman/local.postman_environment.json` gắn `studentId = 23120199`, tạo tiện ích ghi log `scripts/log_ai_interaction.py` và đẩy Git Commit #1 lên nhánh `main`.

---

### Interaction #04 — API 1 (`FR-05`) Lượt 1: Phân vùng tương đương (EP) & Giá trị biên (BVA)
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 13:22:35 +07:00`
- **Prompt:**
  ```text
  dựa vào đặc tả FR-05 (api_specification.md & README.md), phân tích phân vùng tương đương + giá trị biên cho GET /api/products và tham số ?search=, rồi sinh nhóm test cases đầu tiên (~15 ca).
  ```
- **AI Output:**
  Phân tích 4 nhóm phân vùng & biên cho `GET /api/products?search=` (sự hiện diện của `search`, nội dung khớp từ khóa có dấu `UTF-8` / không dấu / hoa-thường / ký tự đặc biệt, biên độ dài `0`, `1`, `255`, `256` dựa trên `FR-15`, và tham số lọc mở rộng `category_id`) và sinh 16 test cases thô đầu tiên (`TC-FR05-AI-01` → `TC-FR05-AI-16`) lưu tại `test-cases/API1_FR05_Raw_AI_Cases.md`.

---

### Interaction #05 — API 1 (FR-05) Lượt 2: Kiểm thử Chuyển đổi Trạng thái (State Transitions)
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 13:42:10 +07:00`
- **Prompt:**
  ```text
  Tiếp tục Lượt 2 cho API 1 (FR-05: GET /api/products?search=). Dựa vào api_specification.md (Mục 3.1, 3.3, 3.4, 6.3) và README.md (FR-05, FR-14, FR-15, FR-16), hãy xây dựng mô hình chuyển đổi trạng thái (State Transitions) của dữ liệu sản phẩm/danh mục ảnh hưởng đến kết quả danh sách và tìm kiếm (Chưa tồn tại -> Thêm mới qua POST hoặc Import CSV -> Cập nhật tên/giá/danh mục qua PUT -> Xóa qua DELETE -> Tìm lại sau khi xóa). Sinh tiếp 8 test cases (từ TC-FR05-AI-17 đến TC-FR05-AI-24) bằng tiếng Việt (giữ thuật ngữ kỹ thuật tiếng Anh) và cập nhật nối tiếp vào file test-cases/API1_FR05_Raw_AI_Cases.md.
  ```
- **AI Output:**
  Xây dựng sơ đồ chuyển đổi trạng thái S0 (Chưa tồn tại) -> S1 (Active qua POST/Import) -> S2/S3 (Đổi tên/cập nhật giá qua PUT, kiểm tra FR-15 không ảnh hưởng SP khác) -> S0 Rollback (FR-16 atomic import) -> S4/S5 (Xóa Category/Product) và sinh 8 test cases (TC-FR05-AI-17 đến TC-FR05-AI-24) nối tiếp vào test-cases/API1_FR05_Raw_AI_Cases.md.

---

### Interaction #06 — API 1 (FR-05): Phân tích Bảo mật (SEC-01..07) và bổ sung TC-FR05-25..32
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 13:48:33 +07:00`
- **Prompt:**
  ```text
  Đối với API 1 (FR-05: GET /api/products?search=), dựa vào các yêu cầu SEC-01 đến SEC-07 trong README.md và api_specification.md, hãy phân tích các kịch bản kiểm thử bảo mật trên endpoint GET /api/products?search= (gồm SQL Injection nối chuỗi truy vấn theo SEC-05, UNION-based SQLi dò bảng users/password theo SEC-01 & SEC-05, XSS payload theo SEC-04, chống rò rỉ Stack Trace/SQL error, xác thực truy cập công khai khi gửi kèm Bearer token sai, và chuỗi truy vấn cực dài gây quá tải). Bổ sung mục phân tích bảo mật và nối tiếp 8 test cases (từ TC-FR05-25 đến TC-FR05-32) trực tiếp vào bảng chung trong file test-cases/API1_FR05_Test_Cases.md.
  ```
- **AI Output:**
  Bổ sung Mục 3 Phân tích Kiểm thử Bảo mật (SEC-01..SEC-07) và thêm 8 test cases bảo mật (TC-FR05-25 đến TC-FR05-32) trực tiếp vào bảng chung trong test-cases/API1_FR05_Test_Cases.md.

---

### Interaction #07 — API 1 (FR-05): Phân tích JSON Schema Validation và chốt 38 ca kiểm thử ban đầu
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 13:55:14 +07:00`
- **Prompt:**
  ```text
  Hoàn tất phần thiết kế ca kiểm thử ban đầu cho API 1 (FR-05: GET /api/products?search=) bằng cách xây dựng lược đồ JSON Schema chuẩn dựa trên api_specification.md (Mục 3.1, 3.3) và README.md (FR-05, FR-15: kiểm tra kiểu dữ liệu mảng gốc, các trường bắt buộc id/name/price/category_id, ràng buộc price > 0, name không rỗng <= 255 ký tự, cấu trúc mảng rỗng hợp lệ khi không có kết quả, header Content-Type application/json, và không dư thừa trường nhạy cảm nội bộ). Bổ sung mục phân tích Schema Validation, nối tiếp 6 test cases (từ TC-FR05-33 đến TC-FR05-38) vào bảng chung trong test-cases/API1_FR05_Test_Cases.md (đạt tổng 38 ca), sau đó thực hiện Git Commit cho bước này.
  ```
- **AI Output:**
  Xây dựng Product JSON Schema (Draft-07) theo api_specification.md & FR-15 và bổ sung 6 ca kiểm thử Schema Validation (TC-FR05-33 đến TC-FR05-38) vào test-cases/API1_FR05_Test_Cases.md, hoàn tất đủ 38 ca kiểm thử ban đầu cho FR-05.

---

### Interaction #08 — API 1 (FR-05): Rà soát Audit 38 ca kiểm thử và hiệu chỉnh các ca INVALID/INCOMPLETE
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:03:29 +07:00`
- **Prompt:**
  ```text
  Sau khi rà soát 38 ca kiểm thử của API 1 (FR-05) trong test-cases/API1_FR05_Test_Cases.md đối chiếu với api_specification.md, README.md và dữ liệu seed trong database.js, hãy cập nhật kết quả Audit và hiệu chỉnh lại tài liệu như sau: 1. Bổ sung bảng kết quả Audit đánh nhãn đầy đủ cả 38 ca (25 VALID, 4 INVALID gồm TC-FR05-09/10/15/16, 9 INCOMPLETE gồm TC-FR05-03/04/05/06/07/08/17/22/24) kèm lý do giải thích chi tiết cho từng ca. 2. Chỉnh sửa trực tiếp cả 4 ca INVALID và 9 ca INCOMPLETE trong bảng danh sách ca kiểm thử chính (thay từ khóa giả định bằng dữ liệu thật MacBook Pro M3 / Samsung / Pro / iPhone 15 Pro Max / Bàn phím, sửa kỳ vọng TC-FR05-10/15/16 theo đúng đặc tả, chốt kỳ vọng rõ ràng cho TC-FR05-03, và thêm bước Teardown DELETE cho TC-FR05-17/22/24). 3. Thực hiện Git Commit và push cho bước Audit của FR-05.
  ```
- **AI Output:**
  Cập nhật Mục 6 Audit Log (25 VALID, 4 INVALID, 9 INCOMPLETE) kèm giải thích chi tiết từng ca và chuẩn hóa toàn bộ 38 ca kiểm thử trong test-cases/API1_FR05_Test_Cases.md dựa trên dữ liệu seed thực tế của database.js.

---

### Interaction #09 — API 1 (FR-05): Bổ sung 6 ca kiểm thử mở rộng (TC-FR05-39..44) và phân tích nguyên nhân bỏ sót
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:05:48 +07:00`
- **Prompt:**
  ```text
  Mở rộng bộ kiểm thử cho API 1 (FR-05: GET /api/products?search=) trong file test-cases/API1_FR05_Test_Cases.md bằng cách bổ sung 6 ca kiểm thử nâng cao (từ TC-FR05-39 đến TC-FR05-44) bao gồm: 1. TC-FR05-39: SQL LIKE Wildcard (% và _). 2. TC-FR05-40: HTTP Parameter Pollution trên Express.js. 3. TC-FR05-41: Chữ HOA tiếng Việt có dấu trên SQLite. 4. TC-FR05-42: Stored XSS state propagation (kèm Teardown). 5. TC-FR05-43: Cross-Pool state qua Cart -> Checkout -> Cancel. 6. TC-FR05-44: HTTP Verb Tampering trên /api/products (FR-12 & SEC-03). Trình bày bảng 6 ca mở rộng, phân tích nguyên nhân bỏ sót và thực hiện Git Commit.
  ```
- **AI Output:**
  Bổ sung Mục 7 gồm 6 ca kiểm thử mở rộng (TC-FR05-39 đến TC-FR05-44, nâng tổng số ca của API 1 lên 44 ca) kèm bảng phân tích chi tiết nguyên nhân bị bỏ sót theo phạm vi prompt, giới hạn mô hình với SQLite/Express và tương tác liên phân hệ.

---

### Interaction #10 — API 2 (FR-08): Thiết kế mô hình EP, BVA, State Transitions và 24 ca kiểm thử đầu tiên
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:08:42 +07:00`
- **Prompt:**
  ```text
  Bắt đầu thiết kế ca kiểm thử cho API 2 thuộc Pool B (FR-08: POST /api/checkout) vào file mới test-cases/API2_FR08_Test_Cases.md. Dựa trên api_specification.md (Mục 4.1-4.6, 5.1), README.md (FR-07, FR-08, FR-09, FR-10) và database.js: xây dựng mô hình EP & BVA, mô hình State Transitions (Cart -> Checkout -> Order State Machine FR-10 & Coupon FR-09) và thiết kế 24 ca kiểm thử đầu tiên (TC-FR08-01 đến TC-FR08-24).
  ```
- **AI Output:**
  Tạo file test-cases/API2_FR08_Test_Cases.md gồm phân tích EP/BVA cho shipping_address, total_amount, giỏ hàng; sơ đồ State Transitions kết nối FR-07, FR-08, FR-09, FR-10 và 24 ca kiểm thử đầu tiên (TC-FR08-01 đến TC-FR08-24).

---

### Interaction #11 — API 2 (FR-08): Phân tích Bảo mật, JSON Schema Validation và chốt 38 ca kiểm thử ban đầu
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:10:28 +07:00`
- **Prompt:**
  ```text
  Hoàn tất phần thiết kế 38 ca kiểm thử ban đầu cho API 2 (FR-08: POST /api/checkout) trong file test-cases/API2_FR08_Test_Cases.md bằng cách bổ sung mục Phân tích Kiểm thử Bảo mật (SEC-02, Price Tampering FR-08, IDOR, Mass Assignment, SEC-04, SEC-05), Phân tích JSON Schema Validation (Checkout Response & Order Entity Schema), nối tiếp 14 ca kiểm thử (TC-FR08-25 đến TC-FR08-38) đạt đủ 38 ca ban đầu, và thực hiện Git Commit.
  ```
- **AI Output:**
  Bổ sung Mục 3 (Security), Mục 4 (JSON Schema Validation) và 14 ca kiểm thử (TC-FR08-25 đến TC-FR08-38) vào test-cases/API2_FR08_Test_Cases.md, hoàn tất 38 ca kiểm thử ban đầu cho POST /api/checkout.

---

### Interaction #12 — API 2 (FR-08): Rà soát Audit 38 ca kiểm thử và hiệu chỉnh các ca INVALID/INCOMPLETE
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:14:30 +07:00`
- **Prompt:**
  ```text
  Thực hiện bước rà soát và hiệu chỉnh (Audit) cho 38 ca kiểm thử của API 2 (FR-08: POST /api/checkout) trong file test-cases/API2_FR08_Test_Cases.md: bổ sung Mục 6 Audit Log (26 VALID, 3 INVALID gồm TC-FR08-10/15/16, 9 INCOMPLETE gồm TC-FR08-01/02/04/05/06/07/12/28/33), chỉnh sửa trực tiếp các ca lỗi và thực hiện Git Commit.
  ```
- **AI Output:**
  Cập nhật Mục 6 Audit Log (26 VALID, 3 INVALID, 9 INCOMPLETE) kèm lý do chi tiết và hiệu chỉnh hoàn chỉnh toàn bộ 38 ca kiểm thử trong test-cases/API2_FR08_Test_Cases.md.

---

### Interaction #13 — API 2 (FR-08): Bổ sung 6 ca kiểm thử mở rộng (TC-FR08-39..44) và phân tích nguyên nhân bỏ sót
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:16:57 +07:00`
- **Prompt:**
  ```text
  Mở rộng bộ kiểm thử cho API 2 (FR-08: POST /api/checkout) trong file test-cases/API2_FR08_Test_Cases.md bằng cách bổ sung Mục 7 gồm 6 ca kiểm thử nâng cao (TC-FR08-39: Indirect Price Spoofing qua Cart; TC-FR08-40: Concurrent Double-Checkout Race Condition; TC-FR08-41: Cross-Actor Stale Cart khi Admin xóa SP; TC-FR08-42: Multi-User Cart Isolation & Order IDOR; TC-FR08-43: Negative Quantity Cart Offset; TC-FR08-44: Consistency với doanh thu FR-13) và thực hiện Git Commit.
  ```
- **AI Output:**
  Bổ sung Mục 7 gồm 6 ca kiểm thử mở rộng (TC-FR08-39 đến TC-FR08-44, nâng tổng số ca của API 2 lên 44 ca) kèm bảng giải thích nguyên nhân bị bỏ sót.

---

### Interaction #14 — API 3 (FR-17): Thiết kế mô hình EP, BVA, State Transitions và 24 ca kiểm thử đầu tiên
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:18:49 +07:00`
- **Prompt:**
  ```text
  Bắt đầu thiết kế ca kiểm thử cho API 3 thuộc Pool C (FR-17: POST /api/admin/coupons và DELETE /api/admin/coupons/:id) vào file mới test-cases/API3_FR17_Test_Cases.md. Dựa trên api_specification.md (Mục 5.1, 5.2, 6.4), README.md (FR-09, FR-12, FR-17) và database.js: xây dựng mô hình EP & BVA trên 6 trường POST và tham số :id của DELETE, mô hình State Transitions kết nối GET /api/coupons & POST /api/apply-coupon (C1..C5), và thiết kế 24 ca kiểm thử đầu tiên (TC-FR17-01 đến TC-FR17-24).
  ```
- **AI Output:**
  Tạo file test-cases/API3_FR17_Test_Cases.md gồm phân tích EP/BVA cho POST & DELETE /api/admin/coupons, sơ đồ State Transitions vòng đời Coupon kết nối FR-09 (C1..C5) và 24 ca kiểm thử đầu tiên (TC-FR17-01 đến TC-FR17-24).

---

### Interaction #15 — API 3 (FR-17): Phân tích Bảo mật RBAC, JSON Schema Validation và chốt 38 ca kiểm thử ban đầu
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:20:54 +07:00`
- **Prompt:**
  ```text
  Hoàn tất phần thiết kế 38 ca kiểm thử ban đầu cho API 3 (FR-17: POST /api/admin/coupons và DELETE /api/admin/coupons/:id) trong file test-cases/API3_FR17_Test_Cases.md bằng cách bổ sung mục Phân tích Bảo mật (FR-12, SEC-02, SEC-03 RBAC, JWT Tampering, SEC-04, SEC-05), Phân tích JSON Schema Validation, nối tiếp 14 ca kiểm thử (TC-FR17-25 đến TC-FR17-38) đạt đủ 38 ca ban đầu, và thực hiện Git Commit.
  ```
- **AI Output:**
  Bổ sung Mục 3 (Security RBAC & SQLi/XSS), Mục 4 (JSON Schema Validation khớp 8 cột bảng coupons) và 14 ca kiểm thử (TC-FR17-25 đến TC-FR17-38) vào test-cases/API3_FR17_Test_Cases.md.

---

### Interaction #16 — API 3 (FR-17): Rà soát Audit 38 ca kiểm thử và hiệu chỉnh các ca INVALID/INCOMPLETE
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:25:41 +07:00`
- **Prompt:**
  ```text
  Thực hiện bước rà soát và hiệu chỉnh (Audit) cho 38 ca kiểm thử của API 3 (FR-17: POST/DELETE /api/admin/coupons) trong file test-cases/API3_FR17_Test_Cases.md: bổ sung Mục 6 Audit Log (25 VALID, 3 INVALID gồm TC-FR17-01/14/20, 10 INCOMPLETE gồm TC-FR17-02/04/05/08/10/11/12/19/24/33), chỉnh sửa trực tiếp các ca lỗi và thực hiện Git Commit.
  ```
- **AI Output:**
  Cập nhật Mục 6 Audit Log (25 VALID, 3 INVALID, 10 INCOMPLETE) kèm lý do chi tiết và hiệu chỉnh hoàn chỉnh toàn bộ 38 ca kiểm thử trong test-cases/API3_FR17_Test_Cases.md.

---

### Interaction #17 — API 3 (FR-17): Bổ sung 6 ca kiểm thử mở rộng (TC-FR17-39..44) và phân tích nguyên nhân bỏ sót
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:31:43 +07:00`
- **Prompt:**
  ```text
  Mở rộng bộ kiểm thử cho API 3 (FR-17: POST/DELETE /api/admin/coupons) trong file test-cases/API3_FR17_Test_Cases.md bằng cách bổ sung Mục 7 gồm 6 ca kiểm thử nâng cao (TC-FR17-39: Cross-Field Fixed Discount > Min Order; TC-FR17-40: Referential Integrity với coupon_usage; TC-FR17-41: Case & Whitespace UNIQUE Bypass; TC-FR17-42: Coupon Usage IDOR & C4/C5 Bypass; TC-FR17-43: Same-Day Expiration Boundary C2; TC-FR17-44: SQLite Dynamic Type Affinity Float Validation) và thực hiện Git Commit.
  ```
- **AI Output:**
  Bổ sung Mục 7 gồm 6 ca kiểm thử mở rộng (TC-FR17-39 đến TC-FR17-44, nâng tổng số ca của API 3 lên 44 ca và trọn bộ 3 API đạt 132 ca) kèm bảng giải thích nguyên nhân bị bỏ sót.

---

### Interaction #18 — Giai đoạn 4 (Bước 4.1): Xây dựng Postman Collection 132 ca, chạy Newman trên localhost:3000, xuất Excel & Bug Report
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 14:53:47 +07:00`
- **Prompt:**
  ```text
  Thực hiện Bước 4.1 — Xây dựng bộ kiểm thử Postman và chạy Newman thực tế trên http://localhost:3000 cho toàn bộ 132 ca kiểm thử của 3 API (FR-05, FR-08, FR-17), xuất newman-report.html, phân tích Genuine Bugs vào reports/Bug_Report.md, xuất file Excel TestCases_And_Summary_23120199_M3.xlsx và thực hiện Git Commit.
  ```
- **AI Output:**
  Tạo postman/EShop_M3_Collection.json (132 ca + X-Student-Id: 23120199), postman/data_partitions.csv, chạy Newman trên http://localhost:3000 đạt 79 PASS / 53 FAIL (0 script error), phát hiện 16 Genuine Bugs (trong đó 8/16 bugs bắt được từ các ca tự mở rộng), xuất reports/Bug_Report.md và test-cases/TestCases_And_Summary_23120199_M3.xlsx.

---

### Interaction #19 — Giai đoạn 4 (Bước 4.3): Tích hợp CI/CD GitHub Actions và thực thi 2 Commit mẫu
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 15:05:55 +07:00`
- **Prompt:**
  ```text
  Thực hiện tích hợp CI/CD trên GitHub Actions theo đúng yêu cầu Mục 6 và Mục 14 của đề bài: xây dựng .github/workflows/api-tests.yml, tạo Commit mẫu 1 hiển thị đúng 1 test case FAIL, tạo Commit mẫu 2 hiển thị PASS 100%, và viết báo cáo vào reports/CICD_Report.md.
  ```
- **AI Output:**
  Tạo .github/workflows/api-tests.yml, postman/ci.postman_environment.json, scripts/build_ci_collection.py; đẩy Commit mẫu #1 (b34986f — 1 failing test case TC-FR17-27) và Commit mẫu #2 (66f3e7c — 100% 79 regression cases + 8 Data-Driven iterations passing), và xuất báo cáo reports/CICD_Report.md.

---

### Interaction #20 — Giai đoạn 5: Thiết kế kiến trúc, mã giả, hiện thực generator.py và Agent Skill G9.5
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 15:11:19 +07:00`
- **Prompt:**
  ```text
  Thực hiện Giai đoạn 5 — Thiết kế và hiện thực bộ sinh ca kiểm thử API tự động cho hệ thống EShop (Agent Skill mức G9.5, không tự sinh file ảnh sơ đồ): viết design_and_pseudocode.md, generator.py, agent-skill/skill/SKILL.md, chạy thử sinh mẫu và thực hiện Git Commit.
  ```
- **AI Output:**
  Tạo agent-skill/design_and_pseudocode.md (kiến trúc 5 tầng & mã giả chi tiết), agent-skill/generator.py (chạy thử sinh tự động 53 ca kiểm thử đã qua Self-Audit Gate + Postman Collection JSON cho POST /api/admin/coupons), và agent-skill/skill/SKILL.md.

---

### Interaction #21 — Giai đoạn 6: Hoàn thiện AI Critique (261 từ), Main_Report.md, OpenAPI 3.0 và git_commit_log.txt
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-12-01 15:27:17 +07:00`
- **Prompt:**
  ```text
  Thực hiện Giai đoạn 6 — Hoàn thiện toàn bộ hồ sơ báo cáo cuối cùng của bài tập HW06 cho thành viên M3 (MSSV: 23120199): viết AI Critique (200-300 từ), Main_Report.md, openapi/eshop_m3_openapi.yaml + openapi_audit_notes.md, cập nhật README.md và xuất git_commit_log.txt.
  ```
- **AI Output:**
  Hoàn thành đoạn văn AI Critique chính xác 261 từ trong reports/AI_Critique_and_Audit_Report.md, biên soạn reports/Main_Report.md, tạo openapi/eshop_m3_openapi.yaml + openapi_audit_notes.md, cập nhật README.md và xuất git_commit_log.txt.

---

### Interaction #22 — Đánh giá codebase so với đề bài & kế hoạch, gợi ý hoàn thiện
- **AI Tool:** Google Antigravity (Claude Opus 5.5)
- **Date & Time:** `2026-12-03 09:10:48 +07:00`
- **Prompt:**
  ```text
  Đọc đề bài và cách kế hoạch thực hiện cho phần này, tiến hành đánh giá codebase hiện tại và viết thêm gợi ý chỉnh sửa các nội dung đã có và hoàn thiện các phần nội dung còn lại
  ```
- **AI Output:**
  Tạo docs/Danh_Gia_Codebase_HW06_M3.md: bảng đối chiếu 14 yêu cầu đề bài; 6 vấn đề nghiêm trọng (nhãn Human Extended/Audit do AI đề xuất mâu thuẫn với log, AI Critique do AI viết, khai Mock/Monitor chưa làm, thiếu ảnh/Issues/sơ đồ/PDF, AI output trong Audit chỉ là tóm tắt, quyết định thiết kế Agent Skill cần là của sinh viên); 10 lỗi kỹ thuật/nhất quán (TC-FR17-19..21 lệch collection, TC-FR08-44 assertion yếu, TC-FR17-43 thiếu Today, kết luận race condition TC-FR08-40 chưa chứng minh...); checklist 10 bước hoàn thiện.
