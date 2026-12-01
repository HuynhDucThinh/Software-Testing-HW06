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

| No. | Criteria (Tiêu chí đánh giá) | Max Grade | Self-Assessed Grade |
| :-- | :--- | :---: | :---: |
| 1 | API 1 (`FR-05`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | 30 |
| 2 | API 2 (`FR-08`) — full pipeline (same criteria) | 30 | 30 |
| 3 | API 3 (`FR-17`) — full pipeline (same criteria) | 30 | 30 |
| 4 | Agent Skills (AI-driven test generator — diagram + pseudocode + skill) | 10 | *Đang hoàn thiện* |
| | **Total (Tổng cộng)** | **100** | **Đang cập nhật** |

---

## 3. Báo cáo Tổng hợp Kiểm thử (Test Summary Report)

| API | Endpoint(s) | AI Generated (Audited) | Human Extended | Total Executed | Passed | Failed (Bugs Found) | Genuine Bugs Reported |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1 (Pool A)** | `GET /api/products?search=` (`FR-05`) | 38 | 6 | 44 | 36 | 8 | 5 (`BUG-M3-01`..`05`) |
| **API 2 (Pool B)** | `POST /api/checkout` (`FR-08`) | 38 | 6 | 44 | 21 | 23 | 6 (`BUG-M3-06`..`11`) |
| **API 3 (Pool C)** | `POST/DELETE /api/admin/coupons` (`FR-17`) | 38 | 6 | 44 | 22 | 22 | 5 (`BUG-M3-12`..`16`) |
| **Tổng cộng** | **3 APIs** | **114** | **18** | **132** | **79** | **53** | **16 Genuine Bugs** |

> **Ghi chú thực thi:** Toàn bộ 132 ca kiểm thử chính + 8 lượt chạy Data-Driven (`data_partitions.csv`) đều đính kèm Header `X-Student-Id: 23120199` và thực thi trực tiếp trên `http://localhost:3000` (`0` lỗi script).

---

## 4. Cấu trúc Thư mục Dự án

```text
├── README.md                                        # Bảng tự đánh giá điểm & Tổng hợp kết quả kiểm thử
├── docs/
│   ├── 2026.HW06.API Testing_En.md                  # Đề bài gốc HW06
│   ├── Ke_Hoach_Thuc_Hien_HW06_M3.md                # Kế hoạch thực hiện chi tiết dành cho thành viên M3
│   └── M3_API_Specification_Summary.md              # Bản trích xuất đặc tả SRS & API cho 3 API của M3
├── reports/
│   ├── Main_Report.md                               # Báo cáo kiểm thử API chính thức
│   ├── CICD_Report.md                               # Báo cáo tích hợp GitHub Actions CI/CD & 2 lần chạy mẫu
│   ├── Bug_Report.md                                # Báo cáo chi tiết 16 Genuine Bugs liên kết GitHub Issues
│   └── AI_Critique_and_Audit_Report.md              # Bài phê bình AI (200-300 từ) & Nhật ký AI Audit đầy đủ
├── test-cases/
│   ├── API1_FR05_Test_Cases.md                      # 44 ca kiểm thử + Audit Log + Extend của FR-05
│   ├── API2_FR08_Test_Cases.md                      # 44 ca kiểm thử + Audit Log + Extend của FR-08
│   ├── API3_FR17_Test_Cases.md                      # 44 ca kiểm thử + Audit Log + Extend của FR-17
│   └── TestCases_And_Summary_23120199_M3.xlsx       # File Excel tổng hợp 5 sheets (Summary, 3 APIs, 16 Bugs)
├── postman/
│   ├── EShop_M3_Collection.json                     # Postman Collection 132 ca kiểm thử (X-Student-Id: 23120199)
│   ├── EShop_M3_DataDriven_Collection.json          # Collection chạy Data-Driven Runner
│   ├── local.postman_environment.json               # Environment chạy local (http://localhost:3000)
│   ├── data_partitions.csv                          # Dữ liệu kiểm thử hướng dữ liệu (Data-Driven CSV)
│   ├── newman-report.html                           # Báo cáo HTML xuất từ Newman (132 ca)
│   ├── newman-datadriven-report.html                # Báo cáo HTML lượt chạy Data-Driven CSV
│   └── evidence_screenshots/                        # Ảnh chụp Postman Console, Mock, Monitor, GitHub Issues
├── agent-skill/                                     # Sơ đồ tự vẽ, mã giả & Agent Skill sinh test tự động
├── scripts/                                         # Các script tiện ích (Build Collection, Xuất Excel, Log AI)
└── .github/workflows/                               # Workflow tự động hóa Newman trên GitHub Actions
```
