# AI Critique & AI Audit Report (Mandatory Appendix)

- **Student ID:** `23120199`
- **Assignment:** `HW06-AI — API Testing`
- **Member Role:** `M3` (`FR-05`, `FR-08`, `FR-17`)

---

## Part 1. AI Critique (200–300 words)

> *Status: Will be finalized in Stage 6 after completing all three API pipelines (Generate → Audit → Extend → Execute) so concrete empirical findings from `FR-05`, `FR-08`, and `FR-17` are cited accurately within the strict 200–300 word limit.*

---

## Part 2. Mandatory Declaration & Allowed Tools Used

**Declaration:**  
> "I use AI tools for the following tasks:"

**Declared Tools:**
1. **AI Assistant:** Google Antigravity (Gemini) — used for step-by-step API specification analysis, disciplined test case generation across domain partitions, state transitions, security (`SEC-01`–`SEC-07`), schema validation, Postman test script scaffolding, and AI Audit log structuring.
2. **API Testing & Execution Tools:** Postman Desktop + Newman CLI (`newman`, `newman-reporter-htmlextra`).
3. **CI/CD Platform:** GitHub Actions.

---

## Part 3. Complete AI Interaction Audit Log

### Interaction #01 — Assignment Analysis & Requirement Breakdown
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 12:53:23 +07:00`
- **Prompt:**
  > `@[d:\KCPM\API-Testing\2026.HW06.API Testing_En.md] Đọc kĩ nội dung đề bài, sau đó, trình bày các nội dung trên đề bài. Phải đọc TOÀN BỘ NỘI DUNG ĐỀ BÀI rồi trình bày trên này`
- **AI Output (Summary & Artifact Reference):**
  > Read all 337 lines of `2026.HW06.API Testing_En.md` and presented a complete Vietnamese breakdown of all 17 sections: General Info, Guiding Principles, Learning Outcomes, EShop SUT Pools A–D, API Selection rules, 5-step pipeline per API (≥35 AI test cases + Audit + ≥5 Extended cases + Newman execution with `X-Student-Id` + Bug reports), CI/CD requirements, Agent Skill (G9.5), Anti-AI-Cheat constraints, Git commit log rules, and `.zip` submission checklist.

---

### Interaction #02 — Master Execution Plan for Group Member M3
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 12:55:29 +07:00`
- **Prompt:**
  > `Tui là thành viên M3 theo bảng chia việc bên trên. Giờ hãy dựa vào đề bài, viết cho tôi kế hoạch thực hiện hoàn thành trọn vẹn 100% yêu cầu bài tập này. Xuất file md mới giúp tôi (Tiếng việt)` (attached group assignment table image showing M3: `FR-05: GET /api/products?search=`, `FR-08: POST /api/checkout`, `FR-17: POST/DELETE /api/admin/coupons`).
- **AI Output (Summary & File Created):**
  > Created `docs/Ke_Hoach_Thuc_Hien_HW06_M3.md` detailing an 8-stage execution roadmap tailored to Member M3 (`FR-05`, `FR-08`, `FR-17`), non-duplication verification against M1/M2/M4/M5, 5-prompt step-by-step generation chains per API, anti-cheat checklist, Git commit milestones, CI/CD dual-commit plan, Agent Skill design roadmap, and final `.zip` packaging tree.

---

### Interaction #03 — Stage 0 Setup, SUT Specification Extraction & Workspace Initialization
- **AI Tool:** Google Antigravity (Gemini)
- **Date & Time:** `2026-11-30 13:16:07 +07:00`
- **Prompt:**
  > `1. 23120199`  
  > `2. git remote add origin https://github.com/HuynhDucThinh/Software-Testing-HW06.git / git branch -M main / git push -u origin main`  
  > `3. postman có tải rồi. repo tui vẫn để private => làm xong tui mới public nhé. Làm giúp tôi bước 0`
- **AI Output (Summary & Files Created):**
  > Cloned `https://github.com/ttbhanh/eshop-sut.git`, installed backend dependencies and seeded SQLite database (`database.js`), installed `newman` and `newman-reporter-htmlextra`, extracted M3's exact API and security specifications into `docs/M3_API_Specification_Summary.md` (identifying key SRS rules such as `FR-08` server-side `total_amount` recalculation and `SEC-03` admin role enforcement on `FR-17`), created `postman/local.postman_environment.json` with `studentId = 23120199`, `scripts/log_ai_interaction.py` for automated audit logging, and initialized the Git repository.
