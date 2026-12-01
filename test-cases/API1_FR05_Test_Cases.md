# Đặc tả Ca Kiểm thử API 1 — Xem Danh sách & Tìm kiếm Sản phẩm (`FR-05`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử:** `GET /api/products` (Query tùy chọn: `?search=keyword`)
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 3.1, 3.3, 3.4, 6.3) & `README.md` (`FR-05`, `FR-14`, `FR-15`, `FR-16`, `SEC-01`..`SEC-07`)
- **Header định danh thực thi:** `X-Student-Id: 23120199`

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

1. **Sự hiện diện của tham số `search`:**
   - **EP1 (Không truyền tham số):** `GET /api/products` — trả về toàn bộ danh sách sản phẩm hiện có.
   - **EP2 (Giá trị rỗng / Biên `len = 0`):** `?search=` — trả về toàn bộ danh sách sản phẩm, không phát sinh lỗi.
   - **EP3 (Chuỗi khoảng trắng):** `?search=%20%20%20` — xử lý cắt khoảng trắng hoặc đối sánh chuỗi khoảng trắng mà không gây lỗi máy chủ.
2. **Phân vùng đối sánh nội dung `search`:**
   - **EP4 (Khớp toàn phần):** Truyền chính xác toàn bộ tên sản phẩm có sẵn.
   - **EP5 (Khớp một phần):** Truyền từ khóa nằm ở đầu (`prefix`), giữa hoặc cuối (`suffix`) tên sản phẩm.
   - **EP6 (Hoa / thường):** Từ khóa viết thường toàn bộ (`lowercase`) và viết hoa toàn bộ (`UPPERCASE`).
   - **EP7 (Tiếng Việt):** Từ khóa tiếng Việt có dấu chuẩn `UTF-8` so với từ khóa không dấu `ASCII`.
   - **EP8 (Không có kết quả):** Chuỗi không khớp bất kỳ sản phẩm nào — trả về mảng rỗng `[]` (`Empty State` theo `FR-05`).
   - **EP9 (Ký tự đặc biệt URL-encoded):** Chứa các ký hiệu `&`, `+`, `@`.
3. **Giá trị biên độ dài `search` (tham chiếu ràng buộc `FR-15`: độ dài `name` $\in [1, 255]$):**
   - **BVA1 (`len = 0`):** `""` (gộp tại EP2).
   - **BVA2 (`len = 1`):** 1 ký tự đơn lẻ (`?search=a`).
   - **BVA3 (`len = 255`):** Ngưỡng độ dài tối đa hợp lệ của tên sản phẩm (`255` ký tự).
   - **BVA4 (`len = 256`):** Giá trị ngay trên biên tối đa (`256` ký tự).
4. **Tham số truy vấn ngoài đặc tả:**
   - **EP10:** Truyền tham số lọc bổ sung `?category_id=1`.

---

## 2. Phân tích Chuyển đổi Trạng thái (State Transitions)

Kết quả truy vấn của `GET /api/products` và `?search=` phụ thuộc trực tiếp vào trạng thái vòng đời của thực thể `Product` và `Category` trong cơ sở dữ liệu:

```text
[S0: Chưa tồn tại]
   ├── (POST /api/products hợp lệ) ─────────────────────► [S1: Đang hiển thị]
   ├── (POST /api/admin/import-products hợp lệ) ────────► [S1: Đang hiển thị]
   └── (Import CSV có dòng lỗi -> Rollback FR-16) ──────► [Giữ nguyên S0: Không xuất hiện khi tìm kiếm]

[S1: Đang hiển thị]
   ├── (PUT /api/products/:id đổi name) ────────────────► [S2: Đã đổi tên] (Tìm tên cũ -> [], Tìm tên mới -> Khớp)
   ├── (PUT /api/products/:id đổi price/description) ───► [S3: Đã cập nhật thuộc tính] (Phản ánh giá mới; SP khác giữ nguyên - FR-15)
   ├── (DELETE /api/categories/:id của SP) ─────────────► [S4: Danh mục gốc bị xóa] (Đảm bảo truy vấn không lỗi 500)
   └── (DELETE /api/products/:id) ──────────────────────► [S5: Đã xóa] (Không còn xuất hiện trên danh sách & kết quả tìm kiếm)
```

---

## 3. Phân tích Kiểm thử Bảo mật (Security — `SEC-01`..`SEC-07`)

Đối chiếu các yêu cầu bảo mật trong đặc tả hệ thống với bề mặt đầu vào của `GET /api/products?search=`:
- **Truy vấn tham số hóa (`SEC-05`):** Đầu vào `search` đi trực tiếp vào mệnh đề tìm kiếm theo tên sản phẩm. Hệ thống bắt buộc dùng `Parameterized Query` để coi mọi dấu nháy đơn (`'`), biểu thức điều kiện logic, mệnh đề kết hợp bảng hoặc dấu chấm phẩy là chuỗi ký tự thông thường, không làm thay đổi cấu trúc truy vấn hay gây lỗi cú pháp SQL.
- **Bảo vệ dữ liệu nhạy cảm (`SEC-01` & `SEC-05`):** Đảm bảo dữ liệu nhạy cảm từ các bảng khác (như bảng `users`) không thể bị truy xuất trái phép thông qua tham số tìm kiếm sản phẩm, đồng thời không rò rỉ `Stack Trace` hoặc cấu trúc bảng SQLite khi gặp ký tự đặc biệt.
- **Xử lý chuỗi HTML/Script an toàn (`SEC-04`):** Phản hồi API phải trả định dạng `application/json` chuẩn xác, không trả về `text/html` phản chiếu trực tiếp chuỗi thẻ `<script>` từ tham số truy vấn.
- **Tính sẵn sàng & Xác thực công khai (`SEC-02`):** Vì xem/tìm kiếm sản phẩm là chức năng công khai, việc gửi kèm `Authorization: Bearer <invalid_token>` (ví dụ client còn lưu token hết hạn trên trình duyệt) không được làm hỏng luồng xem sản phẩm; đồng thời chuỗi truy vấn lớn (`4096` ký tự) phải được xử lý trong thời gian phản hồi hợp lý mà không gây treo tiến trình.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

Dựa trên cấu trúc sản phẩm tại `api_specification.md` (Mục 3.1, 3.3) và các ràng buộc miền giá trị tại `README.md` (`FR-05`, `FR-15`), phản hồi `200 OK` của `GET /api/products` và `GET /api/products?search=` cần tuân thủ lược đồ `JSON Schema (Draft-07)` sau:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": ["id", "name", "price", "category_id"],
    "properties": {
      "id": { "type": "integer", "minimum": 1 },
      "name": { "type": "string", "minLength": 1, "maxLength": 255 },
      "price": { "type": "number", "exclusiveMinimum": 0 },
      "description": { "type": ["string", "null"] },
      "imageUrl": { "type": ["string", "null"] },
      "category_id": { "type": ["integer", "null"], "minimum": 1 }
    },
    "additionalProperties": false
  }
}
```

---

## 5. Danh sách Ca Kiểm thử (Test Cases)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR05-01** | EP (EP1) | Lấy toàn bộ danh sách sản phẩm khi không truyền `search` | `GET /api/products` | DB có sẵn $\ge 1$ sản phẩm | `200 OK` | Trả về JSON array chứa toàn bộ sản phẩm (`length >= 1`); mỗi phần tử có `id`, `name`, `price > 0`, `category_id`. |
| **TC-FR05-02** | EP / BVA (`len=0`) | Tìm kiếm với tham số `search` rỗng | `GET /api/products?search=` | DB có sẵn sản phẩm | `200 OK` | Trả về JSON array gồm toàn bộ sản phẩm (số lượng khớp với `GET /api/products`). |
| **TC-FR05-03** | EP (EP3) | Tìm kiếm với chuỗi chỉ gồm khoảng trắng | `GET /api/products?search=%20%20%20` | DB có sẵn sản phẩm | `200 OK` | Tự động `trim` khoảng trắng trả về tất cả sản phẩm, hoặc trả về mảng rỗng `[]` nếu không có tên chứa 3 dấu cách (không lỗi `500`). |
| **TC-FR05-04** | EP (EP4) | Tìm kiếm khớp chính xác 100% tên sản phẩm | `GET /api/products?search=<tên_sản_phẩm_mẫu>` | Tồn tại ít nhất 1 sản phẩm mẫu | `200 OK` | Trả về JSON array có chứa sản phẩm mang `name` trùng khớp hoàn toàn với từ khóa. |
| **TC-FR05-05** | EP (EP5a) | Tìm kiếm theo từ đầu tiên của tên sản phẩm (`prefix`) | `GET /api/products?search=<từ_đầu_tiên>` | Tồn tại sản phẩm mẫu trong DB | `200 OK` | Mọi sản phẩm trong JSON array trả về đều có `name` chứa `<từ_đầu_tiên>`. |
| **TC-FR05-06** | EP (EP5b) | Tìm kiếm theo cụm từ nằm giữa hoặc cuối tên sản phẩm | `GET /api/products?search=<từ_giữa_hoặc_cuối>` | Tồn tại sản phẩm mẫu trong DB | `200 OK` | Mọi sản phẩm trong JSON array trả về đều có `name` chứa chuỗi con tương ứng. |
| **TC-FR05-07** | EP (EP6a) | Tìm kiếm với từ khóa viết thường toàn bộ (`lowercase`) | `GET /api/products?search=iphone` | Tồn tại sản phẩm có chữ hoa trong tên | `200 OK` | Đối sánh không phân biệt hoa/thường, trả về đúng sản phẩm khớp. |
| **TC-FR05-08** | EP (EP6b) | Tìm kiếm với từ khóa viết hoa toàn bộ (`UPPERCASE`) | `GET /api/products?search=IPHONE` | Tồn tại sản phẩm có chữ thường trong tên | `200 OK` | Đối sánh không phân biệt hoa/thường, trả về đúng sản phẩm khớp. |
| **TC-FR05-09** | EP (EP7a) | Tìm kiếm bằng từ khóa tiếng Việt có dấu (`UTF-8`) | `GET /api/products?search=%C3%81o` | DB có sản phẩm tên tiếng Việt có dấu | `200 OK` | Giải mã đúng chuỗi `UTF-8` tiếng Việt và trả về các sản phẩm khớp. |
| **TC-FR05-10** | EP (EP7b) | Tìm sản phẩm tiếng Việt bằng từ khóa không dấu (`ASCII`) | `GET /api/products?search=Ao` | DB có sản phẩm tên `"Áo..."` | `200 OK` | Trả về các sản phẩm `"Áo..."` thông qua cơ chế tìm kiếm bỏ dấu tiếng Việt. |
| **TC-FR05-11** | EP (EP8) | Tìm kiếm với từ khóa không tồn tại (`Empty State`) | `GET /api/products?search=SanPhamKhongTonTaiXYZ999` | Không yêu cầu | `200 OK` | Trả về mảng JSON rỗng `[]` (phục vụ `Empty State` theo `FR-05`). |
| **TC-FR05-12** | EP (EP9) | Tìm kiếm chứa ký tự đặc biệt đã mã hóa URL (`+`, `&`, `@`) | `GET /api/products?search=C%2B%2B%26Java%40` | Không yêu cầu | `200 OK` | Xử lý an toàn ký tự đặc biệt, trả về `[]` (hoặc sản phẩm khớp nếu có). |
| **TC-FR05-13** | BVA (`len=1`) | Giá trị biên `len = 1`: tìm kiếm với 1 ký tự đơn lẻ | `GET /api/products?search=a` | DB có sẵn sản phẩm | `200 OK` | Trả về JSON array gồm các sản phẩm trong `name` có chứa ký tự `'a'`/`'A'`. |
| **TC-FR05-14** | BVA (`len=255`) | Giá trị biên `len = 255`: độ dài tối đa của tên sản phẩm (`FR-15`) | `GET /api/products?search=<chuỗi_255_ký_tự_a>` | Không yêu cầu | `200 OK` | Xử lý hợp lệ chuỗi dài 255 ký tự và trả về `[]`. |
| **TC-FR05-15** | BVA (`len=256`) | Giá trị biên `len = 256`: vượt quá giới hạn độ dài tên sản phẩm (`max + 1`) | `GET /api/products?search=<chuỗi_256_ký_tự_a>` | Không yêu cầu | `400 Bad Request` | Từ chối từ khóa vượt quá giới hạn 255 ký tự kèm thông báo lỗi validation. |
| **TC-FR05-16** | EP (EP10) | Lọc danh sách sản phẩm theo tham số `category_id` | `GET /api/products?category_id=1` | Tồn tại sản phẩm thuộc `category_id = 1` và `2` | `200 OK` | Chỉ trả về các sản phẩm có `category_id = 1`. |
| **TC-FR05-17** | State (`S0 → S1`) | Sản phẩm mới tạo qua `POST /api/products` xuất hiện ngay khi tìm kiếm | 1. `GET /api/products?search=BanPhimCoM3`<br>2. Admin gọi `POST /api/products` tạo `"BanPhimCoM3"`<br>3. `GET /api/products?search=BanPhimCoM3` | Có `adminToken` hợp lệ | `200 OK` | Bước 1 trả về `[]`; Bước 3 trả về mảng chứa đúng sản phẩm `"BanPhimCoM3"` vừa tạo. |
| **TC-FR05-18** | State (`S1 → S2`) | Đổi tên sản phẩm qua `PUT /api/products/:id` — tìm theo tên cũ không còn kết quả | 1. Admin tạo SP `"ChuotQuangCuM3"` (`id = X`)<br>2. Admin gọi `PUT /api/products/X` đổi `name` thành `"ChuotGamingMoiM3"`<br>3. `GET /api/products?search=ChuotQuangCuM3` | Có `adminToken`, SP `X` đang ở trạng thái `S1` | `200 OK` | Truy vấn theo tên cũ `"ChuotQuangCuM3"` trả về mảng rỗng `[]`. |
| **TC-FR05-19** | State (`S1 → S2`) | Đổi tên sản phẩm qua `PUT /api/products/:id` — tìm theo tên mới trả về đúng sản phẩm | Tiếp nối `TC-FR05-18`: Gọi `GET /api/products?search=ChuotGamingMoiM3` | SP `X` vừa chuyển sang trạng thái `S2` | `200 OK` | Trả về sản phẩm `id = X` với `name = "ChuotGamingMoiM3"`; các sản phẩm khác giữ nguyên (`FR-15`). |
| **TC-FR05-20** | State (`S1 → S3`) | Cập nhật giá (`price`) và mô tả sản phẩm phản ánh tức thời trên kết quả `search` | 1. Admin gọi `PUT /api/products/X` cập nhật `price: 450000`<br>2. `GET /api/products?search=ChuotGamingMoiM3` | SP `X` đang tồn tại | `200 OK` | Phần tử trả về có `price === 450000` (dữ liệu mới nhất, không trả về dữ liệu cũ). |
| **TC-FR05-21** | State (`S2 → S5`) | Xóa sản phẩm qua `DELETE /api/products/:id` — biến mất khỏi danh sách chung và tìm kiếm | 1. Admin gọi `DELETE /api/products/X`<br>2. `GET /api/products?search=ChuotGamingMoiM3`<br>3. `GET /api/products` | SP `X` đang tồn tại | `200 OK` | Cả Bước 2 và Bước 3 đều không còn chứa sản phẩm `id = X` (Bước 2 trả về `[]`). |
| **TC-FR05-22** | State (`S0 → S1` Batch) | Sản phẩm thêm hàng loạt qua `POST /api/admin/import-products` tìm thấy qua `search` | 1. Admin gọi `POST /api/admin/import-products` với 2 SP hợp lệ (`"TaiNgheImportM3_1"`, `"TaiNgheImportM3_2"`)<br>2. `GET /api/products?search=TaiNgheImportM3` | Có `adminToken` hợp lệ | `200 OK` | Kết quả tìm kiếm trả về đủ cả 2 sản phẩm vừa import thành công. |
| **TC-FR05-23** | State (`S0 → S0` Rollback `FR-16`) | Giao dịch nguyên tử khi Import lỗi: dòng hợp lệ đi cùng dòng lỗi không xuất hiện trên `search` | 1. Admin gọi `POST /api/admin/import-products` gồm dòng 1 hợp lệ (`"LoaRollbackM3"`) và dòng 2 lỗi (`name: ""`, `price: -50`)<br>2. `GET /api/products?search=LoaRollbackM3` | Có `adminToken` hợp lệ | `200 OK` | Theo `FR-16` (rollback toàn bộ khi có dòng lỗi), Bước 2 trả về mảng rỗng `[]`. |
| **TC-FR05-24** | State (`S1 → S4`) | Truy vấn tìm kiếm sản phẩm sau khi danh mục gốc bị xóa (`FR-14`) | 1. Admin tạo Category `C`, tạo SP `"ManHinhCatM3"` thuộc `category_id = C`<br>2. Admin gọi `DELETE /api/categories/C`<br>3. `GET /api/products?search=ManHinhCatM3` | Có `adminToken` hợp lệ | `200 OK` | `GET /api/products?search=ManHinhCatM3` vẫn phản hồi ổn định `200 OK`, không văng lỗi `500`. |
| **TC-FR05-25** | Security (`SEC-05`) | Xử lý dấu nháy đơn (`'`) trong từ khóa mà không gây lỗi cú pháp SQL | `GET /api/products?search=O'Reilly` | Không yêu cầu | `200 OK` | `Parameterized Query` xử lý dấu `'` như ký tự văn bản thông thường, trả về `[]` (không trả `500 Internal Server Error`). |
| **TC-FR05-26** | Security (`SEC-05`) | Chống thay đổi logic điều kiện `WHERE` qua biểu thức điều kiện trong `search` | `GET /api/products?search=%27%20OR%20%271%27%3D%271` | DB có sẵn $\ge 1$ sản phẩm | `200 OK` | Không được trả về toàn bộ danh sách sản phẩm; phải coi toàn bộ chuỗi là từ khóa tìm kiếm thuần túy và trả về `[]`. |
| **TC-FR05-27** | Security (`SEC-01`, `SEC-05`) | Cô lập truy vấn bảng `products`, ngăn truy xuất chéo sang dữ liệu người dùng | `GET /api/products?search=test%27%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--` | DB có dữ liệu trong bảng `users` | `200 OK` | Trả về mảng rỗng `[]`; tuyệt đối không xuất hiện bất kỳ `email` hay `password` nào của bảng `users` trong phản hồi. |
| **TC-FR05-28** | Security (`SEC-05`) | Đảm bảo an toàn dữ liệu bảng `products` khi từ khóa chứa từ khóa lệnh DDL (`DROP`) | 1. `GET /api/products?search=a%27%3B%20DROP%20TABLE%20products%3B--`<br>2. `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Bước 1 trả về `[]`; Bước 2 vẫn trả về đầy đủ toàn bộ danh sách sản phẩm bình thường. |
| **TC-FR05-29** | Security (`SEC-04`) | Kiểm tra phản hồi an toàn khi `search` chứa thẻ HTML/Script (`XSS` vector) | `GET /api/products?search=%3Cscript%3Ealert(1)%3C%2Fscript%3E` | Không yêu cầu | `200 OK` | Header `Content-Type` bắt buộc là `application/json`; không phản chiếu chuỗi HTML thô dưới dạng `text/html`, body trả về `[]`. |
| **TC-FR05-30** | Security (Info Disclosure) | Kiểm tra chống rò rỉ `Stack Trace` và thông tin nội bộ CSDL khi truyền ký tự dị dạng | `GET /api/products?search=%27%22%5C%3B%00` | Không yêu cầu | `200 OK` / `400` | Body phản hồi không được chứa từ khóa nội bộ như `SQLITE_ERROR`, đường dẫn file hệ thống hoặc Node.js `Stack Trace`. |
| **TC-FR05-31** | Security (`SEC-02`) | Khả năng chịu lỗi xác thực trên endpoint công khai khi client gửi kèm `Bearer Token` hết hạn/sai | `GET /api/products?search=a` *(Header: `Authorization: Bearer invalid.jwt.token`)* | Không yêu cầu | `200 OK` | Endpoint công khai bỏ qua token không hợp lệ và trả về danh sách sản phẩm khớp bình thường (hoặc không làm sập middleware). |
| **TC-FR05-32** | Security (Availability) | Kiểm tra khả năng chịu tải với chuỗi truy vấn kích thước lớn (`4096` ký tự) | `GET /api/products?search=<chuỗi_4096_ký_tự>` | Không yêu cầu | `200 OK` / `400` / `414` | Phản hồi hoàn tất trong `< 1000ms`, không gây treo server hay lỗi `500`. |
| **TC-FR05-33** | Schema Validation | Xác thực Header `Content-Type` và cấu trúc gốc là mảng JSON (`Root Array`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Header `Content-Type` chứa `application/json`; kiểu dữ liệu gốc của body là `array` (không phải `object` bọc ngoài hay chuỗi). |
| **TC-FR05-34** | Schema Validation | Xác thực đầy đủ các trường bắt buộc và kiểu dữ liệu của từng phần tử `Product` | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Mọi phần tử đều có đủ `id` (`integer`), `name` (`string`), `price` (`number`), `category_id` (`integer`); các trường mô tả/ảnh đúng kiểu chuỗi hoặc `null`. |
| **TC-FR05-35** | Schema Validation | Xác thực ràng buộc miền giá trị trong Schema theo `FR-15` (`price > 0`, `1 <= name.length <= 255`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Toàn bộ sản phẩm trả về thỏa mãn `id >= 1`, `name` không rỗng và `<= 255` ký tự, `price > 0`. |
| **TC-FR05-36** | Schema Validation | Xác thực tính nhất quán Schema khi truy vấn lọc có điều kiện `?search=` | `GET /api/products?search=a` | DB có sản phẩm chứa `'a'` | `200 OK` | Danh sách kết quả lọc tuân thủ chính xác cùng lược đồ `Product JSON Schema` như khi lấy toàn bộ danh sách. |
| **TC-FR05-37** | Schema Validation | Xác thực cấu trúc JSON hợp lệ khi kết quả tìm kiếm rỗng (`Empty Array Schema`) | `GET /api/products?search=KhongTonTaiSchema999` | Không yêu cầu | `200 OK` | Trả về đúng mảng JSON hợp lệ có `length === 0` (`[]`), không trả về `null`, `{}` hay chuỗi rỗng `""`. |
| **TC-FR05-38** | Schema Validation | Kiểm tra nghiêm ngặt danh sách trường trả về (`additionalProperties: false`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Đối tượng sản phẩm chỉ chứa đúng các trường theo đặc tả (`id`, `name`, `price`, `description`, `imageUrl`, `category_id`), không phát sinh trường lạ hoặc trường nhạy cảm nội bộ. |
