# Thiết kế và Mã giả Bộ Sinh Kiểm thử API Tự động (Agent Skill)

- **Mã số sinh viên:** `23120199` (thành viên `M3`)
- **Hệ thống mục tiêu:** EShop SUT (`api_specification.md`, `README.md` chứa SRS, `backend/database.js`)
- **Mã nguồn:** [`../scripts/generator.py`](../scripts/generator.py) - **bộ sinh dựa trên quy tắc, không gọi LLM**. Phần "AI" nằm ở tác tử (Antigravity) nạp [`SKILL.md`](../SKILL.md): tác tử chạy bộ sinh, tự viết thêm ca ở bước 2 và rà soát từng lỗi ở bước 4.
- **Video Demo thực thi trực tiếp (YouTube):** https://www.youtube.com/watch?v=24RDTGK6VhY

---

## 1. Động lực thiết kế (rút ra từ việc kiểm duyệt 114 ca ban đầu của M3)

Khi để LLM sinh test trực tiếp từ đặc tả, bản audit của M3 ghi nhận 4 nhóm lỗi lặp lại:
1. **Bịa tham số ngoài đặc tả:** tự thêm `?category_id=1`, `coupon_code`, `payment_method`, `PUT /api/admin/coupons/:id`.
2. **Lệch dữ liệu thật và thời gian thật:** tìm từ khóa `"Áo"` trên cửa hàng điện tử, chép ngày `2025-01-31` khi hệ thống đã sang năm 2026.
3. **Không dọn dữ liệu:** tạo bản ghi có ràng buộc `UNIQUE` (`coupons.code`) mà quên bước xóa, nên chạy lại bị kẹt.
4. **Chỉ nhìn từng endpoint:** bỏ sót wildcard `%` `_` của `LIKE`, chữ HOA tiếng Việt trên SQLite, kiểu dữ liệu `price`.

Bộ sinh biến mỗi bài học trên thành một quy tắc có thể kiểm tra được bằng code (xem mục 3, cổng tự kiểm).

---

## 2. Kiến trúc: 5 giai đoạn

![Sơ đồ kiến trúc bộ sinh kiểm thử API](./generator_architecture.png)

### Các quyết định thiết kế trọng tâm

1. **Tách quy tắc tất định khỏi suy luận của tác tử:** Đưa toàn bộ việc đọc đặc tả, sinh phân vùng cơ sở và dựng lược đồ JSON về code quy tắc (`generator.py`) thay vì gọi LLM trực tiếp trong script, nhằm loại bỏ việc bịa tham số ngoài đặc tả; tác tử AI chỉ đảm nhận viết thêm ca mở rộng liên phân hệ và phân tích kết quả chạy.
2. **Phân loại endpoint thành 4 dạng (`search` / `pathid` / `body` / `plain`) trước khi chọn mẫu:** Đảm bảo không gắn nhầm JSON body hay áp mẫu chuyển trạng thái xóa/sửa lên các endpoint chỉ đọc (`GET`).
3. **Từ chối xuất file khi dưới 35 ca thay vì nhân bản cho đủ số lượng:** Mọi ca kiểm thử đi qua cổng tự kiểm đều phải có chữ ký request độc lập (`seen`); với endpoint không có tham số đầu vào như `GET /api/coupons`, công cụ dừng và báo rõ giới hạn thay vì sinh các ca trùng lặp vô nghĩa.
4. **Đóng gói Collection tự chủ hoàn toàn khi chạy Newman:** Tự động gắn hàm đăng nhập lấy token (`adminToken`, `userToken`), kịch bản tạo dữ liệu tạm (`coupon`, `product`, `order`, tài khoản thứ hai kiểm tra `IDOR`) và header `X-Student-Id` ngay trong Pre-request Script để Collection chạy độc lập không bị lỗi `401` hay thiếu dữ liệu.
5. **Không tự động sửa các assertion bị fail ở bước `--verify-newman`:** Công cụ chỉ báo lỗi kỹ thuật khi có `script_errors` hoặc `transport_errors`; mọi assertion fail được giữ nguyên để người kiểm thử phân định rõ giữa kỳ vọng chưa sát đặc tả và lỗi thật của SUT.

**Cấu trúc của sơ đồ (đúng với code hiện tại):**

| Khối | Tên | Việc thực sự làm trong `generator.py` | Hàm |
| :-: | :--- | :--- | :--- |
| Vào | 4 nguồn | `api_specification.md`, `README.md` (SRS), `database.js`, đồng hồ hệ thống và `--student-id` | `main()` |
| 1 | Đọc ngữ cảnh | Cắt đoạn đặc tả của endpoint (đến tiêu đề kế tiếp), lấy query param và JSON mẫu; suy ra mức phân quyền; đọc cột, kiểu cột, dữ liệu seed; lấy các mục `FR-xx` liên quan và bảng `SEC-xx` từ SRS; **xác định dạng endpoint** `search` / `pathid` / `body` / `plain` | `parse_ground_truth()`, `extract_srs_rules()` |
| 2 | Sinh ca theo 4 kỹ thuật | EP/BVA, chuyển trạng thái, bảo mật SEC-01..07, lược đồ JSON; mỗi kỹ thuật chọn mẫu theo dạng endpoint | `generate_test_suite()` |
| 3 | Cổng tự kiểm | Bỏ ca trùng request; chỉ gửi body với POST/PUT/PATCH; sửa ngày hết hạn cũ thành năm sau; cô lập mã UNIQUE; gắn teardown; **từ chối ghi file nếu dưới 35 ca** | `add()`, `sanitize_baseline_body()`, `main()` |
| 4 | Xuất kết quả | Markdown (có SRS liên quan, tiền điều kiện từng ca) và Postman Collection v2.1 tự đăng nhập, tự tạo dữ liệu tạm, gắn `X-Student-Id` | `export_outputs()` |
| 5 | Kiểm chứng (tùy chọn) | `--verify-newman`: chạy Newman, báo lỗi script / lỗi kết nối; **liệt kê assertion fail, không tự sửa** | `verify_with_newman()` |

Luồng: Vào -> 1 -> 2 -> 3 -> 4 -> 5 -> (tác tử và người rà soát audit từng assertion fail: sai kỳ vọng hay lỗi thật của SUT).

**Dạng endpoint và các nhóm ca sinh ra:**

| Dạng | Ví dụ | EP/BVA | Trạng thái | Bảo mật | Schema |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `search` | `GET /api/products` | 25 ca từ khóa (hoa/thường, UTF-8, NFD, `%`, `_`, biên 255/256, null-byte) | HEAD, PATCH, OPTIONS | JWT lạ, HPP, UNION, SQLi, XSS, ký tự lạ, chuỗi 4096 | mảng khớp bảng, `price` kiểu số |
| `pathid` | `DELETE /api/admin/coupons/:id`, `GET /api/orders/:id` | 24 dạng id sai (0, âm, chữ, số thực, tràn int32, SQLi, path traversal, ...), id có thật | xóa, xóa lặp (cần tạo dữ liệu tạm); động từ không hỗ trợ | không token, JWT sai, RBAC, JWT giả admin, IDOR hai tài khoản | lỗi JSON, bản ghi không thừa cột |
| `body` | `POST /api/admin/coupons`, `POST /api/checkout` | thiếu trường, rỗng, khoảng trắng, null, sai kiểu, số lớn, biên số, enum, ngày sai, thuộc tính lạ, JSON hỏng, gốc là mảng/chuỗi, body 120 KB | tạo, gửi lặp, động từ không hỗ trợ | như trên + giả mạo tổng tiền, mass assignment, SQLi, XSS | phản hồi là object có id |
| `plain` | `GET /api/coupons` | không có tham số để phân vùng | - | chỉ các ca xác thực | - |

Với dạng `plain` bộ sinh **không đủ 35 ca độc lập** nên từ chối ghi (đúng quy tắc không nhân bản ca).

---

## 3. Mã giả (khớp với `generator.py`)

```text
ALGORITHM GenerateEndpointTestSuite
INPUT   spec_doc, srs_doc, db_file, target ("METHOD /path"), student_id, allow_fewer, verify
OUTPUT  markdown_spec, postman_collection

BEGIN
    // ---- Stage 1: ground truth -> EndpointIR ----
    (method, path)  <- Split(target)
    auth_level      <- InferAuthLevel(method, path)                 // PUBLIC | USER | ADMIN
    section         <- TextFrom(spec_doc, path) UNTIL next heading  // never reads the previous endpoint's sample
    query_params    <- FindQueryParams(section)
    body_sample     <- FindFirstJsonBlock(section)
    mode            <- IF ":id" IN path                          THEN "pathid"
                       ELSE IF method = GET AND "search" IN query_params THEN "search"
                       ELSE IF method IN {POST, PUT, PATCH}      THEN "body"
                       ELSE "plain"
    columns, types, seeds <- ReadTable(db_file, path)
    fr_rules, sec_rules   <- ReadSRS(srs_doc, path)               // FR sections matching the path + SEC table
    today           <- SystemClock()
    ir              <- EndpointIR(method, path, auth_level, mode, query_params, body_sample,
                                  columns, types, seeds, fr_rules, sec_rules, today.year)

    cases <- []   seen <- {}

    // ---- Stage 3 (gate) lives inside Add(), so every case passes it ----
    FUNCTION Add(case)
        IF case.method NOT IN {POST, PUT, PATCH}  THEN case.body <- NONE
        IF case.setup IS NOT EMPTY                THEN wrap each setup script in its own block
        IF Signature(case) IN seen                THEN RETURN          // no duplicate requests
        seen.Add(Signature(case)); cases.Append(case)
    END FUNCTION

    // ---- Stage 2: four techniques, chosen by mode ----
    // 1. Equivalence partitions and boundary values
    IF mode = "search"  THEN AddSearchPartitions(ir)           // keywords, case, UTF-8, NFD, %, _, 255/256, null-byte
    IF mode = "pathid"  THEN AddIdPartitions(ir)               // 0, -1, abc, 1.5, overflow, SQLi, traversal, existing id
    IF mode = "body"    THEN
        base <- SanitizeBaseline(ir.body_sample)              // date -> next year, unique code isolated
        FOR EACH field IN ir.body_sample DO
            AddSingleFault(missing, empty, whitespace, null, wrong type, huge, boundary, enum, bad date)
        AddMalformedJson(), AddArrayRoot(), AddOversizedBody()

    // 2. State transitions (only endpoints that change state)
    IF mode = "body"   THEN AddCreate(), AddDoubleSubmit(), AddUnsupportedVerbs()
    IF mode = "pathid" THEN
        factory <- FactoryFor(path)                            // coupon | product | order, else NONE
        IF factory AND method = DELETE THEN AddDeleteExisting(factory), AddDoubleDelete(factory)
        AddUnsupportedVerbs()
    AddCorsPreflight()

    // 3. Security SEC-01..SEC-07
    IF auth_level IN {USER, ADMIN} THEN AddNoToken(), AddInvalidJwt()
    IF auth_level = ADMIN          THEN AddRoleEscalation(), AddForgedAdminJwt()
    IF mode = "pathid" AND auth_level = USER AND factory THEN AddIdorWithSecondUser(factory)
    IF mode = "body" AND "total_amount" IN fields THEN AddPriceTampering()   // read the order back
    FOR kind IN {sqli, union, xss, odd_chars, large_input} DO AddInjection(kind, mode)

    // 4. Schema validation (schema built from column types of database.js)
    AddSchemaCases(ir, JsonSchemaDraft07(columns, types, additionalProperties = false))

    // ---- Stage 3: minimum count ----
    IF Length(cases) < 35 AND NOT allow_fewer THEN
        PRINT "not enough distinct cases"; EXIT WITH ERROR           // never pad with duplicates

    // ---- Stage 4: export ----
    markdown_spec      <- Render(cases, ir.fr_rules, ir.sec_rules)
    postman_collection <- Compile(cases)    // collection pre-request: log in admin + user once,
                                            // inject X-Student-Id, console.log; per case: setup scripts,
                                            // status assertion, extra assertions, teardown

    // ---- Stage 5: optional ----
    IF verify THEN
        report <- RunNewman(postman_collection)
        PRINT script_errors, transport_errors, assertion failures
        // assertion failures are NOT repaired automatically:
        // the agent / tester decides "wrong expectation" or "genuine SUT bug"

    RETURN markdown_spec, postman_collection
END
```

---

## 4. Giới hạn đã biết

- Bộ sinh **không gọi LLM**. Các ca cần đọc hiểu văn xuôi của SRS (ví dụ 5 điều kiện C1..C5 của `FR-09`), ca nhiều bước giữa các endpoint và ca song song/TOCTOU phải do tác tử hoặc người viết thêm (bước 2 trong `SKILL.md`).
- Dữ liệu tạm (factory) chỉ có cho coupon, sản phẩm, đơn hàng. Endpoint theo id của tài nguyên khác (danh mục, người dùng) chỉ có các ca id sai và ca bảo mật.
- Endpoint dạng `plain` không đạt 35 ca độc lập và bị từ chối.
- Kỳ vọng mã trạng thái lấy theo đặc tả và quy ước REST; vài ca có kỳ vọng rộng (`[400, 404]`) vì đặc tả không nêu cụ thể.
- Một assertion fail có thể là sai kỳ vọng của bộ sinh, không nhất thiết là lỗi của SUT; mọi trường hợp phải audit tay.

## 5. Cách dùng

```bash
python .agents/skills/eshop-api-test-generator/scripts/generator.py \
  --spec eshop-sut/api_specification.md --srs eshop-sut/README.md --db eshop-sut/backend/database.js \
  --endpoint "DELETE /api/admin/coupons/:id" --student-id 23120199 \
  --out-dir .agents/skills/eshop-api-test-generator/examples \
  --verify-newman --env postman/local.postman_environment.json
```

Kết quả sinh sẵn trong [`../examples/`](../examples/): `GET /api/products`, `POST /api/checkout`, `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` (mỗi endpoint một file `_Cases.md` và một file `_Collection.json`).
