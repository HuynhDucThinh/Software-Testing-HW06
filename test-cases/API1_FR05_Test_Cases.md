# Đặc tả Ca Kiểm thử API 1 — Xem Danh sách & Tìm kiếm Sản phẩm (`FR-05`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử:** `GET /api/products` (Query tùy chọn: `?search=keyword`)
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 3.1, 3.3, 3.4, 6.3), `README.md` (`FR-05`, `FR-14`, `FR-15`, `FR-16`, `SEC-01`..`SEC-07`) & dữ liệu khởi tạo `backend/database.js`
- **Header định danh thực thi:** `X-Student-Id: 23120199`

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

1. **Sự hiện diện của tham số `search`:**
   - **EP1 (Không truyền tham số):** `GET /api/products` — trả về toàn bộ danh sách 5 sản phẩm khởi tạo.
   - **EP2 (Giá trị rỗng / Biên `len = 0`):** `?search=` — trả về toàn bộ danh sách sản phẩm, không phát sinh lỗi.
   - **EP3 (Chuỗi khoảng trắng):** `?search=%20%20%20` — đối sánh chuỗi 3 khoảng trắng liên tiếp, trả về mảng rỗng `[]` ổn định (`200 OK`).
2. **Phân vùng đối sánh nội dung `search` (theo dữ liệu seed trong `database.js`):**
   - **EP4 (Khớp toàn phần):** Truyền chính xác tên sản phẩm `"MacBook Pro M3"`.
   - **EP5 (Khớp một phần):** Truyền từ đầu `"Samsung"` (`prefix`) hoặc từ nằm giữa `"Pro"` (`middle`).
   - **EP6 (Hoa / thường):** Từ khóa `"iphone"` (`lowercase`) và `"IPHONE"` (`UPPERCASE`) đối chiếu với `"iPhone 15 Pro Max"`.
   - **EP7 (Tiếng Việt):** Từ khóa tiếng Việt có dấu `"Bàn phím"` (`UTF-8`) so với từ khóa không dấu `"Ban phim"` (`ASCII`).
   - **EP8 (Không có kết quả):** Chuỗi không khớp bất kỳ sản phẩm nào — trả về mảng rỗng `[]` (`Empty State` theo `FR-05`).
   - **EP9 (Ký tự đặc biệt URL-encoded):** Chứa các ký hiệu `&`, `+`, `@`.
3. **Giá trị biên độ dài `search` (tham chiếu ngưỡng độ dài tên sản phẩm `FR-15` $\in [1, 255]$):**
   - **BVA1 (`len = 0`):** `""` (gộp tại EP2).
   - **BVA2 (`len = 1`):** 1 ký tự đơn lẻ (`?search=a`).
   - **BVA3 (`len = 255`):** Chuỗi dài `255` ký tự (`200 OK`, trả về `[]`).
   - **BVA4 (`len = 256`):** Chuỗi dài `256` ký tự vượt độ dài tên sản phẩm tối đa (`200 OK`, không khớp sản phẩm nào nên trả về `[]`).
4. **Tham số truy vấn ngoài đặc tả:**
   - **EP10:** Truyền tham số không được định nghĩa trong Mục 3.1 (`?category_id=1`) — hệ thống bỏ qua an toàn và trả về đầy đủ danh sách sản phẩm.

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

- **Truy vấn tham số hóa (`SEC-05`):** Đầu vào `search` đi vào mệnh đề tìm kiếm tên sản phẩm. Hệ thống bắt buộc dùng `Parameterized Query` để xử lý dấu nháy đơn (`'`), biểu thức điều kiện logic, mệnh đề `UNION SELECT` hoặc dấu chấm phẩy như chuỗi văn bản thuần túy, không làm thay đổi cấu trúc SQL hay văng lỗi `500`.
- **Bảo vệ dữ liệu nhạy cảm (`SEC-01` & `SEC-05`):** Ngăn chặn truy xuất chéo sang bảng `users` (không để lộ `email`/`password`) và không tiết lộ `Stack Trace` / `SQLITE_ERROR` trong phản hồi.
- **Xử lý chuỗi HTML/Script an toàn (`SEC-04`):** Phản hồi API bắt buộc mang `Content-Type: application/json`, không phản chiếu chuỗi `<script>` dưới dạng `text/html`.
- **Tính sẵn sàng & Xác thực công khai (`SEC-02`):** Gửi kèm `Authorization: Bearer <invalid_token>` vào endpoint công khai không làm hỏng luồng xem sản phẩm; chuỗi truy vấn dài `4096` ký tự hoàn tất trong `< 1000ms`.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

Đối chiếu `api_specification.md` (Mục 3.1, 3.3), `README.md` (`FR-05`, `FR-15`) và cấu trúc bảng `products` trong `database.js`:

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

## 5. Danh sách Ca Kiểm thử Đã Hiệu chỉnh Chuẩn hóa (38 Ca Kiểm thử)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng (Đã hiệu chỉnh) |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR05-01** | EP (EP1) | Lấy toàn bộ danh sách sản phẩm khi không truyền `search` | `GET /api/products` | DB đã seed 5 sản phẩm mặc định | `200 OK` | Trả về JSON array gồm đủ 5 sản phẩm khởi tạo; mỗi phần tử có `id`, `name`, `price > 0`, `category_id`. |
| **TC-FR05-02** | EP / BVA (`len=0`) | Tìm kiếm với tham số `search` rỗng | `GET /api/products?search=` | DB có sẵn 5 sản phẩm | `200 OK` | Trả về JSON array gồm toàn bộ sản phẩm (số lượng khớp với `GET /api/products`). |
| **TC-FR05-03** | EP (EP3) | Tìm kiếm với chuỗi chỉ gồm 3 khoảng trắng liên tiếp | `GET /api/products?search=%20%20%20` | DB có 5 sản phẩm mẫu (không tên nào chứa 3 dấu cách liên tiếp) | `200 OK` | Xử lý an toàn không lỗi `500`, trả về mảng JSON rỗng `[]` do không có tên sản phẩm chứa `"   "`. |
| **TC-FR05-04** | EP (EP4) | Tìm kiếm khớp chính xác 100% tên sản phẩm có sẵn | `GET /api/products?search=MacBook%20Pro%20M3` | Sản phẩm `"MacBook Pro M3"` (`id=3`) tồn tại trong DB | `200 OK` | Trả về JSON array độ dài `1`, phần tử duy nhất có `name === "MacBook Pro M3"` và `price === 45000000`. |
| **TC-FR05-05** | EP (EP5a) | Tìm kiếm theo từ đầu tiên của tên sản phẩm (`prefix`) | `GET /api/products?search=Samsung` | Sản phẩm `"Samsung Galaxy S24 Ultra"` (`id=2`) tồn tại | `200 OK` | Trả về JSON array chứa `"Samsung Galaxy S24 Ultra"`; mọi phần tử trả về đều có `name` chứa `"Samsung"`. |
| **TC-FR05-06** | EP (EP5b) | Tìm kiếm theo từ nằm giữa tên sản phẩm (`middle`) | `GET /api/products?search=Pro` | DB có 3 sản phẩm chứa `"Pro"` (`iPhone 15 Pro Max`, `MacBook Pro M3`, `Tai nghe AirPods Pro 2`) | `200 OK` | Trả về JSON array gồm đúng 3 sản phẩm có chứa chuỗi con `"Pro"` trong `name`. |
| **TC-FR05-07** | EP (EP6a) | Tìm kiếm với từ khóa viết thường toàn bộ (`lowercase`) | `GET /api/products?search=iphone` | Sản phẩm `"iPhone 15 Pro Max"` (`id=1`) tồn tại | `200 OK` | Đối sánh không phân biệt hoa/thường đối với ký tự ASCII, trả về mảng chứa `"iPhone 15 Pro Max"`. |
| **TC-FR05-08** | EP (EP6b) | Tìm kiếm với từ khóa viết hoa toàn bộ (`UPPERCASE`) | `GET /api/products?search=IPHONE` | Sản phẩm `"iPhone 15 Pro Max"` (`id=1`) tồn tại | `200 OK` | Đối sánh không phân biệt hoa/thường đối với ký tự ASCII, trả về mảng chứa `"iPhone 15 Pro Max"`. |
| **TC-FR05-09** | EP (EP7a) | Tìm kiếm bằng từ khóa tiếng Việt có dấu (`UTF-8`) | `GET /api/products?search=B%C3%A0n%20ph%C3%ADm` | Sản phẩm `"Bàn phím cơ Keychron Q1"` (`id=5`) tồn tại | `200 OK` | Giải mã đúng `UTF-8` tiếng Việt và trả về mảng chứa `"Bàn phím cơ Keychron Q1"`. |
| **TC-FR05-10** | EP (EP7b) | Tìm sản phẩm tên tiếng Việt bằng từ khóa không dấu (`ASCII`) | `GET /api/products?search=Ban%20phim` | Sản phẩm `"Bàn phím cơ Keychron Q1"` tồn tại; đặc tả không yêu cầu tìm bỏ dấu | `200 OK` | Trả về mảng JSON rỗng `[]` (chuỗi `"Ban phim"` không khớp với chuỗi có dấu `"Bàn phím"` trong SQLite). |
| **TC-FR05-11** | EP (EP8) | Tìm kiếm với từ khóa không tồn tại (`Empty State`) | `GET /api/products?search=SanPhamKhongTonTaiXYZ999` | Không yêu cầu | `200 OK` | Trả về mảng JSON rỗng `[]` (phục vụ hiển thị `Empty State` theo `FR-05`). |
| **TC-FR05-12** | EP (EP9) | Tìm kiếm chứa ký tự đặc biệt đã mã hóa URL (`+`, `&`, `@`) | `GET /api/products?search=C%2B%2B%26Java%40` | Không yêu cầu | `200 OK` | Xử lý an toàn ký tự đặc biệt mà không gây lỗi máy chủ, trả về `[]`. |
| **TC-FR05-13** | BVA (`len=1`) | Giá trị biên `len = 1`: tìm kiếm với 1 ký tự đơn lẻ | `GET /api/products?search=a` | DB có sẵn sản phẩm chứa `'a'` | `200 OK` | Trả về JSON array gồm các sản phẩm trong `name` có chứa ký tự `'a'`/`'A'`. |
| **TC-FR05-14** | BVA (`len=255`) | Giá trị biên `len = 255`: độ dài tối đa của tên sản phẩm (`FR-15`) | `GET /api/products?search=<chuỗi_255_ký_tự_a>` | Không yêu cầu | `200 OK` | Xử lý hợp lệ chuỗi dài 255 ký tự và trả về mảng rỗng `[]`. |
| **TC-FR05-15** | BVA (`len=256`) | Giá trị biên `len = 256`: từ khóa dài hơn độ dài tối đa của tên sản phẩm | `GET /api/products?search=<chuỗi_256_ký_tự_a>` | Không yêu cầu | `200 OK` | Không văng lỗi `400`/`500`; xử lý truy vấn an toàn và trả về mảng rỗng `[]` do không có sản phẩm nào khớp. |
| **TC-FR05-16** | EP (EP10) | Truyền tham số query ngoài đặc tả (`?category_id=1`) | `GET /api/products?category_id=1` | DB có sản phẩm thuộc nhiều `category_id` (`1, 2, 3`) | `200 OK` | Do Mục 3.1 chỉ định nghĩa `?search=`, API bỏ qua tham số lạ `category_id` một cách an toàn và trả về đầy đủ danh sách sản phẩm. |
| **TC-FR05-17** | State (`S0 → S1`) | Sản phẩm mới tạo qua `POST /api/products` xuất hiện ngay khi tìm kiếm | 1. `GET /api/products?search=BanPhimCoM3` (`[]`)<br>2. Admin gọi `POST /api/products` tạo `"BanPhimCoM3"` (`id = X`)<br>3. `GET /api/products?search=BanPhimCoM3`<br>4. *Teardown:* Admin gọi `DELETE /api/products/X` | Có `adminToken` hợp lệ | `200 OK` | Bước 1 trả về `[]`; Bước 3 trả về mảng chứa đúng sản phẩm `"BanPhimCoM3"`; Bước 4 dọn sạch dữ liệu test. |
| **TC-FR05-18** | State (`S1 → S2`) | Đổi tên sản phẩm qua `PUT /api/products/:id` — tìm theo tên cũ không còn kết quả | 1. Admin tạo SP `"ChuotQuangCuM3"` (`id = X`)<br>2. Admin gọi `PUT /api/products/X` đổi `name` thành `"ChuotGamingMoiM3"`<br>3. `GET /api/products?search=ChuotQuangCuM3` | Có `adminToken`, SP `X` đang ở trạng thái `S1` | `200 OK` | Truy vấn theo tên cũ `"ChuotQuangCuM3"` trả về mảng rỗng `[]`. |
| **TC-FR05-19** | State (`S1 → S2`) | Đổi tên sản phẩm qua `PUT /api/products/:id` — tìm theo tên mới trả về đúng sản phẩm | Tiếp nối `TC-FR05-18`: Gọi `GET /api/products?search=ChuotGamingMoiM3` | SP `X` vừa chuyển sang trạng thái `S2` | `200 OK` | Trả về sản phẩm `id = X` với `name = "ChuotGamingMoiM3"`; 5 sản phẩm gốc giữ nguyên không bị ảnh hưởng (`FR-15`). |
| **TC-FR05-20** | State (`S1 → S3`) | Cập nhật giá (`price`) và mô tả sản phẩm phản ánh tức thời trên kết quả `search` | 1. Admin gọi `PUT /api/products/X` cập nhật `price: 450000`<br>2. `GET /api/products?search=ChuotGamingMoiM3` | SP `X` đang tồn tại | `200 OK` | Phần tử trả về có `price === 450000` (phản ánh dữ liệu mới nhất tức thời). |
| **TC-FR05-21** | State (`S2 → S5`) | Xóa sản phẩm qua `DELETE /api/products/:id` — biến mất khỏi danh sách chung và tìm kiếm | 1. Admin gọi `DELETE /api/products/X`<br>2. `GET /api/products?search=ChuotGamingMoiM3`<br>3. `GET /api/products` | SP `X` đang tồn tại | `200 OK` | Bước 2 trả về `[]`; Bước 3 không còn chứa sản phẩm `id = X`. |
| **TC-FR05-22** | State (`S0 → S1` Batch) | Sản phẩm thêm hàng loạt qua `POST /api/admin/import-products` tìm thấy qua `search` | 1. Admin gọi `POST /api/admin/import-products` với 2 SP hợp lệ (`"TaiNgheImportM3_1"`, `"TaiNgheImportM3_2"`)<br>2. `GET /api/products?search=TaiNgheImportM3`<br>3. *Teardown:* Admin gọi `DELETE /api/products/:id` cho 2 SP vừa import | Có `adminToken` hợp lệ | `200 OK` | Bước 2 trả về đủ cả 2 sản phẩm vừa import; Bước 3 khôi phục lại trạng thái DB ban đầu. |
| **TC-FR05-23** | State (`S0 → S0` Rollback `FR-16`) | Giao dịch nguyên tử khi Import lỗi: dòng hợp lệ đi cùng dòng lỗi không xuất hiện trên `search` | 1. Admin gọi `POST /api/admin/import-products` gồm dòng 1 hợp lệ (`"LoaRollbackM3"`, `price: 100000`) và dòng 2 lỗi (`name: ""`, `price: -50`)<br>2. `GET /api/products?search=LoaRollbackM3` | Có `adminToken` hợp lệ | `200 OK` | Theo `FR-16` (rollback toàn bộ khi có dòng lỗi), Bước 2 bắt buộc trả về mảng rỗng `[]`. |
| **TC-FR05-24** | State (`S1 → S4`) | Truy vấn tìm kiếm sản phẩm sau khi danh mục gốc bị xóa (`FR-14`) | 1. Admin tạo Category `C`, tạo SP `"ManHinhCatM3"` (`id = Y`) thuộc `category_id = C`<br>2. Admin gọi `DELETE /api/categories/C`<br>3. `GET /api/products?search=ManHinhCatM3`<br>4. *Teardown:* Admin gọi `DELETE /api/products/Y` | Có `adminToken` hợp lệ | `200 OK` | Bước 3 vẫn phản hồi ổn định `200 OK` mà không văng lỗi `500`; Bước 4 xóa sạch sản phẩm test `Y`. |
| **TC-FR05-25** | Security (`SEC-05`) | Xử lý dấu nháy đơn (`'`) trong từ khóa mà không gây lỗi cú pháp SQL | `GET /api/products?search=O'Reilly` | Không yêu cầu | `200 OK` | `Parameterized Query` xử lý dấu `'` như ký tự văn bản thông thường, trả về `[]` (không trả `500 Internal Server Error`). |
| **TC-FR05-26** | Security (`SEC-05`) | Chống thay đổi logic điều kiện `WHERE` qua biểu thức điều kiện trong `search` | `GET /api/products?search=%27%20OR%20%271%27%3D%271` | DB có sẵn 5 sản phẩm | `200 OK` | Không được trả về toàn bộ danh sách sản phẩm; phải coi chuỗi đầu vào là từ khóa thuần túy và trả về `[]`. |
| **TC-FR05-27** | Security (`SEC-01`, `SEC-05`) | Cô lập truy vấn bảng `products`, ngăn truy xuất chéo sang dữ liệu người dùng | `GET /api/products?search=test%27%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--` | DB có dữ liệu trong bảng `users` | `200 OK` | Trả về mảng rỗng `[]`; tuyệt đối không xuất hiện `email` hay `password` của bảng `users` trong phản hồi. |
| **TC-FR05-28** | Security (`SEC-05`) | Đảm bảo an toàn dữ liệu bảng `products` khi từ khóa chứa từ khóa lệnh DDL (`DROP`) | 1. `GET /api/products?search=a%27%3B%20DROP%20TABLE%20products%3B--`<br>2. `GET /api/products` | DB có sẵn 5 sản phẩm | `200 OK` | Bước 1 trả về `[]`; Bước 2 vẫn trả về đầy đủ toàn bộ danh sách sản phẩm bình thường. |
| **TC-FR05-29** | Security (`SEC-04`) | Kiểm tra phản hồi an toàn khi `search` chứa thẻ HTML/Script (`XSS` vector) | `GET /api/products?search=%3Cscript%3Ealert(1)%3C%2Fscript%3E` | Không yêu cầu | `200 OK` | Header `Content-Type` bắt buộc là `application/json`; không phản chiếu HTML thô dưới dạng `text/html`, body trả về `[]`. |
| **TC-FR05-30** | Security (Info Disclosure) | Kiểm tra chống rò rỉ `Stack Trace` và thông tin nội bộ CSDL khi truyền ký tự dị dạng | `GET /api/products?search=%27%22%5C%3B%00` | Không yêu cầu | `200 OK` | `Parameterized Query` xử lý ký tự đặc biệt như văn bản thuần trả về `200 OK` kèm `[]`; body tuyệt đối không chứa `SQLITE_ERROR`, HTML lỗi hay `Stack Trace`. |
| **TC-FR05-31** | Security (`SEC-02`) | Khả năng chịu lỗi xác thực trên endpoint công khai khi client gửi kèm `Bearer Token` hết hạn/sai | `GET /api/products?search=a` *(Header: `Authorization: Bearer invalid.jwt.token`)* | Không yêu cầu | `200 OK` | Endpoint công khai bỏ qua token không hợp lệ và trả về danh sách sản phẩm khớp bình thường. |
| **TC-FR05-32** | Security (Availability) | Kiểm tra khả năng chịu tải với chuỗi truy vấn kích thước lớn (`4096` ký tự) | `GET /api/products?search=<chuỗi_4096_ký_tự>` | Không yêu cầu | `200 OK` | Xử lý hợp lệ chuỗi truy vấn dài `4096` ký tự trả về `200 OK` kèm `[]` trong `< 1000ms`, không gây treo server hay lỗi `500`. |
| **TC-FR05-33** | Schema Validation | Xác thực Header `Content-Type` và cấu trúc gốc là mảng JSON (`Root Array`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Header `Content-Type` chứa `application/json`; kiểu dữ liệu gốc của body là `array`. |
| **TC-FR05-34** | Schema Validation | Xác thực đầy đủ các trường bắt buộc và kiểu dữ liệu của từng phần tử `Product` | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Mọi phần tử đều có đủ `id` (`integer`), `name` (`string`), `price` (`number`), `category_id` (`integer`); `description` và `imageUrl` đúng kiểu chuỗi hoặc `null`. |
| **TC-FR05-35** | Schema Validation | Xác thực ràng buộc miền giá trị trong Schema theo `FR-15` (`price > 0`, `1 <= name.length <= 255`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Toàn bộ sản phẩm trả về thỏa mãn `id >= 1`, `name` không rỗng và `<= 255` ký tự, `price > 0`. |
| **TC-FR05-36** | Schema Validation | Xác thực tính nhất quán Schema khi truy vấn lọc có điều kiện `?search=` | `GET /api/products?search=a` | DB có sản phẩm chứa `'a'` | `200 OK` | Danh sách kết quả lọc tuân thủ chính xác cùng lược đồ `Product JSON Schema` như khi lấy toàn bộ danh sách. |
| **TC-FR05-37** | Schema Validation | Xác thực cấu trúc JSON hợp lệ khi kết quả tìm kiếm rỗng (`Empty Array Schema`) | `GET /api/products?search=KhongTonTaiSchema999` | Không yêu cầu | `200 OK` | Trả về đúng mảng JSON hợp lệ có `length === 0` (`[]`), không trả về `null`, `{}` hay chuỗi rỗng `""`. |
| **TC-FR05-38** | Schema Validation | Kiểm tra nghiêm ngặt danh sách trường trả về (`additionalProperties: false`) | `GET /api/products` | DB có sẵn sản phẩm | `200 OK` | Đối tượng sản phẩm chỉ chứa đúng 6 trường (`id`, `name`, `price`, `description`, `imageUrl`, `category_id`), không phát sinh trường lạ nội bộ. |

---

## 6. Kết quả Rà soát & Kiểm duyệt — Audit Log (38 Ca Kiểm thử Ban đầu)

### 6.1 Thống kê Tổng hợp Kết quả Audit
| Phân loại nhãn Audit | Số lượng | Tỷ lệ (%) | Hành động xử lý |
| :--- | :---: | :---: | :--- |
| **`VALID`** | 23 | 60.5% | Giữ nguyên đưa vào bộ kiểm thử thực thi |
| **`INVALID`** | 4 | 10.5% | Đã viết lại đầu vào và kỳ vọng bám sát đặc tả & dữ liệu seed (`TC-FR05-09, 10, 15, 16`) |
| **`INCOMPLETE`** | 11 | 28.9% | Đã bổ sung dữ liệu mẫu thực tế, xóa kỳ vọng nước đôi chốt đơn trị và thêm bước `Teardown` (`TC-FR05-03..08, 17, 22, 24, 30, 32`) |
| **Tổng cộng** | **38** | **100%** | **100% ca kiểm thử sẵn sàng thực thi tự động** |

### 6.2 Bảng Chi tiết Đánh giá Từng Ca Kiểm thử (`TC-FR05-01` → `TC-FR05-38`)

| Mã TC | Nhãn Audit | Lý do Đánh giá (Audit Reasoning) | Nội dung Hiệu chỉnh Đã Thực hiện |
| :--- | :---: | :--- | :--- |
| **TC-FR05-01** | `VALID` | Đúng đặc tả Mục 3.1 `api_specification.md` và `FR-05`; kiểm tra luồng lấy toàn bộ sản phẩm rõ ràng. | Cụ thể hóa số lượng 5 sản phẩm seed mặc định. |
| **TC-FR05-02** | `VALID` | Biên độ dài `len = 0` (`?search=`) hợp lệ, phản ánh đúng hành vi không lọc từ khóa. | Không cần sửa. |
| **TC-FR05-03** | `INCOMPLETE` | Bản gốc viết kết quả kỳ vọng nước đôi (*"trả về tất cả sản phẩm HOẶC trả về mảng rỗng `[]`"*), không thể lập trình assertion tự động đơn trị. | Chốt kỳ vọng rõ ràng đối chiếu với 5 tên sản phẩm mẫu (không tên nào chứa 3 dấu cách liên tiếp $\rightarrow$ trả về `200 OK` kèm `[]`). |
| **TC-FR05-04** | `INCOMPLETE` | Sử dụng chuỗi giữ chỗ trừu tượng `<tên_sản_phẩm_mẫu>`, thiếu giá trị cụ thể để chạy tự động trên Newman. | Thay bằng tên sản phẩm thực tế trong `database.js`: `"MacBook Pro M3"` (`price: 45000000`). |
| **TC-FR05-05** | `INCOMPLETE` | Sử dụng placeholder `<từ_đầu_tiên>`, chưa gắn với dữ liệu thực tế của SUT. | Thay bằng từ khóa thực tế `"Samsung"` (đối chiếu với `"Samsung Galaxy S24 Ultra"`). |
| **TC-FR05-06** | `INCOMPLETE` | Sử dụng placeholder `<từ_giữa_hoặc_cuối>`, chưa xác định số lượng phần tử khớp kỳ vọng. | Thay bằng từ khóa `"Pro"` khớp chính xác 3 sản phẩm mẫu (`iPhone 15 Pro Max`, `MacBook Pro M3`, `Tai nghe AirPods Pro 2`). |
| **TC-FR05-07** | `INCOMPLETE` | Đã chọn từ khóa `iphone` nhưng chưa gắn rõ phần tử mục tiêu trong DB để kiểm chứng chính xác. | Chỉ rõ đối tượng đối chiếu là sản phẩm `id = 1` (`"iPhone 15 Pro Max"`). |
| **TC-FR05-08** | `INCOMPLETE` | Chưa chỉ rõ phần tử mục tiêu cần xuất hiện trong mảng kết quả khi tìm `IPHONE`. | Chỉ rõ đối tượng đối chiếu là sản phẩm `id = 1` (`"iPhone 15 Pro Max"`). |
| **TC-FR05-09** | `INVALID` | Giả định sai miền dữ liệu của SUT: tự đặt từ khóa `"Áo"` (`%C3%81o`), trong khi EShop trong `database.js` chỉ bán thiết bị công nghệ, không có sản phẩm nào chứa chữ `"Áo"`. | Đổi sang từ khóa tiếng Việt có dấu tồn tại thật trong DB: `"Bàn phím"` (`B%C3%A0n%20ph%C3%ADm` $\rightarrow$ khớp `"Bàn phím cơ Keychron Q1"`). |
| **TC-FR05-10** | `INVALID` | Suy diễn vượt quá đặc tả: cả `README.md` (`FR-05`) lẫn `api_specification.md` đều không yêu cầu tính năng tìm kiếm bỏ dấu tiếng Việt (accent-insensitive), lại dùng từ khóa `"Ao"` không tồn tại. | Đổi sang từ khóa không dấu `"Ban phim"` và sửa kết quả kỳ vọng đúng đặc tả: trả về `200 OK` với mảng rỗng `[]`. |
| **TC-FR05-11** | `VALID` | Phản ánh chính xác yêu cầu dữ liệu cho trạng thái rỗng (`Empty State`) tại `FR-05`. | Không cần sửa. |
| **TC-FR05-12** | `VALID` | Kiểm tra hợp lệ việc giải mã URL đối với các ký tự đặc biệt (`+`, `&`, `@`). | Không cần sửa. |
| **TC-FR05-13** | `VALID` | Giá trị biên dương nhỏ nhất `len = 1` (`?search=a`) hợp lệ và có sản phẩm khớp trong DB. | Không cần sửa. |
| **TC-FR05-14** | `VALID` | Giá trị biên `len = 255` kiểm tra an toàn độ dài chuỗi truy vấn khớp ngưỡng độ dài tên sản phẩm. | Không cần sửa. |
| **TC-FR05-15** | `INVALID` | Áp dụng nhầm ràng buộc đặc tả: giới hạn `<= 255` ký tự thuộc `FR-15` (dành cho thêm/sửa tên sản phẩm), không phải quy tắc validation trả lỗi `400 Bad Request` của thanh tìm kiếm `FR-05`. | Sửa Expected Status từ `400 Bad Request` thành `200 OK` với kết quả trả về mảng rỗng `[]`. |
| **TC-FR05-16** | `INVALID` | Suy diễn theo quy ước REST chung: tự giả định `GET /api/products` hỗ trợ lọc `?category_id=1`, trong khi Mục 3.1 `api_specification.md` chỉ định nghĩa duy nhất `?search=keyword`. | Đổi kỳ vọng thành kiểm tra tính bền vững: API bỏ qua tham số lạ `category_id` và trả về đầy đủ danh sách sản phẩm (`200 OK`). |
| **TC-FR05-17** | `INCOMPLETE` | Kịch bản chuyển trạng thái `S0 → S1` đúng logic nhưng thiếu bước `Teardown` xóa sản phẩm sau khi test, gây lệch số lượng sản phẩm cho các ca chạy sau. | Bổ sung Bước 4 (`DELETE /api/products/X`) để khôi phục trạng thái CSDL. |
| **TC-FR05-18** | `VALID` | Kiểm tra chặt chẽ chiều mất hiệu lực của tên cũ sau khi chuyển trạng thái `S1 → S2` (`PUT`). | Không cần sửa (sản phẩm `X` được dọn ở `TC-FR05-21`). |
| **TC-FR05-19** | `VALID` | Kiểm tra chiều tìm thấy tên mới và tính cô lập không ảnh hưởng sản phẩm khác theo đúng `FR-15`. | Không cần sửa. |
| **TC-FR05-20** | `VALID` | Kiểm tra tính nhất quán dữ liệu tức thời sau khi cập nhật `price` qua `PUT /api/products/:id`. | Không cần sửa. |
| **TC-FR05-21** | `VALID` | Kiểm tra chuyển trạng thái `S2 → S5` (`DELETE`) đồng thời đóng vai trò dọn dẹp sản phẩm `X` cho chuỗi `TC-FR05-18..21`. | Không cần sửa. |
| **TC-FR05-22** | `INCOMPLETE` | Kiểm tra trạng thái sau `POST /api/admin/import-products` đúng đặc tả Mục 6.3 nhưng thiếu bước xóa 2 sản phẩm vừa import sau khi xác nhận. | Bổ sung Bước 3 (`DELETE /api/products/:id`) cho cả 2 sản phẩm vừa import. |
| **TC-FR05-23** | `VALID` | Bám sát yêu cầu giao dịch nguyên tử (`all-or-nothing rollback`) của `FR-16` kết hợp xác minh qua `FR-05`. | Không cần sửa. |
| **TC-FR05-24** | `INCOMPLETE` | Kịch bản xóa `Category` gốc (`FR-14`) rất tốt để bắt lỗi mồ côi khóa ngoại, nhưng thiếu bước xóa sản phẩm test `ManHinhCatM3` sau khi chạy xong. | Bổ sung Bước 4 (`DELETE /api/products/Y`) để dọn dẹp dữ liệu test. |
| **TC-FR05-25** | `VALID` | Kiểm tra trực diện `SEC-05` đối với ký tự nháy đơn `'` gây đứt chuỗi truy vấn SQL. | Không cần sửa. |
| **TC-FR05-26** | `VALID` | Ca kiểm thử trọng tâm phát hiện lỗ hổng nối chuỗi SQL (`' OR '1'='1`) vi phạm `SEC-05`. | Không cần sửa. |
| **TC-FR05-27** | `VALID` | Kết hợp kiểm tra `SEC-01` & `SEC-05` ngăn chặn `UNION SELECT` trích xuất bảng `users` (gồm 6 cột tương ứng cấu trúc 6 cột của bảng `products` trong `database.js`). | Không cần sửa. |
| **TC-FR05-28** | `VALID` | Kiểm tra an toàn chống phá hủy bảng dữ liệu qua stacked query (`DROP TABLE`). | Không cần sửa. |
| **TC-FR05-29** | `VALID` | Kiểm tra đúng yêu cầu `SEC-04` kết hợp xác thực header `Content-Type: application/json`. | Không cần sửa. |
| **TC-FR05-30** | `INCOMPLETE` | Bản đầu ghi Expected Status nước đôi `200 OK / 400`, trong khi thanh tìm kiếm `FR-05` dùng `Parameterized Query` (`SEC-05`) phải coi chuỗi ký tự đặc biệt là từ khóa văn bản thuần túy. | Chốt kỳ vọng đơn trị `200 OK` kèm `[]`, tuyệt đối không lộ `SQLITE_ERROR` hoặc HTML lỗi nội bộ. |
| **TC-FR05-31** | `VALID` | Tình huống thực tế khi trình duyệt còn lưu JWT cũ gửi kèm vào API công khai. | Không cần sửa. |
| **TC-FR05-32** | `INCOMPLETE` | Bản đầu để mở `200 OK / 400 / 414`, thiếu tính quyết định khi chấm tự động trên Express/Node.js (mặc định giới hạn header `16KB` hoàn toàn nhận URL `4096` ký tự). | Chốt kỳ vọng đơn trị `200 OK` kèm `[]` và thời gian phản hồi `< 1000ms`. |
| **TC-FR05-33** | `VALID` | Xác thực đúng kiểu gốc `array` và định dạng `application/json` của Mục 3.1. | Không cần sửa. |
| **TC-FR05-34** | `VALID` | Danh sách trường (`id`, `name`, `price`, `description`, `imageUrl`, `category_id`) khớp chính xác 100% với cả `api_specification.md` lẫn bảng `products` trong `database.js`. | Không cần sửa. |
| **TC-FR05-35** | `VALID` | Kiểm tra đúng các ràng buộc miền giá trị `price > 0` và `1 <= name.length <= 255` từ `FR-15`. | Không cần sửa. |
| **TC-FR05-36** | `VALID` | Đảm bảo cấu trúc trả về không bị biến dạng khi đi qua nhánh code lọc `?search=`. | Không cần sửa. |
| **TC-FR05-37** | `VALID` | Xác thực chặt chẽ kiểu trả về `[]` khi không có kết quả khớp. | Không cần sửa. |
| **TC-FR05-38** | `VALID` | Đảm bảo `additionalProperties: false` khớp đúng 6 cột của bảng `products`, không lộ dữ liệu thừa. | Không cần sửa. |

### 6.3 Ghi chú Đối chiếu Giữa Gợi ý Của AI và Quyết định Kiểm duyệt Của Sinh viên
- **Phát hiện độc lập của sinh viên ngoài danh sách gợi ý sơ bộ của AI:** Ở lượt gợi ý rà soát đầu tiên (Turn #07), AI chỉ liệt kê 3 ca `INVALID` (`TC-FR05-10, 15, 16`) mà bỏ sót `TC-FR05-09` (tìm từ khóa `"Áo"`). Khi đối chiếu trực tiếp dữ liệu khởi tạo trong `eshop-sut/backend/database.js`, sinh viên phát hiện cửa hàng chỉ có 5 thiết bị điện tử — hoàn toàn không có mặt hàng thời trang `"Áo"` — nên đã bổ sung `TC-FR05-09` vào nhóm `INVALID` và đổi sang từ khóa thực tế `"Bàn phím"`.
- **Hiệu chỉnh nhãn `VALID` $\rightarrow$ `INCOMPLETE` để loại bỏ kỳ vọng nước đôi:** Trong đợt rà soát hoàn thiện, sinh viên tiếp tục bác bỏ nhãn `VALID` của `TC-FR05-30` (`200 OK / 400`) và `TC-FR05-32` (`200 OK / 400 / 414`) sang `INCOMPLETE`, chốt cứng kỳ vọng đơn trị `200 OK` kèm `[]` theo đúng cơ chế `Parameterized Query` (`SEC-05`) và cấu hình mặc định của Express.js.

---

## 7. Danh sách Ca Kiểm thử Mở rộng — 16 Ca (`TC-FR05-39` → `TC-FR05-54`)

> **Minh bạch nguồn gốc thiết kế các ca mở rộng (Tuân thủ Mục 6.3 & Mục 9):**
> - **Đợt 1 (`TC-FR05-39` → `TC-FR05-44` — 6 ca):** Kịch bản mở rộng do AI đề xuất sau bước Audit ban đầu (Turn #08–#09), được sinh viên rà soát và đưa vào bộ kiểm thử thực thi.
> - **Đợt 2 (`TC-FR05-45` → `TC-FR05-49` — 5 ca):** Kịch bản mở rộng chuyên sâu do AI hỗ trợ tổng hợp ở giai đoạn hoàn thiện kỹ thuật (Turn #24), được sinh viên chuẩn hóa lại tiêu chí kỳ vọng đơn trị.
> - **Đợt 3 (`TC-FR05-50` → `TC-FR05-54` — 5 ca):** Nhóm 5 ca kiểm thử do sinh viên trực tiếp lựa chọn từ quá trình rà soát mã nguồn `server.js` (`A1, A2, A3, A4, A6` — tập trung vào lỗ hổng `Unauthenticated PUT`, bỏ sót kiểm tra `price > 0` và `role === 'admin'` trên `import-products`, `Blind Boolean SQLi` và xử lý khoảng trắng đầu/cuối từ khóa).

### 7.1 Bảng Đặc tả Ca Kiểm thử Mở rộng (`TC-FR05-39` → `TC-FR05-54`)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR05-39** | Security (`SQL LIKE Wildcard` — `SEC-05`) | Kiểm tra xử lý ký tự đại diện `%` và `_` trong mệnh đề tìm kiếm `LIKE` | `GET /api/products?search=%25` | 5 sản phẩm mẫu không có tên nào chứa ký tự `%` | `200 OK` | Hệ thống escape ký tự đại diện `%` của SQL `LIKE`, trả về mảng rỗng `[]` (nếu trả về cả 5 sản phẩm chứng tỏ thiếu `ESCAPE` wildcard). |
| **TC-FR05-40** | Security (`HTTP Parameter Pollution`) | Gửi trùng lặp tham số truy vấn `?search=iPhone&search=Samsung` trên Express.js | `GET /api/products?search=iPhone&search=Samsung` | DB có sẵn sản phẩm | `200 OK` | Server xử lý mảng tham số truy vấn an toàn trả về `200 OK` (mảng JSON hợp lệ, không văng lỗi `500 Internal Server Error` hay lộ lỗi SQL). |
| **TC-FR05-41** | EP / Engine Edge (`UTF-8 Case Sensitivity`) | Tìm kiếm từ khóa tiếng Việt viết HOA có dấu (`"BÀN PHÍM"`) trên nền SQLite | `GET /api/products?search=B%C3%80N%20PH%C3%8DM` | Sản phẩm `"Bàn phím cơ Keychron Q1"` (`id=5`) tồn tại | `200 OK` | Kiểm chứng khả năng tìm kiếm không phân biệt hoa/thường với tiếng Việt Unicode (`FR-05` thân thiện người dùng trả về `"Bàn phím cơ Keychron Q1"` thay vì bị giới hạn ASCII mặc định của SQLite `LIKE`). |
| **TC-FR05-42** | State + Security (`Stored XSS` — `SEC-04`) | Lan truyền dữ liệu chứa chuỗi HTML/Script từ luồng tạo sản phẩm sang kết quả tìm kiếm | 1. Admin gọi `POST /api/products` tạo SP có `name = "CapSac <img src=x onerror=alert(1)>"` (`id = Z`)<br>2. `GET /api/products?search=CapSac`<br>3. *Teardown:* Admin gọi `DELETE /api/products/Z` | Có `adminToken` hợp lệ | `200 OK` | Phản hồi ở Bước 2 giữ nguyên định dạng `application/json` hợp lệ, tuân thủ `Product JSON Schema` và không gây lỗi parse JSON; Bước 3 xóa sạch SP `Z`. |
| **TC-FR05-43** | Cross-Pool State (`Pool B` $\leftrightarrow$ `Pool A`) | Bảo toàn thông tin sản phẩm trên kết quả `search` xuyên suốt chu trình Đặt hàng (`FR-08`) & Hủy đơn (`FR-10`) | 1. `GET /api/products?search=Keychron` (lưu `price` ban đầu)<br>2. User gọi `POST /api/cart` thêm SP `id=5` $\rightarrow$ `POST /api/checkout` (tạo đơn `pending`) $\rightarrow$ `PUT /api/orders/:id/cancel` (`canceled`)<br>3. `GET /api/products?search=Keychron` | Có `userToken` hợp lệ (`test@eshop.com`) | `200 OK` | Sản phẩm `"Bàn phím cơ Keychron Q1"` ở Bước 3 giữ nguyên `id = 5`, `name`, `price = 4000000` và `category_id = 3`, không bị biến đổi ngoài ý muốn bởi giao dịch đơn hàng. |
| **TC-FR05-44** | Security + State (`HTTP Verb Tampering` — `FR-12`, `SEC-03`) | Kiểm tra ranh giới phân quyền giữa đọc công khai và ghi quản trị trên cùng URI `/api/products` | 1. Admin tạo SP tạm `ProtectedProdM3` (`id = T`) để bảo toàn dữ liệu gốc<br>2. User thường (`role='user'`) gọi `POST /api/products` và `DELETE /api/products/T`<br>3. Gọi `GET /api/products?search=Keychron` kiểm chứng dữ liệu đọc công khai *(kèm Teardown dọn SP tạm)* | Có `adminToken` và `userToken` của tài khoản thường | `403` (Bước 2) & `200 OK` (Bước 3) | Bước 2 bị từ chối truy cập trên cả `POST` lẫn `DELETE` theo `FR-12` & `SEC-03` (`403 Forbidden`); Bước 3 xác nhận sản phẩm gốc `"Bàn phím cơ Keychron Q1"` (`id = 5`) vẫn hiển thị bình thường. |
| **TC-FR05-45** | Security (`SQL LIKE Single-Char Wildcard _` — `SEC-05`) | Kiểm tra xử lý ký tự đại diện đơn `_` trong mệnh đề `SQL LIKE` (`iPhone_15`) | `GET /api/products?search=iPhone_15` | Tên sản phẩm `id=1` là `"iPhone 15 Pro Max"` (chứa dấu cách, không chứa dấu `_`) | `200 OK` | Hệ thống phải escape ký tự `_` của toán tử `LIKE` và trả về mảng rỗng `[]` (không được để `_` khớp nhầm dấu cách `' '`). |
| **TC-FR05-46** | Engine Edge (`Unicode NFD vs NFC Normalization`) | Tìm kiếm tiếng Việt mã hóa tổ hợp `Unicode NFD` (`"Ba\u0300n phi\u0301m"`) đối chiếu dữ liệu dựng sẵn `NFC` | `GET /api/products?search=Ba%CC%80n%20phi%CC%81m` | Sản phẩm `"Bàn phím cơ Keychron Q1"` (`id=5`) lưu ở chuẩn `Unicode NFC` | `200 OK` | Backend chuẩn hóa chuỗi đầu vào `.normalize('NFC')` trước khi truy vấn, trả về đúng `"Bàn phím cơ Keychron Q1"` (`id=5`). |
| **TC-FR05-47** | Domain Scope (`Column Scope: name vs description`) | Kiểm chứng phạm vi tìm kiếm chỉ lọc trên cột `name`, không khớp lan sang cột `description` (`"Apple"`) | `GET /api/products?search=Apple` | Sản phẩm `id=1` có `name = "iPhone 15 Pro Max"` và `description = "Điện thoại cao cấp của Apple"` | `200 OK` | Theo đúng `FR-05` (*tìm kiếm theo tên*), truy vấn trả về mảng rỗng `[]`, không khớp nhầm nội dung trong cột `description`. |
| **TC-FR05-48** | Security (`Null-Byte %00 Injection`) | Truyền ký tự kết thúc chuỗi C (`%00`) vào đầu tham số `?search=%00MacBook` | `GET /api/products?search=%00MacBook` | DB có sẵn 5 sản phẩm mẫu | `200 OK` | `Parameterized Query` xử lý an toàn byte `\x00` trả về `200 OK` kèm `[]` (không bị cắt cụt chuỗi C gây lộ toàn bộ 5 sản phẩm và không văng lỗi `500`). |
| **TC-FR05-49** | Cross-Endpoint Contract (`Search vs Detail Type Consistency`) | Đối chiếu tính nhất quán kiểu dữ liệu `price` của sản phẩm ID chẵn (`id=2`) giữa `?search=Samsung` và `/api/products/2` | 1. `GET /api/products?search=Samsung` (lấy `searchItem.price`)<br>2. `GET /api/products/2` (lấy `detailItem.price`) | Sản phẩm `"Samsung Galaxy S24 Ultra"` (`id=2`, `price=28000000`) tồn tại | `200 OK` | Cả 2 endpoint đều trả về `price` có cùng kiểu số `number` (`28000000`), không bị ép kiểu sai lệch thành `string` ở endpoint chi tiết. |
| **TC-FR05-50** | Security + State (`Unauthenticated PUT Tampering` — `FR-12`, `SEC-02`, `SEC-03`) | Chặn yêu cầu `PUT /api/products/:id` không gửi Token sửa tên/giá sản phẩm làm sai lệch kết quả tìm kiếm công khai | 1. Admin tạo SP tạm `"OriginalPutM3"` (`price: 500000`, `id = P_put`)<br>2. Gọi `PUT /api/products/P_put` **không đính kèm Token** sửa `name = "HackedPutM3"`, `price = 1`<br>3. Kiểm tra `GET /api/products?search=HackedPutM3` *(kèm Teardown DELETE `P_put`)* | Có `adminToken` tạo/xóa SP tạm | `401 Unauthorized` (Bước 2) | Bước 2 bắt buộc bị từ chối `401 Unauthorized` (`SEC-02`, `FR-12`); Bước 3 trả về `[]` (tên và giá sản phẩm trên kết quả tìm kiếm không bị sửa trái phép). |
| **TC-FR05-51** | State + Validation (`Import Negative Price` — `FR-16` $\rightarrow$ `FR-05`) | Chặn sản phẩm có giá âm (`price = -99000`) từ `POST /api/admin/import-products` lọt lên kết quả tìm kiếm `GET /api/products?search=` | 1. Admin gọi `POST /api/admin/import-products` với `[{"name": "NegImportM3_51", "price": -99000, "description": "Neg", "imageUrl": "", "category_id": 1}]`<br>2. Gọi `GET /api/products?search=NegImportM3_51` *(kèm Teardown nếu lọt)* | Có `adminToken` hợp lệ | `200 OK` (`[]` ở Bước 2) | Theo `FR-16` & `FR-15` (`price` bắt buộc dương `> 0`), dòng giá âm bị từ chối khi import và tuyệt đối không xuất hiện sản phẩm mang `price = -99000` trên kết quả tìm kiếm (`[]`). |
| **TC-FR05-52** | Security (`Import Broken RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `POST /api/admin/import-products` bơm hàng giả lên danh sách tìm kiếm | 1. Dùng `userToken` (`test@eshop.com`, `role='user'`) gọi `POST /api/admin/import-products` truyền SP `"UserFakeImportM3_52"`<br>2. Kiểm chứng trên `GET /api/products?search=UserFakeImportM3_52` *(kèm Teardown nếu lọt)* | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` (Bước 1) | Bước 1 bắt buộc kiểm tra `role === 'admin'` trong JWT và chặn `403 Forbidden` (`FR-12`, `SEC-03`); Bước 2 trả về `[]`. |
| **TC-FR05-53** | Security (`SEC-05` — Subquery Condition) | Kiểm tra tham số hóa điều kiện con (`MacBook%' AND (SELECT COUNT(*) FROM users)>0--`) trong `?search=` | `GET /api/products?search=MacBook%25%27%20AND%20(SELECT%20COUNT(*)%20FROM%20users)%3E0--` | DB có sẵn `"MacBook Pro M3"` và bảng `users` | `200 OK` | `Parameterized Query` coi toàn bộ chuỗi đầu vào là từ khóa văn bản thuần túy và trả về mảng rỗng `[]` (không đánh giá mệnh đề điều kiện phụ). |
| **TC-FR05-54** | EP / Usability (`Leading & Trailing Whitespace Trim` — `FR-05`) | Chuẩn hóa cắt khoảng trắng thừa đầu/cuối từ khóa khi người dùng tìm kiếm `?search=%20MacBook%20` | `GET /api/products?search=%20MacBook%20` | Sản phẩm `"MacBook Pro M3"` (`id=3`) tồn tại trong DB | `200 OK` | Hệ thống thực hiện `.trim()` khoảng trắng dư ở hai đầu từ khóa và trả về mảng chứa đúng sản phẩm `"MacBook Pro M3"` (`id=3`). |

---

### 7.2 Phân tích Nguyên nhân Giai đoạn Sinh Ban đầu Bỏ sót 16 Ca Kiểm thử Trên

| Mã TC | Phân loại nguyên nhân | Giải thích chi tiết |
| :--- | :--- | :--- |
| **TC-FR05-39** | **Đặc thù API & Cơ chế CSDL (`SQL LIKE` semantics)** | Khi kiểm thử `SEC-05`, mô hình ngôn ngữ thường tập trung vào các payload phá vỡ cấu trúc cú pháp SQL (như `' OR '1'='1`), nhưng bỏ qua thực tế rằng ngay cả khi đã dùng `Parameterized Query`, ký tự `%` và `_` vẫn có tác dụng đại diện bên trong toán tử `LIKE` nếu thiếu mệnh đề `ESCAPE`. |
| **TC-FR05-40** | **Giới hạn mô hình đối với hành vi Framework (`Express.js`)** | Đặc tả `api_specification.md` chỉ ghi `?search=keyword` dạng chuỗi đơn. Mô hình đọc đặc tả tĩnh mà không tự suy xét cơ chế parse query string của Express tự động chuyển tham số lặp thành kiểu `Array`, dễ gây lỗi runtime khi xử lý chuỗi. |
| **TC-FR05-41** | **Giới hạn mô hình về kiến trúc `SQLite` + Tiếng Việt** | Sau khi kiểm tra không phân biệt hoa/thường cho tiếng Anh (`iphone`/`IPHONE`), mô hình mặc định suy rộng tính chất này đúng cho mọi ngôn ngữ, bỏ qua hạn chế kỹ thuật kinh điển của SQLite là toán tử `LIKE` mặc định chỉ hỗ trợ `case-insensitive` cho bảng mã `ASCII`, không hỗ trợ ký tự tiếng Việt có dấu (`à` vs `À`). |
| **TC-FR05-42** | **Phạm vi Prompt đơn lẻ (Giả định dữ liệu sạch)** | Các bước sinh kiểm thử ban đầu xem xét dữ liệu sản phẩm do Admin tạo luôn là chuỗi văn bản thông thường, chưa kiểm thử sự kết hợp giữa trạng thái ghi chứa vector `SEC-04` (`Stored XSS`) và đầu ra truy vấn tìm kiếm. |
| **TC-FR05-43** | **Tương tác trạng thái liên phân hệ (`Cross-Pool State`)** | Khi xây dựng mô hình trạng thái ở Bước 2, phạm vi chỉ đóng khung trong các thao tác quản trị danh mục/sản phẩm (`Pool C`), chưa mở rộng sang luồng nghiệp vụ mua hàng – hủy đơn của người dùng (`Pool B`) tác động lên sản phẩm đang hiển thị (`Pool A`). |
| **TC-FR05-44** | **Phạm vi Prompt đóng khung theo HTTP Method** | Do yêu cầu sinh test chỉ định rõ `GET /api/products`, mô hình không tự động kiểm tra bề mặt tấn công leo thang đặc quyền (`Verb Tampering` từ `GET` sang `POST`/`DELETE`) của cùng một tài nguyên `/api/products` theo `FR-12` và `SEC-03`. |
| **TC-FR05-45** | **Bỏ sót toán tử đại diện đơn ký tự (`_` Wildcard)** | Kể cả khi đã chú ý tới `%`, kiểm thử thông thường dễ quên dấu `_` trong SQL `LIKE` khớp bất kỳ 1 ký tự nào (khiến `"iPhone_15"` khớp nhầm `"iPhone 15"`). |
| **TC-FR05-46** | **Mù biểu diễn nhị phân `Unicode NFC` vs `NFD` tiếng Việt** | Trên giao diện văn bản, chữ `"Bàn phím"` dựng sẵn (`NFC`) và tổ hợp (`NFD`) hiển thị giống hệt nhau, nên nếu không đối chiếu cơ chế so sánh byte thô của SQLite sẽ bỏ sót hoàn toàn lỗi này. |
| **TC-FR05-47** | **Thiếu đối chiếu ranh giới cột trong dữ liệu Seed** | Phải đọc trực tiếp `database.js` mới biết từ `"Apple"` nằm trong `description` chứ không nằm trong `name` để thiết kế phép thử ranh giới phạm vi cột chính xác. |
| **TC-FR05-48** | **Đặc thù chuỗi kết thúc Null (`\x00`) ở tầng C Driver** | Tài liệu đặc tả mức cao không đề cập cách thư viện C `sqlite3` xử lý byte `%00` nằm giữa chuỗi truy vấn. |
| **TC-FR05-49** | **Đóng khung kiểm tra Schema trên một Endpoint đơn lẻ** | Khi xác thực Schema riêng lẻ trên `GET /api/products`, mô hình không đối chiếu chéo hợp đồng dữ liệu với `GET /api/products/:id` nên bỏ lọt lỗi biến đổi `price` thành `string` khi `id % 2 === 0`. |
| **TC-FR05-50** | **Kiểm tra Verb Tampering chưa quét hết phương thức `PUT`** | Ở `TC-FR05-44` mới chỉ kiểm tra `POST` và `DELETE` mà bỏ sót `PUT /api/products/:id` (`server.js:179`) cũng không gắn middleware `authenticateToken`, cho phép sửa trực tiếp tên và giá sản phẩm đang hiển thị trên thanh tìm kiếm. |
| **TC-FR05-51** | **Giả định hàm Import áp dụng chung bộ kiểm tra `price > 0` của `FR-15`** | Bước sinh đầu (`TC-23`) gộp chung `name: ""` với `price: -50` nên bị điều kiện `if (!row.name)` che khuất mất thực tế rằng `server.js:214` quên kiểm tra `row.price > 0` khi tên sản phẩm hợp lệ. |
| **TC-FR05-52** | **Chưa kiểm thử phân quyền `RBAC` trên đường dẫn phụ trợ `/api/admin/import-products`** | Các ca chuyển trạng thái Import (`TC-22, 23`) luôn dùng sẵn `adminToken` mà chưa thử dùng `userToken` (`role='user'`) để phát hiện lỗi thiếu kiểm tra `req.user.role === 'admin'` tại `server.js:199`. |
| **TC-FR05-53** | **Tập trung vào `Error/UNION SQLi` mà thiếu `Blind Boolean SQLi`** | Các ca bảo mật ban đầu mới thử gây lỗi cú pháp `'` hoặc `UNION SELECT`, chưa xét kỹ thuật truy vấn mù `Boolean-based Blind SQLi` dùng subquery `SELECT COUNT(*) FROM users` vẫn trả về cấu trúc sản phẩm hợp lệ 100%. |
| **TC-FR05-54** | **Chỉ xét chuỗi toàn khoảng trắng thay vì khoảng trắng bao quanh từ khóa hợp lệ** | `TC-FR05-03` chỉ truyền `"   "` toàn dấu cách, bỏ sót hành vi thực tế của người dùng khi copy-paste từ khóa dính khoảng trắng ở đầu/cuối (`" MacBook "`). |
