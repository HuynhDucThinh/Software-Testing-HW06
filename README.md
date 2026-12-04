# HW06 – Kiểm thử API Ứng dụng AI (Hệ thống EShop SUT)

## 1. Thông tin Sinh viên & Bài tập
- **Mã số sinh viên (Student ID):** `23120199`
- **Vai trò phân công nhóm:** Thành viên **M3**
- **GitHub Repository:** https://github.com/HuynhDucThinh/Software-Testing-HW06
- **Hệ thống cần kiểm thử (SUT):** [EShop (`ttbhanh/eshop-sut`)](https://github.com/ttbhanh/eshop-sut) (`http://localhost:3000`)
- **Bộ 3 API thực hiện (Thành viên M3):**
  1. **API 1 (Pool A — FR-05):** `GET /api/products?search=` *(Xem danh sách & Tìm kiếm sản phẩm)*
  2. **API 2 (Pool B — FR-08):** `POST /api/checkout` *(Thanh toán & Đặt hàng)*
  3. **API 3 (Pool C — FR-17):** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id` *(Quản lý Mã giảm giá của Admin)*

---

## 2. Bảng Tự Đánh Giá Điểm (Self-Assessment Table)

> *Lưu ý: Điểm tự đánh giá chính thức (`000`–`100`) sẽ được chốt sau khi hoàn tất bổ sung đầy đủ ảnh chụp màn hình GUI, GitHub Issues, sơ đồ kiến trúc tự vẽ, các ca mở rộng thủ công độc lập và bản xuất PDF ở Phần 2.*

| No. | Criteria (Tiêu chí đánh giá) | Max Grade | Self-Assessed Grade |
| :-- | :--- | :---: | :---: |
| 1 | API 1 (`FR-05`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | *Chờ chốt cuối* |
| 2 | API 2 (`FR-08`) — full pipeline (same criteria) | 30 | *Chờ chốt cuối* |
| 3 | API 3 (`FR-17`) — full pipeline (same criteria) | 30 | *Chờ chốt cuối* |
| 4 | Agent Skills (AI-driven test generator — diagram + pseudocode + reusable skill) | 10 | *Chờ chốt cuối* |
| | **Total (Tổng cộng)** | **100** | ***Chờ tự đánh giá cuối cùng*** |

---

## 3. Báo cáo Tổng hợp Kiểm thử (Test Summary Report)

| API | Endpoint(s) | AI Generated (Audited) | Extended Cases | Total Executed | Passed | Failed (Bugs Found) | Genuine Bugs Reported |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1 (Pool A)** | `GET /api/products?search=` (`FR-05`) | 38 (`25V / 4I / 9INC`) | 11 | 49 | 37 | 12 | 6 (`BUG-M3-01`..`05`, `17`) |
| **API 2 (Pool B)** | `POST /api/checkout` (`FR-08`) | 38 (`26V / 3I / 9INC`) | 11 | 49 | 23 | 26 | 7 (`BUG-M3-06`..`11`, `18`) |
| **API 3 (Pool C)** | `POST/DELETE /api/admin/coupons` (`FR-17`) | 38 (`25V / 3I / 10INC`) | 11 | 49 | 23 | 26 | 6 (`BUG-M3-12`..`16`, `19`) |
| **Tổng cộng** | **3 APIs** | **114 (`76V / 10I / 28INC`)** | **33** | **147** | **83** | **64** | **19 Genuine Bugs** |

> **Ghi chú thực thi:** Toàn bộ 147 ca kiểm thử chính (`318/318` HTTP requests) + 8 lượt chạy Data-Driven (`data_partitions.csv`) đều đính kèm Header `X-Student-Id: 23120199` và thực thi trực tiếp trên `http://localhost:3000` (`0` lỗi script). Tích hợp CI/CD GitHub Actions gồm đủ 2 commit mẫu: [`b34986f`](https://github.com/HuynhDucThinh/Software-Testing-HW06/commit/b34986f030500bb1409d32dae7afc937c6debc48) (1 test case failing) và [`66f3e7c`](https://github.com/HuynhDucThinh/Software-Testing-HW06/commit/66f3e7c171174fcf47c6bdc2b32a2d30a836a806) (100% test cases passing).

---

## 4. Cấu trúc Thư mục Dự án

```text
├── README.md                                                  # Bảng tự đánh giá điểm & Tổng hợp kết quả kiểm thử
├── EVIDENCE_INDEX.md                                          # Bảng ánh xạ toàn bộ yêu cầu đề bài sang minh chứng
├── git_commit_log.txt                                         # Nhật ký Git commit đầy đủ từng bước thực hiện
├── .github/workflows/
│   └── api-tests.yml                                          # GitHub Actions CI/CD tự động chạy Newman
├── .agents/skills/eshop-api-test-generator/                   # Agent Skill mức G9.5 (Tự động nhận diện trên Antigravity)
│   ├── SKILL.md                                               # Quy trình kích hoạt & hướng dẫn Agent Skill
│   ├── scripts/generator.py                                   # CLI sinh tự động >=36 ca kiểm thử & Postman JSON
│   ├── references/design_and_pseudocode.md                    # Kiến trúc 5 tầng, sơ đồ tự vẽ & mã giả chi tiết
│   └── examples/                                              # Các bộ test mẫu sinh tự động từ generator.py
├── reports/
│   ├── Main_Report.md / Main_Report.pdf                       # Báo cáo kiểm thử API chính thức (Markdown & PDF)
│   ├── CICD_Report.md                                         # Báo cáo tích hợp CI/CD & 2 commit mẫu (b34986f, 66f3e7c)
│   ├── Bug_Report.md                                          # Báo cáo chi tiết 19 Genuine Bugs liên kết GitHub Issues
│   ├── GITHUB_ISSUES_TEMPLATES.md                             # Bộ mẫu tạo nhanh 19 GitHub Issues chuẩn hóa
│   ├── AI_Critique_and_Audit_Report.md / .pdf                 # Bài phê bình AI (258 từ) & Nhật ký AI Audit (MD & PDF)
│   └── AI_Full_Transcript.md                                  # Phụ lục nguyên văn toàn bộ Prompts & AI Outputs
├── test-cases/
│   ├── API1_FR05_Test_Cases.md                                # 49 ca kiểm thử + Audit Log + Extend của FR-05
│   ├── API2_FR08_Test_Cases.md                                # 49 ca kiểm thử + Audit Log + Extend của FR-08
│   ├── API3_FR17_Test_Cases.md                                # 49 ca kiểm thử + Audit Log + Extend của FR-17
│   └── TestCases_And_Summary_23120199_M3.xlsx                 # File Excel tổng hợp 5 sheets (Summary, 3 APIs, 19 Bugs)
├── postman/
│   ├── EShop_M3_Collection.json                               # Postman Collection 147 ca kiểm thử (X-Student-Id: 23120199)
│   ├── EShop_M3_CI_Collection.json                            # Postman Collection cổng hồi quy CI/CD
│   ├── EShop_M3_DataDriven_Collection.json                    # Collection chạy Data-Driven Runner
│   ├── local.postman_environment.json                         # Environment chạy local (http://localhost:3000)
│   ├── ci.postman_environment.json                            # Environment chạy CI (http://127.0.0.1:3000)
│   ├── data_partitions.csv                                    # Dữ liệu kiểm thử hướng dữ liệu (Data-Driven CSV)
│   ├── newman-report.html                                     # Báo cáo HTML xuất từ Newman kèm Console Logs (147 ca)
│   ├── newman-datadriven-report.html                          # Báo cáo HTML lượt chạy Data-Driven CSV kèm Logs
│   ├── header_verification_evidence.md                        # Bằng chứng xác thực tự động 100% X-Student-Id: 23120199
│   └── evidence_screenshots/                                  # Thư mục lưu ảnh chụp Console, Issues, CI/CD
├── openapi/
│   ├── eshop_m3_openapi.yaml                                  # Đặc tả chuyển đổi chuẩn OpenAPI 3.0.3
│   └── openapi_audit_notes.md                                 # Biên bản kiểm duyệt thủ công file OpenAPI
├── docs/                                                      # Đề bài gốc, kế hoạch thực hiện & bản tóm tắt đặc tả
└── scripts/                                                   # Các script tiện ích (Build Collection, Xuất Excel, Log AI)
```
