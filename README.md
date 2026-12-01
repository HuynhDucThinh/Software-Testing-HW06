# HW06 – Kiểm thử API Ứng dụng AI (Hệ thống EShop SUT)

## 1. Thông tin Sinh viên & Bài tập
- **Mã số sinh viên (Student ID):** `23120199`
- **Vai trò phân công nhóm:** Thành viên **M3**
- **GitHub Repository:** https://github.com/HuynhDucThinh/Software-Testing-HW06
- **Hệ thống cần kiểm thử (SUT):** [EShop (`ttbhanh/eshop-sut`)](https://github.com/ttbhanh/eshop-sut)
- **Bộ 3 API thực hiện (Thành viên M3):**
  1. **API 1 (Pool A — FR-05):** `GET /api/products?search=` *(Xem danh sách & Tìm kiếm sản phẩm)*
  2. **API 2 (Pool B — FR-08):** `POST /api/checkout` *(Thanh toán & Đặt hàng)*
  3. **API 3 (Pool C — FR-17):** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id` *(Quản lý Mã giảm giá của Admin)*

---

## 2. Bảng Tự Đánh Giá Điểm (Self-Assessment Table)

| No. | Criteria (Tiêu chí đánh giá) | Max Grade | Self-Assessed Grade |
| :-- | :--- | :---: | :---: |
| 1 | API 1 (`FR-05`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | *Đang cập nhật* |
| 2 | API 2 (`FR-08`) — full pipeline (same criteria) | 30 | *Đang cập nhật* |
| 3 | API 3 (`FR-17`) — full pipeline (same criteria) | 30 | *Đang cập nhật* |
| 4 | Agent Skills (AI-driven test generator — diagram + pseudocode + skill) | 10 | *Đang cập nhật* |
| | **Total (Tổng cộng)** | **100** | **Đang cập nhật** |

---

## 3. Báo cáo Tổng hợp Kiểm thử (Test Summary Report)

| API | Endpoint(s) | AI Generated | Human Extended | Total Executed | Passed | Failed (Bugs Found) | Genuine Bugs Reported |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1 (Pool A)** | `GET /api/products?search=` (`FR-05`) | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* |
| **API 2 (Pool B)** | `POST /api/checkout` (`FR-08`) | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* |
| **API 3 (Pool C)** | `POST/DELETE /api/admin/coupons` (`FR-17`) | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* | *Đang cập nhật* |
| **Tổng cộng** | **3 APIs** | **TBD** | **TBD** | **TBD** | **TBD** | **TBD** | **TBD** |

---

## 4. Cấu trúc Thư mục Dự án

```text
├── README.md                                  # Bảng tự đánh giá điểm & Tổng hợp kết quả kiểm thử
├── docs/
│   ├── 2026.HW06.API Testing_En.md            # Đề bài gốc HW06
│   ├── Ke_Hoach_Thuc_Hien_HW06_M3.md          # Kế hoạch thực hiện chi tiết dành cho thành viên M3
│   └── M3_API_Specification_Summary.md        # Bản trích xuất đặc tả SRS & API cho 3 API của M3
├── reports/
│   ├── Main_Report.md                         # Báo cáo kiểm thử API chính thức
│   ├── CICD_Report.md                         # Báo cáo tích hợp GitHub Actions CI/CD & 2 lần chạy mẫu
│   ├── Bug_Report.md                          # Báo cáo lỗi chi tiết liên kết với GitHub Issues
│   └── AI_Critique_and_Audit_Report.md        # Bài phê bình AI (200-300 từ) & Nhật ký AI Audit đầy đủ
├── test-cases/                                # Test cases thô của AI, bản đã Audit, bản Extend & File Excel
├── postman/                                   # Postman Collection, Environment, Data CSV & Newman HTML
├── agent-skill/                               # Sơ đồ tự vẽ, mã giả & Agent Skill sinh test tự động
├── scripts/                                   # Các script tiện ích (Ghi log AI Audit, xuất Excel...)
└── .github/workflows/                         # Workflow tự động hóa Newman trên GitHub Actions
```
