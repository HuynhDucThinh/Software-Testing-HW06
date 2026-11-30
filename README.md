# HW06 – AI-Driven API Testing (EShop SUT)

## 1. Student & Assignment Information
- **Student ID:** `23120199`
- **Group Role:** Member **M3**
- **GitHub Repository:** https://github.com/HuynhDucThinh/Software-Testing-HW06
- **System Under Test (SUT):** [EShop (`ttbhanh/eshop-sut`)](https://github.com/ttbhanh/eshop-sut)
- **Selected APIs (M3):**
  1. **API 1 (Pool A — FR-05):** `GET /api/products?search=` *(Product Listing & Search)*
  2. **API 2 (Pool B — FR-08):** `POST /api/checkout` *(Checkout & Order Creation)*
  3. **API 3 (Pool C — FR-17):** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id` *(Admin Coupon Management)*

---

## 2. Self-Assessment Table

| No. | Criteria | Max Grade | Self-Assessed Grade |
| :-- | :--- | :---: | :---: |
| 1 | API 1 (`FR-05`) — full pipeline (generate + audit + extend + execute + bugs) | 30 | *TBD* |
| 2 | API 2 (`FR-08`) — full pipeline (same criteria) | 30 | *TBD* |
| 3 | API 3 (`FR-17`) — full pipeline (same criteria) | 30 | *TBD* |
| 4 | Agent Skills (AI-driven test generator — diagram + pseudocode + skill) | 10 | *TBD* |
| | **Total** | **100** | **TBD** |

---

## 3. Test Summary Report

| API | Endpoint(s) | AI Generated | Human Extended | Total Executed | Passed | Failed (Bugs Found) | Genuine Bugs Reported |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **API 1 (Pool A)** | `GET /api/products?search=` (`FR-05`) | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **API 2 (Pool B)** | `POST /api/checkout` (`FR-08`) | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **API 3 (Pool C)** | `POST/DELETE /api/admin/coupons` (`FR-17`) | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* | *TBD* |
| **Total** | **3 APIs** | **TBD** | **TBD** | **TBD** | **TBD** | **TBD** | **TBD** |

---

## 4. Repository Structure

```text
├── README.md                                  # Self-assessment table & Test summary report
├── docs/
│   ├── 2026.HW06.API Testing_En.md            # Assignment specification
│   ├── Ke_Hoach_Thuc_Hien_HW06_M3.md          # Detailed execution plan (Member M3)
│   └── M3_API_Specification_Summary.md        # Extracted SRS & API specification for M3
├── reports/
│   ├── Main_Report.md                         # Main API testing report
│   ├── CICD_Report.md                         # GitHub Actions CI/CD pipeline & 2 sample runs
│   ├── Bug_Report.md                          # Detailed bug report linked to GitHub Issues
│   └── AI_Critique_and_Audit_Report.md        # AI Critique (200-300 words) & full AI Audit Log
├── test-cases/                                # Raw AI cases, Audited cases, Extended cases & Excel
├── postman/                                   # Postman Collection, Environment, Data CSV & Newman HTML
├── agent-skill/                               # Self-drawn diagram, pseudocode & reusable Agent Skill
├── scripts/                                   # Helper utilities (AI Audit Log formatter, Excel exporter)
└── .github/workflows/                         # CI/CD Newman automation workflow
```
