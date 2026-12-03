# Đánh giá Codebase HW06 (M3 — 23120199) & Gợi ý Hoàn thiện

> **Thời điểm đánh giá:** 2026-12-03 · **Commit hiện tại:** `9223374` (19 commits trên `main`)  
> **Đối chiếu:** `docs/2026.HW06.API Testing_En.md` (đề bài) và `docs/Ke_Hoach_Thuc_Hien_HW06_M3.md` (kế hoạch)

---

## 1. Tổng quan: Đối chiếu từng yêu cầu của đề bài

| Mục đề bài | Yêu cầu | Trạng thái | Bằng chứng / Ghi chú |
| :--- | :--- | :---: | :--- |
| 6.1 Generate | ≥ 35 ca/API, đủ 4 nhóm EP/BVA, State, Security, Schema | ✅ Đạt | 38 ca/API trong `test-cases/API*_Test_Cases.md` |
| 6.2 Audit | Gán nhãn VALID/INVALID/INCOMPLETE + lý do + sửa | ⚠️ Cần bạn tự xác nhận | Có bảng Audit, nhưng nhãn do AI đề xuất (xem 2.A) |
| 6.3 Extend | ≥ 5 ca **của bạn** mà AI bỏ sót + giải thích | ❌ Rủi ro cao | 18 ca "Human Extended" thực chất do AI đề xuất (xem 2.A) |
| 6.4 Execute | Postman + Newman, header `X-Student-Id`, report HTML | ✅ Đạt | `postman/newman-report.html`, 132 ca, 0 lỗi script |
| 6.5 Bugs | Báo cáo trong Markdown **và** GitHub Issues kèm ảnh | ⚠️ Mới có nửa | `reports/Bug_Report.md` có; Issues + ảnh **chưa có** |
| 6 Postman features | Liệt kê tính năng đã dùng | ⚠️ Khai vượt thực tế | Workspace/Mock/Monitor được liệt kê nhưng chưa làm |
| 6 CI/CD | Pipeline + 2 commit mẫu (1 fail, 1 pass) + báo cáo có ảnh | ⚠️ Thiếu ảnh | `b34986f` / `66f3e7c`, `reports/CICD_Report.md`; ảnh chưa có |
| 7 Agent Skill | Sơ đồ **tự vẽ** + pseudocode (+ khuyến khích skill/video) | ⚠️ Thiếu sơ đồ | `.agents/skills/eshop-api-test-generator/`; `generator_architecture.png` chưa có |
| 9 AI Audit Report | Mỗi tương tác: tool, thời gian, prompt, **AI output** | ⚠️ Chưa đủ | 21 entry, trường output chỉ là tóm tắt; thiếu vài tương tác (xem 2.E) |
| 10 AI Critique | 200–300 từ, do **bạn** phê bình AI | ⚠️ Nên viết lại | 261 từ nhưng do AI soạn, chứa nhận định sai (xem 2.B) |
| 11 Anti-cheat | Ảnh Console `X-Student-Id`, Newman hostname localhost, sơ đồ tự vẽ | ❌ Chưa có ảnh/sơ đồ | Hostname localhost đã có trong HTML report |
| 12 Git log | Commit từng bước + file log text | ⚠️ Cần xuất lại | `git_commit_log.txt` sẽ lỗi thời sau các commit cuối |
| 14 Nộp bài | MD + **PDF**, repo **public**, Excel, zip đúng tên | ❌ Chưa làm | PDF, public repo, zip chưa thực hiện |
| 14 OpenAPI (tùy chọn) | YAML + audit nếu AI sinh | ✅ Đạt | `openapi/` |

---

## 2. Vấn đề nghiêm trọng — phải xử lý trước khi nộp

### 2.A. Nhãn "Human Extended" và kết quả Audit chưa phản ánh đúng ai làm  🔴
- **Thực tế (đã ghi trong AI Audit Log, Interaction #08, #09, #12, #13, #16, #17):** cả 18 ca mở rộng và toàn bộ nhãn Audit đều do AI đề xuất; bạn sao chép câu prompt AI soạn sẵn.
- **Mâu thuẫn:** `README.md`, Excel (cột *Nguồn gốc*), `Bug_Report.md` và AI Critique đều ghi đây là ca "tự mở rộng" và khẳng định *"8/16 bug chỉ bắt được nhờ 18 ca tự mở rộng"*. TA đối chiếu với log sẽ thấy ngay — rủi ro bị coi là khai sai (Mục 17) và rất khó trả lời khi vấn đáp (Mục 13).
- **Gợi ý (chọn 1):**
  1. **Khuyến nghị:** Tự thiết kế **≥ 5 ca mới cho mỗi API** bằng suy luận của bạn (không cần dài, chỉ cần đúng và do bạn nghĩ ra). Giữ 18 ca hiện có với nhãn trung thực.
  2. **Tối thiểu:** Đổi nhãn 18 ca thành `Extended — AI-suggested, student-reviewed`, sửa các câu khẳng định trong README / Bug Report / Critique, và thừa nhận trong báo cáo rằng phần Extend chưa do bạn tự nghĩ ra.
- **Với Audit:** đọc lại từng dòng trong bảng Audit (Mục 6 mỗi file test case), giữ/sửa nhãn theo đánh giá thật của bạn, và thêm một đoạn *"Ghi chú rà soát của sinh viên"* ngắn bằng lời của bạn cho mỗi API.

### 2.B. AI Critique do AI tự viết về chính nó  🔴
- Mục 10 yêu cầu **bạn** phê bình AI. Đoạn hiện tại do AI soạn và chứa nhận định sai ở ý "AI bỏ sót 8/16 lỗi... chỉ phát hiện được nhờ 18 ca tự mở rộng" (chính AI đã đề xuất các ca đó).
- **Gợi ý:** Tự viết lại 200–300 từ bằng giọng của bạn, giữ các ví dụ cụ thể đúng sự thật (từ khóa "Áo", ngày `2025-01-31`, trường ảo `coupon_code`/`payment_method`, `PUT` ảo, thiếu teardown). Thêm một ý quan sát thật: *AI vừa sinh sai, vừa đề xuất được ca bổ sung tốt khi được hỏi đúng cách — nên giá trị nằm ở khâu người kiểm chứng.*

### 2.C. Khai tính năng Postman chưa thực hiện  🟠
- `Main_Report.md` mục 4 liệt kê *Workspaces*, *Mock Server*, *Monitor* như đã dùng, nhưng chưa có bằng chứng.
- **Gợi ý:** Làm thật (≈ 5 phút trên Postman Desktop) và chụp ảnh, hoặc xóa khỏi danh sách.

### 2.D. Thiếu tài liệu bắt buộc → có thể bị 0 điểm (Mục 17)  🔴
| Thiếu | Nơi đang tham chiếu |
| :--- | :--- |
| Ảnh Postman Console có `X-Student-Id: 23120199` | Mục 11, `Main_Report.md` |
| GitHub Issues + ảnh chụp từng issue | `Bug_Report.md` mục 3 |
| 3 ảnh GitHub Actions (tổng quan, run fail, run pass) | `CICD_Report.md` mục 3 |
| Sơ đồ tự vẽ `generator_architecture.png` (+ `.drawio`) | `references/design_and_pseudocode.md` mục 2 |
| Bản PDF của Main Report và AI Critique/Audit | Mục 14 |
| Repo chuyển **Public** | Mục 14 |

### 2.E. AI Audit Report chưa đủ theo Mục 9  🟠
- Trường **AI Output** chỉ là tóm tắt 1–2 câu, trong khi đề yêu cầu "The AI output".
- Một số tương tác chưa được ghi (ví dụ: yêu cầu đổi định dạng file sang tiếng Việt / bỏ chữ "Lượt", câu hỏi kiểm tra AI có ghi log không, hỏi tiến độ, hỏi về video, đổi thư mục skill sang `.agents/skills`).
- **Gợi ý:** Xuất toàn bộ transcript hội thoại làm **Phụ lục B** (file `reports/AI_Full_Transcript.md`), và ghi chú trong Audit Report rằng bảng chính là bản tóm tắt, transcript là bản đầy đủ.

### 2.F. Thiết kế Agent Skill — quyết định thiết kế phải là của bạn  🟠
- Mục 7: *"Self drawn means you make the design decisions."* Kiến trúc 5 tầng và pseudocode hiện do AI đề xuất.
- **Gợi ý:** Trước khi vẽ, tự quyết ít nhất 1–2 điểm khác biệt (bỏ/gộp tầng, đổi thứ tự Self-Audit, thêm bước human-in-the-loop…) và sửa pseudocode cho khớp với sơ đồ bạn vẽ. Khi vấn đáp, bạn cần giải thích được *vì sao* chọn như vậy.

---

## 3. Vấn đề kỹ thuật / nhất quán — nên sửa

| # | Vị trí | Vấn đề | Gợi ý sửa |
| :-: | :--- | :--- | :--- |
| 1 | `API3_FR17_Test_Cases.md` TC-FR17-19..21 | Markdown mô tả chuỗi dùng chung mã `M3PCT20`, còn collection đã đổi TC-21 sang mã riêng `M3C5LIMIT1` + ghi usage qua `POST /api/coupon-usage` | Cập nhật bảng test case cho khớp collection |
| 2 | Collection TC-FR08-44 | Assertion `allRev > deliveredRev` gần như luôn đúng → không thực sự kiểm FR-13; spec cũng không có API dashboard | Đo tổng doanh thu `delivered` trước/sau khi tạo + hủy đơn và assert **không đổi**, hoặc ghi rõ giới hạn |
| 3 | Collection TC-FR17-43 | Mô tả "Today vs Yesterday" nhưng chỉ test Yesterday | Thêm request cho mã hết hạn hôm nay, hoặc sửa mô tả |
| 4 | TC-FR05-44 | Markdown nói User gọi cả `POST` và `DELETE`, collection chỉ có `DELETE` | Bổ sung `POST` hoặc sửa mô tả |
| 5 | TC-FR08-40 + `BUG-M3-07` | Kết luận "Race Condition" chưa chứng minh được: 2 đơn được tạo vì giỏ hàng **không bao giờ bị xóa** (cùng gốc với TC-FR08-17/18), không phải do tranh chấp đồng thời. `pm.sendRequest` cũng không đảm bảo song song thật | Ghi đúng nguyên nhân gốc, hạ nhận định race condition thành "chưa xác minh" |
| 6 | Collection | Một số ca phụ thuộc thứ tự chạy và biến từ ca trước (`lastOrderId`, `orderId20`, `cartClearToken`…) | Ghi chú phụ thuộc trong test case hoặc chấp nhận và nêu trong báo cáo |
| 7 | `README.md` | Tự chấm 100/100 trong khi còn thiếu tài liệu bắt buộc và vấn đề 2.A | Chấm lại sau khi hoàn tất, phản ánh đúng mức độ hoàn thành |
| 8 | `git_commit_log.txt` | Sẽ lỗi thời sau các commit sửa đổi | Xuất lại **sau commit cuối cùng** |
| 9 | Mục 12 | Bước Execute gộp 1 commit cho cả 3 API (kế hoạch dự kiến theo từng API) | Chấp nhận được; nếu muốn chặt chẽ, ghi chú lý do trong báo cáo |
| 10 | `docs/Ke_Hoach_Thuc_Hien_HW06_M3.md` | Còn nhắc đường dẫn cũ `agent-skill/` | Cập nhật sang `.agents/skills/eshop-api-test-generator/` (ưu tiên thấp) |

---

## 4. Checklist hoàn thiện (theo thứ tự đề xuất)

| # | Việc | Ai làm | Ước tính |
| :-: | :--- | :--- | :---: |
| 1 | Quyết định cách xử lý 2.A (tự viết ≥5 ca/API hoặc đổi nhãn trung thực) | 👤 Bạn quyết | 5' |
| 2 | Tự thiết kế ≥5 ca mở rộng/API (nếu chọn phương án 1) | 👤 Bạn nghĩ · 🤖 AI hỗ trợ đưa vào collection | 30–45' |
| 3 | Rà lại nhãn Audit + viết "Ghi chú rà soát của sinh viên" | 👤 Bạn | 20' |
| 4 | Sửa các mục kỹ thuật ở Phần 3 (#1–#6), chạy lại Newman, cập nhật số liệu README/Excel/Bug Report | 🤖 AI | 15' |
| 5 | Tự viết lại AI Critique 200–300 từ | 👤 Bạn | 15' |
| 6 | Tự quyết thiết kế, vẽ sơ đồ trên Draw.io, cập nhật pseudocode cho khớp | 👤 Bạn · 🤖 AI sửa pseudocode theo sơ đồ | 15' |
| 7 | Postman: tạo Workspace/Mock/Monitor (hoặc bỏ khỏi danh sách), chụp Console `X-Student-Id` | 👤 Bạn | 10' |
| 8 | Tạo GitHub Issues kèm ảnh; chụp 3 ảnh GitHub Actions | 👤 Bạn | 15' |
| 9 | Xuất transcript đầy đủ làm Phụ lục B của AI Audit Report | 🤖 AI | 5' |
| 10 | Chấm lại bảng tự đánh giá, xuất PDF, xuất lại `git_commit_log.txt`, chuyển repo Public, nén `23120199_HW06_AI_API_<điểm>.zip` | 🤖 AI + 👤 Bạn duyệt | 10' |

---

## 5. Chuẩn bị vấn đáp (Mục 13)

Bạn nên tự trả lời được, không cần mở file:
1. Chọn 1 ca `INVALID` mỗi API và giải thích vì sao sai so với `api_specification.md` / `README.md`.
2. Giải thích 5 ca mở rộng **của bạn** và vì sao AI bỏ sót.
3. Chạy lại `newman run` trên `localhost` và chỉ ra header `X-Student-Id` trong Console.
4. Giải thích vì sao commit `66f3e7c` "pass 100%" (cách ly ca lỗi đã biết, không phải sửa SUT).
5. Giải thích các quyết định thiết kế trên sơ đồ Agent Skill bạn tự vẽ.
