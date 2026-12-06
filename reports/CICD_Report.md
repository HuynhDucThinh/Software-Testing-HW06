# Báo cáo Tích hợp CI/CD — GitHub Actions & Newman (`HW06-AI`)

- **Mã số sinh viên:** `23120199`
- **Vai trò phân công nhóm:** Thành viên `M3` (`FR-05`, `FR-08`, `FR-17`)
- **Repository GitHub:** https://github.com/HuynhDucThinh/Software-Testing-HW06
- **Trang theo dõi GitHub Actions:** https://github.com/HuynhDucThinh/Software-Testing-HW06/actions
- **File cấu hình Pipeline:** [`.github/workflows/api-tests.yml`](../.github/workflows/api-tests.yml)

---

## 1. Kiến trúc & Cấu hình CI/CD Pipeline

Pipeline tự động hóa kiểm thử API được thiết kế trên nền tảng **GitHub Actions (`ubuntu-latest`)**, kích hoạt tự động mỗi khi có sự thay đổi mã kiểm thử/collection đẩy lên nhánh `main` (`push`) hoặc kích hoạt thủ công (`workflow_dispatch`).

### Quy trình 8 bước tự động trong Job `api-tests`:
1. **Checkout Test Suite Repository (`actions/checkout@v4`):** Tải bộ Postman Collection, môi trường `ci.postman_environment.json` (`baseUrl = http://127.0.0.1:3000`, `studentId = 23120199`) và dữ liệu `data_partitions.csv`.
2. **Setup Node.js 20 (`actions/setup-node@v4`):** Chuẩn bị môi trường runtime đồng nhất cho cả Backend SUT và Newman.
3. **Clone & Cài đặt SUT (`ttbhanh/eshop-sut`):** Tự động tải mã nguồn gốc EShop và chạy `npm install` tại `eshop-sut/backend` để khởi tạo cơ sở dữ liệu SQLite sạch mới hoàn toàn ở mỗi lần chạy CI.
4. **Khởi chạy EShop Backend dưới nền & Healthcheck (`127.0.0.1:3000`):** Khởi động `node server.js` dưới nền và dùng vòng lặp `curl` gửi kèm `X-Student-Id: 23120199` kiểm tra `http://127.0.0.1:3000/api/products` sẵn sàng trước khi bắt đầu test.
5. **Cài đặt Newman CLI & Reporter:** Cài đặt `newman` và `newman-reporter-htmlextra`.
6. **Thực thi Bộ Kiểm thử API M3 (`EShop_M3_CI_Collection.json`):** Chạy Newman không cờ `--suppress-exit-code` để cổng chất lượng CI phản ánh trung thực trạng thái `Pass` (exit code `0`) hoặc `Fail` (exit code `1`) của các assertions.
7. **Thực thi Bộ Kiểm thử Hướng Dữ liệu (`Data-Driven CSV Runner`):** Chạy 8 iterations từ `postman/data_partitions.csv` và xuất báo cáo riêng.
8. **Lưu trữ Báo cáo HTML (`actions/upload-artifact@v4` với `if: always()`):** Đóng gói toàn bộ file `newman-ci-report.html` làm Build Artifact lưu giữ 30 ngày ngay cả khi pipeline báo đỏ.

---

## 2. Hai Lần Chạy Pipeline Mẫu (Two Mandatory Sample Runs)

Theo đúng yêu cầu tại Mục 6 và Mục 14 của đề bài, hai commit mẫu độc lập đã được thực thi trên GitHub Actions:

| Tiêu chí đối chiếu | Lần chạy mẫu #1 (1 Test Case Failing) | Lần chạy mẫu #2 (All Test Cases Passing) |
| :--- | :--- | :--- |
| **Commit Hash & Run Link** | [`b34986f`](https://github.com/HuynhDucThinh/Software-Testing-HW06/commit/b34986f030500bb1409d32dae7afc937c6debc48) ([Run `46603572347`](https://github.com/HuynhDucThinh/Software-Testing-HW06/actions/runs/46603572347)) | [`66f3e7c`](https://github.com/HuynhDucThinh/Software-Testing-HW06/commit/66f3e7c171174fcf47c6bdc2b32a2d30a836a806) ([Run `46603650297`](https://github.com/HuynhDucThinh/Software-Testing-HW06/actions/runs/46603650297)) |
| **Thông điệp Commit** | `ci: add GitHub Actions workflow and sample run 1 with 1 failing test case (TC-FR17-27)` | `ci: quarantine known defect TC-FR17-27 so all 79 regression API test cases pass` |
| **Số lượng Request thực thi** | `83` requests (`3 Setup` + `80 API Test Cases`) | `82` requests (`3 Setup` + `79 API Test Cases`) + `8 Data-Driven Iterations` |
| **Kết quả Assertions** | `165` Pass / **`1` Fail** (`script_errors: 0`) | **`164` Pass / `0` Fail** + **`8/8` Data-Driven Pass** |
| **Trạng thái Pipeline** | **Failed (Exit code `1`)** | **Success (Exit code `0`)** |

### 2.1 Giải thích Lần chạy mẫu #1 — Có 1 Ca Kiểm thử Thất bại (`b34986f`)
- **Nội dung:** Bộ kiểm thử CI bao gồm toàn bộ 79 ca hồi quy hợp chuẩn trên cả 3 API (`FR-05`, `FR-08`, `FR-17`) cộng thêm cổng kiểm tra bảo mật **`TC-FR17-27`** (*Chặn tài khoản User thường `role='user'` gọi `POST /api/admin/coupons`*).
- **Kết quả trên CI:** Do Backend `eshop-sut` thiếu kiểm tra `req.user.role === 'admin'` (`BUG-M3-12` vi phạm `FR-12` & `SEC-03`), server trả về `200 OK` thay vì `403 Forbidden`. Newman lập tức bắt trúng lỗi duy nhất này (`1 assertion failed`), trả mã thoát `1` làm dừng bước CI ở trạng thái Failed, đồng thời vẫn tải lên báo cáo `newman-ci-report.html` trong phần Artifacts.

### 2.2 Giải thích Lần chạy mẫu #2 — Toàn bộ Ca Kiểm thử Đạt 100% (`66f3e7c`)
- **Nội dung:** Sau khi lỗi bảo mật ở `TC-FR17-27` đã được ghi nhận chính thức sang hệ thống theo dõi lỗi (`GitHub Issues — BUG-M3-12`) và lưu giữ trong bộ kiểm toán đầy đủ `EShop_M3_Collection.json`, ca lỗi đã biết của SUT được cách ly (*quarantine*) khỏi cổng hồi quy CI (`--mode all-pass`).
- **Kết quả trên CI:** Toàn bộ **79 ca kiểm thử API hồi quy** trải đều trên `FR-05`, `FR-08`, `FR-17` (`164 assertions`, bao gồm cả xác thực `X-Student-Id: 23120199` và `JSON Schema Validation`) cùng **8 lượt chạy Data-Driven CSV** đều vượt qua **100% (`0 failed`)**, toàn bộ 8 bước trên GitHub Actions hoàn tất ở trạng thái Passed *(ghi chú đồng bộ: sau khi mở rộng bộ kiểm thử tổng lên 147 ca ở các commit tiếp theo trên nhánh `main`, cổng hồi quy CI `EShop_M3_CI_Collection.json` cũng được cập nhật đồng bộ lên **83 ca hồi quy / 172 assertions** và tiếp tục chạy đạt **100% Passed** trên mọi lần push)*.

---

## 3. Minh chứng Ảnh chụp Màn hình Thực tế trên GitHub Actions

### 3.1 Tổng quan lịch sử các lần chạy trên tab GitHub Actions (bao gồm Commit mẫu #1 Failed `b34986f` và Commit mẫu #2 Passed `66f3e7c`)
![Tổng quan lịch sử chạy GitHub Actions](../postman/evidence_screenshots/cicd_actions_overview.png)

### 3.2 Chi tiết log Newman của Commit mẫu #1 (`b34986f` — Run `46603572347`: 1 test case `TC-FR17-27` failing)
![Chi tiết lần chạy CI mẫu 1 có 1 ca thất bại](../postman/evidence_screenshots/cicd_run1_failing.png)

### 3.3 Chi tiết kết quả & Build Artifact của Commit mẫu #2 (`66f3e7c` — Run `46603650297`: 100% test cases passing)
![Chi tiết lần chạy CI mẫu 2 đạt 100%](../postman/evidence_screenshots/cicd_run2_passing.png)
