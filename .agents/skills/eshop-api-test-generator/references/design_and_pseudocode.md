# Thiết kế Kiến trúc & Mã giả Bộ Sinh Kiểm thử API Tự động (`G9.5 — Create`)

- **Mã số sinh viên:** `23120199`
- **Vai trò phân công nhóm:** Thành viên `M3`
- **Hệ thống mục tiêu:** EShop SUT (`api_specification.md` + `README.md` SRS + `database.js` Seed Schema)

---

## 1. Động lực Thiết kế (Rút ra từ Thực tiễn Kiểm duyệt 3 API của M3)

Qua quá trình thực hiện và kiểm duyệt (`Audit`) 114 ca kiểm thử ban đầu trên `FR-05`, `FR-08` và `FR-17`, việc giao phó cho mô hình ngôn ngữ lớn (LLM) sinh test trực tiếp mà thiếu tầng kiểm soát kỹ thuật thường mắc phải **4 nhóm lỗi hệ thống**:
1. **Bịa đặt tham số ngoài đặc tả (`Parameter Hallucination`):** Tự thêm `?category_id=1` vào `GET /api/products`, tự chèn `coupon_code` / `payment_method` vào `POST /api/checkout`, hoặc tự gọi `PUT /api/admin/coupons/:id` không tồn tại.
2. **Lệch miền dữ liệu mẫu & thời gian thực (`Context Drift`):** Tìm từ khóa `"Áo"` trên cửa hàng điện tử, hoặc chép nguyên ngày quá hạn `"2025-01-31"` từ tài liệu cũ khi hệ thống đang chạy ở năm `2026`.
3. **Ô nhiễm trạng thái khi chạy lặp (`Missing Teardown & State Collision`):** Tạo bản ghi có ràng buộc `UNIQUE` (`coupons.code`) nhưng quên sinh bước `DELETE` dọn dẹp, hoặc dùng chung 1 mã `max_uses_per_user = 1` cho nhiều ca kiểm thử liên tiếp.
4. **Bỏ sót lỗ hổng liên API & đặc thù SQLite (`Single-Endpoint Blindness`):** Bỏ sót `Indirect Price Spoofing` qua giỏ hàng, `SQL LIKE %` wildcard, giới hạn chữ HOA tiếng Việt của `SQLite`, và `IDOR` qua `body.user_id`.

Từ đó, **Bộ Sinh Kiểm thử API Tự động (`EShop AI Test Generator`)** được thiết kế theo kiến trúc **Đường ống Đa Pha Có Kiểm chứng (`5-Stage Verifiable Generation Pipeline`)** thay vì một lời nhắc đơn lẻ (*single-shot prompt*).

---

## 2. Sơ đồ Kiến trúc Hệ thống (Self-Drawn Diagram)

> **Lưu ý tuân thủ Mục 7 & Mục 11:** Sơ đồ kiến trúc 5 tầng của Agent Skill được lưu tại [`./generator_architecture.png`](./generator_architecture.png) *(kèm tệp thiết kế gốc Draw.io tại [`./generator_architecture.drawio`](./generator_architecture.drawio))*.

![Kiến trúc Bộ sinh Kiểm thử API Tự động 5 Tầng](./generator_architecture.png)

### Mô tả 5 Khối Kiến trúc Chính:
1. **Tầng 1 — `Context & Spec Ingestion Parser` (Bộ Phân tích Đặc tả & Ngữ cảnh Thực):**
   - Đọc đồng thời 3 nguồn sự thật (*Ground Truth*): `api_specification.md` (Endpoint, HTTP Method, Request JSON mẫu), `README.md` (Ràng buộc nghiệp vụ `FR-01..20`, Máy trạng thái `FR-10`, Bảo mật `SEC-01..07`) và `database.js` (Lược đồ cột SQLite, khóa `UNIQUE`, dữ liệu seed thực tế) cùng đồng hồ hệ thống (`System Clock`).
   - Xuất ra cấu trúc trung gian chuẩn hóa: **`EndpointIR` (Intermediate Representation)**.
2. **Tầng 2 — `Multi-Strategy Prompt & Rule Orchestrator` (Bộ Điều phối Sinh Đa Chiến lược — 4 Nhánh Song song):**
   - **Nhánh A (`Domain EP & BVA Engine`):** Sinh phân vùng tương đương đơn lỗi (*Single-Fault*) và giá trị biên cho từng tham số trong `EndpointIR`, đồng thời tự động cộng thêm kiểm thử `SQLite Type Affinity` (số thực trên cột `INTEGER`, chuẩn hóa hoa/thường `UTF-8`).
   - **Nhánh B (`State & Cross-Pool Graph Traverser`):** Dựng đồ thị trạng thái (`Create -> Read -> Update/Apply -> Delete -> Double-Delete`) và tương tác chéo liên phân hệ (`Cart <-> Checkout <-> Order`).
   - **Nhánh C (`Adversarial Security Engine — SEC-01..07`):** Ánh xạ tự động: nếu Public query $\rightarrow$ bơm `SQLi` + `SQL LIKE %` + `XSS` + `HPP`; nếu Auth User $\rightarrow$ bơm thiếu Token (`401`), Token giả, `IDOR`, `Price Tampering`; nếu Admin $\rightarrow$ bắt buộc sinh ca `Role Escalation` dùng `userToken` (`403 Forbidden`).
   - **Nhánh D (`JSON Schema Synthesizer`):** Tổng hợp lược đồ `JSON Schema Draft-07` từ bảng SQLite tương ứng (`additionalProperties: false` cho Entity, `anyOf` linh hoạt cho phản hồi ghi).
3. **Tầng 3 — `Deterministic Self-Audit & Anti-Hallucination Gate` (Cổng Tự Kiểm duyệt & Chống Ảo giác):**
   - Đối chiếu mọi tham số sinh ra với `AllowedParamsWhitelist` của `api_specification.md` (nếu lệch $\rightarrow$ chuyển sang kiểm thử `Unknown Property Tolerance` thay vì kỳ vọng lọc/bắt lỗi sai).
   - Kiểm tra mọi hằng số ngày tháng còn hạn so với `CURRENT_DATE` và mọi từ khóa tìm kiếm tồn tại thật trong `SeedCatalog`.
   - Tự động đính kèm bước **`Teardown (DELETE)`** cho mọi ca `POST` sinh dữ liệu vào bảng có khóa `UNIQUE` và đảm bảo tổng số ca đạt ngưỡng **$\ge 35$ ca/API**.
4. **Tầng 4 — `Executable Artifact Compiler` (Bộ Biên dịch Sản phẩm Thực thi):**
   - Xuất bảng đặc tả Markdown (`.md`) thống nhất mã số `TC-<FR>-01..N`.
   - Biên dịch trực tiếp ra **Postman Collection v2.1 (`.json`)** tích hợp sẵn Collection-level Pre-request Script gắn cứng `X-Student-Id: <StudentID>` và assertions `Chai` + `Ajv JSON Schema`.
5. **Tầng 5 — `Optional Live Newman Verification Loop` (Vòng Phản hồi Thực thi Newman):**
   - Chạy thử Newman kiểm tra `testScripts.failed == 0` để đảm bảo không có lỗi cú pháp script trước khi bàn giao cho kiểm thử viên con người rà soát lần cuối.

---

## 3. Mã Giả Thiết Kế Chi Tiết (Pseudocode)

```text
ALGORITHM: GenerateVerifiedAPITestSuite
INPUT:
    spec_doc        : MarkdownFile   // api_specification.md
    srs_doc         : MarkdownFile   // README.md (FR-01..20, SEC-01..07)
    db_seed_file    : SourceFile     // database.js (SQLite tables & seed rows)
    target_endpoint : String         // Ví dụ: "POST /api/admin/coupons"
    student_id      : String         // Ví dụ: "23120199"
    llm_client      : OptionalLLM    // Kết nối LLM theo từng bước kỹ thuật

OUTPUT:
    markdown_spec   : File           // Bảng đặc tả >= 35 ca kiểm thử đã chuẩn hóa
    postman_col     : JSONFile       // Postman Collection v2.1 gắn X-Student-Id

BEGIN
    // ── GIAI ĐOẠN 1: TRÍCH XUẤT NGỮ CẢNH & BIỂU DIỄN TRUNG GIAN (EndpointIR) ──
    endpoint_meta   <- ParseEndpointSpec(spec_doc, target_endpoint)
    fr_constraints  <- ExtractMatchingFRAndSECRules(srs_doc, target_endpoint)
    db_context      <- ExtractTableSchemaAndSeedData(db_seed_file, endpoint_meta.resource)
    today           <- SystemClock.CurrentDate()

    ir <- BuildEndpointIR(
        method          = endpoint_meta.method,
        path            = endpoint_meta.path,
        auth_level      = InferAuthLevel(endpoint_meta, fr_constraints), // PUBLIC | USER | ADMIN
        allowed_params  = endpoint_meta.query_params UNION endpoint_meta.body_fields,
        db_columns      = db_context.columns,
        unique_keys     = db_context.unique_columns,
        seed_samples    = db_context.seed_rows,
        current_date    = today
    )

    raw_cases <- EmptyList()

    // ── GIAI ĐOẠN 2: DẪN DẮT SINH KIỂM THỬ ĐA CHIẾN LƯỢC (4 NHÁNH KỸ THUẬT) ──
    // 2A. Phân vùng tương đương đơn lỗi (Single-Fault EP) & Giá trị biên (BVA)
    raw_cases.AppendAll(GenerateHappyPathCases(ir))
    FOR EACH param IN ir.allowed_params DO
        valid_base_payload <- BuildValidBaselinePayload(ir, current_date = today + 365_DAYS)
        partitions <- DeriveEquivalenceAndBoundaryValues(param, fr_constraints, db_context)
        FOR EACH p_val IN partitions DO
            // Đảm bảo 5 trường còn lại luôn hợp lệ (Single-Fault Principle)
            payload <- OverrideSingleField(valid_base_payload, param.name, p_val)
            raw_cases.Append(CreateTestCase("EP/BVA", ir, payload, p_val.expected_status))
        END FOR
    END FOR

    // 2B. Chuyển đổi trạng thái (State Machine & Cross-Endpoint Lifecycle)
    state_graph <- BuildLifecycleGraph(ir, spec_doc, fr_constraints)
    FOR EACH transition_path IN state_graph.AllTransitions() DO
        // Bao phủ: S0->S1 (Create), S1->S2 (Apply/Update), Boundary C3/C5, S1->S3 (Delete), Double-Delete
        raw_cases.Append(CreateStateTransitionCase(ir, transition_path))
    END FOR

    // 2C. Kiểm thử Bảo mật Đối kháng (SEC-01..SEC-07 + SQLite/Express Nuances)
    IF ir.auth_level IN [USER, ADMIN] THEN
        raw_cases.Append(CreateAuthMissingCase(ir, expected = 401))
        raw_cases.Append(CreateInvalidJWTCase(ir, expected = [401, 403]))
    END IF
    IF ir.auth_level == ADMIN THEN
        // Bắt buộc kiểm tra SEC-03 & FR-12: dùng userToken gọi API Admin phải trả 403
        raw_cases.Append(CreateRoleEscalationCase(ir, actor = "regular_user", expected = 403))
        raw_cases.Append(CreateForgedAdminJWTCase(ir, expected = [401, 403]))
    END IF
    raw_cases.AppendAll(GenerateSQLiAndWildcardCases(ir))      // SEC-05: ', OR 1=1, UNION, % wildcard
    raw_cases.AppendAll(GenerateXSSAndDisclosureCases(ir))     // SEC-04 & SQLITE_ERROR leak check
    raw_cases.AppendAll(GenerateCrossFieldAndTamperingCases(ir, llm_client)) // Price tampering, IDOR

    // 2D. Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)
    entity_schema   <- SynthesizeDraft07Schema(ir.db_columns, strict = TRUE)
    response_schema <- SynthesizeFlexibleMutationSchema(ir)    // Dùng anyOf cho id / orderId
    raw_cases.AppendAll(GenerateSchemaValidationCases(ir, entity_schema, response_schema))

    // ── GIAI ĐOẠN 3: CỔNG TỰ KIỂM DUYỆT & CHỐNG ẢO GIÁC (SELF-AUDIT GATE) ──
    verified_cases <- EmptyList()
    used_single_use_codes <- EmptySet()

    FOR EACH tc IN raw_cases DO
        // Rule 1: Chặn giả định sai trên tham số không có trong đặc tả
        IF tc.UsesParamOutside(ir.allowed_params) AND tc.expected_status == 400 THEN
            tc <- ConvertToUnknownPropertyToleranceTest(tc, expected_status = 200)
        END IF

        // Rule 2: Chặn ngày hết hạn quá khứ vô ý trong ca Happy Path
        IF tc.is_positive_case AND tc.HasExpiredDate(today) THEN
            tc.UpdateDateField(today + 365_DAYS)
        END IF

        // Rule 3: Đảm bảo từ khóa tìm kiếm khớp dữ liệu seed thật trong database.js
        IF tc.is_positive_search AND NOT ir.seed_samples.Matches(tc.search_keyword) THEN
            tc.ReplaceKeywordWithRealSeedSample(ir.seed_samples)
        END IF

        // Rule 4: Chống xung đột trạng thái mã dùng 1 lần & tự động chèn Teardown DELETE
        IF tc.MutatesUniqueTable(ir.unique_keys) THEN
            tc.AssignUniqueIsolatedCode(used_single_use_codes)
            tc.AttachTeardownDeleteStep()
        END IF

        verified_cases.Append(tc)
    END FOR

    ASSERT Length(verified_cases) >= 35

    // ── GIAI ĐOẠN 4: BIÊN DỊCH MARKDOWN & POSTMAN COLLECTION V2.1 ──
    markdown_spec <- RenderMarkdownSpecification(verified_cases, ir, entity_schema)
    postman_col   <- CompilePostmanCollectionV21(
        cases             = verified_cases,
        collection_header = {"X-Student-Id": student_id},
        enable_console_log = TRUE
    )

    RETURN markdown_spec, postman_col
END
```

---

## 4. Hướng dẫn Sử dụng Công cụ Đã Hiện thực (`scripts/generator.py` & `SKILL.md`)

### Chạy trực tiếp qua dòng lệnh CLI:
```bash
python .agents/skills/eshop-api-test-generator/scripts/generator.py \
  --spec eshop-sut/api_specification.md \
  --srs eshop-sut/README.md \
  --db eshop-sut/backend/database.js \
  --endpoint "POST /api/admin/coupons" \
  --student-id 23120199 \
  --out-dir .agents/skills/eshop-api-test-generator/examples
```
Kết quả sinh tự động trong `.agents/skills/eshop-api-test-generator/examples/`:
1. `Generated_POST_api_admin_coupons_Cases.md`: Tài liệu đặc tả đầy đủ $\ge 36$ ca kiểm thử đã qua cổng `Self-Audit Gate`.
2. `Generated_POST_api_admin_coupons_Collection.json`: File Postman Collection v2.1 sẵn sàng chạy ngay với `newman run` kèm header `X-Student-Id: 23120199`!
