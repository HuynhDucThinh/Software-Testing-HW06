# Kịch Bản & Hướng Dẫn Chi Tiết Quay Video Demo Agent Skill (`HW06-AI` — Mục 7)

- **Sinh viên thực hiện:** Huỳnh Đức Thịnh — **MSSV:** `23120199` (Thành viên **M3**)
- **Mục tiêu đề bài (Mục 7 — G9.5 Create):** Quay video ngắn (`~3 – 4 phút`), đăng lên **YouTube** (chế độ **Unlisted / Không công khai** hoặc **Public / Công khai**) chứng minh bộ **Agent Skill `eshop-api-test-generator`** tự động sinh ca kiểm thử (`>= 35 ca`) và chạy kiểm chứng thực tế cho **1 API** của hệ thống EShop.

---

## PHẦN 1. Chuẩn bị Trước Khi Bấm Nút Quay (Chỉ mất 2 phút)

### Bước 1.1: Khởi động sẵn Server EShop SUT ở Terminal 1 (Để ẩn dưới nền)
Mở 1 cửa sổ PowerShell riêng, chạy lệnh dưới đây và **giữ nguyên cửa sổ này chạy suốt lúc quay** để server luôn sẵn sàng tại `http://localhost:3000`:

```powershell
cd D:\KCPM\API-Testing\eshop-sut\backend
Remove-Item database.sqlite -Force -ErrorAction SilentlyContinue
node database.js
node server.js
```
*(Thấy dòng chữ `Server is running on http://localhost:3000` và `Connected to database` là xong).*

### Bước 1.2: Sắp xếp sẵn các Tab trên VS Code / Antigravity theo đúng thứ tự trình bày
Mở thư mục `D:\KCPM\API-Testing`, phóng chữ to vừa mắt (`Ctrl + =` 1 lần), đóng các tab thừa và mở sẵn đúng **4 Tab** theo thứ tự từ trái sang phải:
1. **Tab 1:** `.agents/skills/eshop-api-test-generator/references/generator_architecture.png` *(Ảnh sơ đồ 5 giai đoạn bạn tự vẽ trên Draw.io)*.
2. **Tab 2:** `.agents/skills/eshop-api-test-generator/SKILL.md` *(Cấu hình nhận diện Agent Skill)*.
3. **Tab 3:** `.agents/skills/eshop-api-test-generator/references/design_and_pseudocode.md` *(Mã giả thiết kế 5 giai đoạn)*.
4. **Cửa sổ Terminal trong VS Code (`Ctrl + ~`):** Đứng sẵn tại thư mục gốc `D:\KCPM\API-Testing`, gõ `cls` cho màn hình sạch sẽ.

### Bước 1.3: Mở công cụ quay màn hình + Kiểm tra Mic
- **Cách 1 (Có sẵn trên Windows 10/11):** Nhấn tổ hợp phím **`Win + G`** mở Xbox Game Bar $\rightarrow$ Nhìn góc trên trái khung *Capture*, kiểm tra biểu tượng **Microphone** đang bật (không bị gạch chéo) $\rightarrow$ Bấm nút tròn **Start Recording** (`Win + Alt + R`). *(Lưu ý: Windows Game Bar chỉ quay bên trong cửa sổ ứng dụng đang mở là VS Code/Antigravity, rất gọn vì bạn làm mọi thứ ngay trong VS Code!).*
- **Cách 2 (Khuyên dùng nếu có sẵn):** Mở **OBS Studio** $\rightarrow$ Chọn nguồn *Display Capture* (Quay toàn màn hình) + bật *Mic/Aux* $\rightarrow$ Bấm **Start Recording**.

---

## PHẦN 2. Kịch Bản Quay & Lời Thoại Từng Phút (Tổng ~3 phút 30 giây)

*(Bạn không cần đọc thuộc lòng từng chữ — chỉ cần nói tự nhiên theo các ý dưới đây vừa nói vừa click chuột)*

---

### Cảnh 1 (`0:00 – 0:55`): Giới thiệu Cá nhân, Cấu trúc Agent Skill & Sơ đồ 5 Giai đoạn

- **Thao tác trên màn hình:**
  1. Đang mở **Tab 1 (`generator_architecture.png`)**, di chuột chỉ lần lượt từ khối `1` đến khối `5` trên sơ đồ.
  2. Chuyển nhanh sang **Tab 2 (`SKILL.md`)** chỉ vào phần `name: eshop-api-test-generator` ở đầu file, rồi lướt nhanh qua **Tab 3 (`design_and_pseudocode.md`)**.

- **Lời thoại gợi ý để bạn đọc/nói:**
  > *"Xin chào thầy cô, em là Huỳnh Đức Thịnh, mã số sinh viên 23120199, thành viên M3 thực hiện bài tập HW06 API Testing.*
  > *Trong video này, em xin trình bày và chạy thực nghiệm bộ công cụ sinh ca kiểm thử API tự động cho hệ thống EShop, được đóng gói thành một Agent Skill tái sử dụng đặt tại thư mục `.agents/skills/eshop-api-test-generator`.*
  > *Trên màn hình là sơ đồ kiến trúc 5 giai đoạn do em thiết kế:*
  > *- **Giai đoạn 1 (`parse_ground_truth`):** Đọc đồng thời đặc tả `api_specification.md`, các quy tắc nghiệp vụ và bảo mật trong `README.md`, cùng lược đồ bảng và dữ liệu mẫu trong `database.js` để tạo biểu diễn trung gian `EndpointIR`.*
  > *- **Giai đoạn 2:** Sinh tự động bộ ca kiểm thử theo đủ 4 trụ cột kỹ thuật gồm Phân vùng tương đương & Giá trị biên, Chuyển đổi trạng thái, Bảo mật `SEC-01` đến `SEC-07`, và kiểm tra lược đồ JSON Schema.*
  > *- **Giai đoạn 3 (Cổng tự kiểm `Self-Audit Gate`):** Tự động loại bỏ request trùng lặp, cập nhật các ngày hết hạn cũ trong tài liệu mẫu sang năm tiếp theo theo đồng hồ hệ thống, cô lập khóa `UNIQUE` kèm bước xóa dọn dẹp `Teardown`, và đảm bảo số lượng tối thiểu từ 35 ca kiểm thử độc lập trở lên.*
  > *- **Giai đoạn 4 và 5:** Kết xuất ra đặc tả Markdown cùng Postman Collection chuẩn v2.1 có tự động đăng nhập lấy JWT và gắn cứng Header `X-Student-Id: 23120199`, sau đó kích hoạt Newman chạy kiểm chứng trực tiếp trên localhost."*

---

### Cảnh 2 (`0:55 – 2:15`): Chạy Lệnh Sinh Tự Động & Thực Thi Newman Trực Tiếp Cho 1 API

- **Thao tác trên màn hình:**
  Copy sẵn câu lệnh dưới đây dán vào **Terminal của VS Code** (đang đứng ở `D:\KCPM\API-Testing`) rồi bấm **Enter**:

```powershell
python .agents/skills/eshop-api-test-generator/scripts/generator.py --spec eshop-sut/api_specification.md --srs eshop-sut/README.md --db eshop-sut/backend/database.js --endpoint "POST /api/admin/coupons" --student-id 23120199 --out-dir .agents/skills/eshop-api-test-generator/examples --verify-newman --env postman/local.postman_environment.json
```

*(Tùy chọn thêm 15 giây cực kỳ ăn điểm: Ngay sau khi lệnh trên in xong tóm tắt `[VERIFY]`, bạn có thể chạy thêm lệnh Newman CLI ngắn bên dưới để màn hình hiện bảng chạy chi tiết từng dòng xanh/đỏ có log `[X-Student-Id: 23120199]` rất trực quan):*

```powershell
npx newman run .agents/skills/eshop-api-test-generator/examples/Generated_POST_api_admin_coupons_Collection.json -e postman/local.postman_environment.json
```

- **Lời thoại gợi ý trong lúc lệnh đang chạy:**
  > *"Bây giờ em sẽ chạy trực tiếp bộ sinh kiểm thử thông qua `generator.py` cho endpoint quản trị mã giảm giá `POST /api/admin/coupons` với mã sinh viên `23120199` và bật cờ `--verify-newman` kết nối thẳng vào server EShop đang chạy tại `http://localhost:3000`.*
  > *Như trên Terminal hiển thị, bộ sinh đã tự động nhận diện đây là API mức quyền `ADMIN`, trích xuất đủ 8 cột của bảng `coupons`, vượt qua cổng Self-Audit để xuất ra bộ 38 ca kiểm thử độc lập ra file Markdown và Postman Collection.*
  > *Đồng thời bước kiểm chứng Newman xác nhận `script_errors = 0` và `transport_errors = 0` — nghĩa là toàn bộ Collection chạy độc lập hoàn chỉnh, tự động đăng nhập lấy Token, gắn đầy đủ `X-Student-Id: 23120199` cho mọi request, và bắt trúng ngay các lỗi thực tế trên hệ thống EShop như thiếu kiểm tra quyền Admin `SEC-03` và thiếu kiểm tra hợp lệ đầu vào."*

---

### Cảnh 3 (`2:15 – 3:20`): Mở Hai File Kết Quả Vừa Sinh Ra & Kết Luận

- **Thao tác trên màn hình:**
  1. Trong cây thư mục bên trái, bấm mở file vừa được sinh ra:
     `.agents/skills/eshop-api-test-generator/examples/Generated_POST_api_admin_coupons_Cases.md`
     $\rightarrow$ Cuộn nhẹ từ đầu xuống cuối bảng cho thấy phần tổng hợp SRS rules và bảng 38 ca kiểm thử rõ ràng (chỉ chuột vào ngày `"2027-01-31"` đã được cổng Self-Audit tự sửa từ ngày cũ `"2025-01-31"`).
  2. Bấm mở tiếp file JSON kế bên:
     `.agents/skills/eshop-api-test-generator/examples/Generated_POST_api_admin_coupons_Collection.json`
     $\rightarrow$ Chỉ nhanh vào folder `00_Auto_Setup` (tự động login lấy JWT) và đoạn Pre-request Script gắn `X-Student-Id: 23120199`.

- **Lời thoại gợi ý kết thúc video:**
  > *"Cuối cùng, mở hai tệp đầu ra vừa được tạo trong thư mục `examples`:*
  > *- Thứ nhất là tệp đặc tả Markdown liệt kê đầy đủ các quy tắc `FR` và `SEC` liên quan, cùng bảng chi tiết từng ca kiểm thử; đặc biệt cổng Self-Audit đã tự động chuyển ngày hết hạn mẫu `2025-01-31` trong tài liệu cũ sang năm `2027` để ca kiểm thử hợp lệ theo thời gian thực.*
  > *- Thứ hai là tệp Postman Collection v2.1 có sẵn thư mục `Auto_Setup` tự đăng nhập lấy Token và Pre-request Script đính kèm `X-Student-Id: 23120199` trên 100% HTTP request.*
  > *Từ bộ kiểm thử nền tảng do Skill sinh ra này, người kiểm thử tiếp tục phân loại các assertion thất bại thành lỗi thật của SUT và bổ sung thêm các ca kiểm thử nghiệp vụ liên phân hệ như quy trình đã nêu trong `SKILL.md`. Phần trình bày demo của em xin kết thúc tại đây, em cảm ơn thầy cô đã lắng nghe!"*

$\rightarrow$ **Bấm Dừng Quay (`Win + Alt + R` hoặc Stop Recording trên OBS)!**

---

## PHẦN 3. Đăng Lên YouTube & Bàn Giao Link (2 phút)

1. Mở video vừa quay kiểm tra nhanh 10 giây đầu và giữa xem **có tiếng nói của bạn rõ ràng** và **hình không bị đen** là đạt.
   *(Nếu quay bằng `Win + G`, video nằm sẵn trong thư mục `C:\Users\DUC THINH\Videos\Captures`).*
2. Vào `https://studio.youtube.com` $\rightarrow$ Bấm **Create (Tạo) $\rightarrow$ Upload videos (Tải video lên)**.
3. Đặt tiêu đề gọn gàng: `HW06 API Testing - Agent Skill Demo - 23120199`
4. Ở bước **Visibility (Chế độ hiển thị)**: Chọn **Unlisted (Không công khai)** hoặc **Public (Công khai)** *(TUYỆT ĐỐI KHÔNG chọn Private/Riêng tư vì giảng viên chấm bài sẽ không xem được)*.
5. Copy đường link YouTube (dạng `https://youtu.be/...` hoặc `https://www.youtube.com/watch?v=...`) **gửi lại vào khung chat này cho tôi** để tôi gắn vào `README.md`, `Main_Report.md` (`.pdf`), `EVIDENCE_INDEX.md` và xuất lại gói `23120199_HW06_AI_API_100.zip` chốt hạ!
