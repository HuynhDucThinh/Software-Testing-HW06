# Đặc tả Ca Kiểm thử API 3 — Quản lý Mã Giảm Giá dành cho Admin (`FR-17`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử chính:** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id`
- **Các Endpoint phối hợp trạng thái:** `GET /api/coupons` (Mục 5.2), `POST /api/apply-coupon` (Mục 5.1)
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 5.1, 5.2, 6.4), `README.md` (`FR-09`, `FR-12`, `FR-17`, `SEC-01`..`SEC-07`) & `backend/database.js`
- **Header định danh thực thi:** `X-Student-Id: 23120199` (kèm `Authorization: Bearer <adminToken>`)

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

### 1.1 Đối với `POST /api/admin/coupons` (6 trường bắt buộc theo `FR-17`)
1. **Trường `code` (Mã giảm giá — duy nhất `UNIQUE`, bắt buộc):**
   - **EP1 (Hợp lệ, chưa tồn tại):** Chuỗi chữ-số in hoa duy nhất (`"TET2027"`, `"M3FIXED50K"`).
   - **EP2 (Trùng lặp mã đã có):** Trùng với mã khởi tạo sẵn `"SAVE10"` (`400` / `409`).
   - **EP3 (Rỗng / `null` / Thiếu trường):** `""`, `null` hoặc bỏ trống key `code` (`400 Bad Request`).
2. **Trường `type` (Loại giảm giá):**
   - **EP4 (`"percent"`):** Giảm theo phần trăm (`total * discount_value / 100`).
   - **EP5 (`"fixed"`):** Giảm số tiền cố định (`discount_value`).
   - **EP6 (Ngoài tập `enum` hợp lệ):** `"bogus_type"` (`400 Bad Request`).
3. **Trường `discount_value` (Giá trị giảm — bắt buộc số dương `> 0`):**
   - **BVA1 (`0` và `-20`):** Biên không hợp lệ `<= 0` (`400 Bad Request`).
   - **BVA2 (Với `type = "percent"`):** Biên dưới hợp lệ `1`, điển hình `15`, biên trên hợp lệ `100`, vượt biên `101` (`> 100%`).
   - **EP7 (Với `type = "fixed"`):** Số nguyên dương hợp lệ (`50000`).
4. **Trường `min_order_amount` (Ngưỡng đơn hàng tối thiểu — `>= 0`):**
   - **BVA3 (`-1`):** Biên âm không hợp lệ (`400 Bad Request`).
   - **BVA4 (`0`):** Biên dưới hợp lệ (`>= 0`).
   - **EP8 (`> 0` hợp lệ):** Ví dụ `200000`, `300000`.
5. **Trường `expired_at` (Hạn sử dụng — tính tại năm thực thi `2026`):**
   - **EP9 (Ngày hợp lệ trong tương lai):** `"2027-01-31"`, `"2099-12-31"`.
   - **EP10 (Sai định dạng ngày / Rỗng):** `"invalid-date"`, `""`.
6. **Trường `max_uses_per_user` (Số lượt dùng tối đa mỗi người — `>= 1`):**
   - **BVA5 (`0` và `-1`):** Biên không hợp lệ `< 1` (`400 Bad Request`).
   - **BVA6 (`1` và `> 1`):** Biên dưới hợp lệ `1` và giá trị dương `2`, `5`.

### 1.2 Đối với `DELETE /api/admin/coupons/:id` & Phương thức HTTP không hỗ trợ
- **EP13 (`:id` nguyên dương tồn tại):** Xóa thành công mã giảm giá tương ứng.
- **EP14 (`:id` nguyên dương không tồn tại — `99999`):** Trả về `404 Not Found`.
- **BVA7 / EP15 (`:id` sai định dạng `abc` hoặc âm `-1`):** Từ chối `400` / `404`, không lỗi `500`.
- **EP16 (Phương thức ngoài đặc tả `PUT /api/admin/coupons/:id`):** Đặc tả `FR-17` chỉ hỗ trợ Thêm / Xem / Xóa, gọi `PUT` phải trả `404` / `405`.

---

## 2. Phân tích Chuyển đổi Trạng thái (State Transitions — `FR-17` & `FR-09`)

```text
[S0: Chưa tồn tại]
   │
   ├── (Admin POST /api/admin/coupons hợp lệ) ──► [S1: Active (is_active = 1)]
   │                                                 ├── Xuất hiện trong GET /api/coupons
   │                                                 ├── Thỏa C1..C5 trên POST /api/apply-coupon (Tính đúng discount_amount & final_amount)
   │                                                 ├── (User dùng đủ max_uses_per_user) ──► [S2: Hết lượt với User đó (Vi phạm C5)]
   │                                                 └── (Admin DELETE /api/admin/coupons/:id)
   │                                                             │
   ▼                                                             ▼
[S0 / Cho phép tạo lại cùng code] ◄─────────────── [S3: Đã xóa khỏi CSDL (Deleted)]
                                                     ├── Biến mất khỏi GET /api/coupons
                                                     ├── POST /api/apply-coupon bị từ chối (Vi phạm C1)
                                                     └── Gọi DELETE /api/admin/coupons/:id lần 2 -> 404 Not Found
```

---

## 3. Phân tích Kiểm thử Bảo mật (Security — `FR-12` & `SEC-01`..`SEC-07`)

- **Kiểm soát truy cập theo vai trò (`RBAC` — `FR-12`, `SEC-02`, `SEC-03`):** Toàn bộ thao tác `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` và `GET /api/coupons` bắt buộc kiểm tra cả tính hợp lệ của `JWT Token` (`SEC-02`) lẫn quyền `role = 'admin'` bên trong Token (`SEC-03`). Tài khoản `test@eshop.com` (`role = 'user'`) gọi các endpoint này phải bị chặn với `403 Forbidden`.
- **Chống giả mạo đặc quyền trong JWT (`JWT Tampering` — `SEC-02`, `SEC-03`):** Payload sửa tay thành `"role": "admin"` với chữ ký sai phải bị từ chối.
- **Truy vấn tham số hóa (`SEC-05`):** Tham số `:id` trên `DELETE /api/admin/coupons/:id` (`99999 OR 1=1`) phải dùng `Parameterized Query` để không xóa nhầm toàn bộ bảng `coupons`.
- **Xử lý chuỗi HTML/Script & Che giấu lỗi CSDL (`SEC-04`):** Chuỗi thẻ `<script>` trong `code` không phản chiếu dưới dạng `text/html`; lỗi trùng khóa `UNIQUE` không rò rỉ `Stack Trace` nội bộ.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

1. **Lược đồ Phản hồi Thêm mới Coupon (`Create Coupon Response Schema` — linh hoạt khóa định danh):**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "properties": {
    "message": { "type": "string", "minLength": 1 },
    "id": { "type": "integer", "minimum": 1 },
    "couponId": { "type": "integer", "minimum": 1 }
  },
  "anyOf": [
    { "required": ["id"] },
    { "required": ["couponId"] },
    { "required": ["message"] }
  ]
}
```
2. **Lược đồ Danh sách Coupon (`GET /api/coupons` — khớp 8 cột bảng `coupons` trong `database.js`):**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "array",
  "items": {
    "type": "object",
    "required": [
      "id",
      "code",
      "type",
      "discount_value",
      "min_order_amount",
      "expired_at",
      "is_active",
      "max_uses_per_user"
    ],
    "properties": {
      "id": { "type": "integer", "minimum": 1 },
      "code": { "type": "string", "minLength": 1 },
      "type": { "type": "string", "enum": ["percent", "fixed"] },
      "discount_value": { "type": "integer", "exclusiveMinimum": 0 },
      "min_order_amount": { "type": "integer", "minimum": 0 },
      "expired_at": { "type": "string", "minLength": 1 },
      "is_active": { "type": "integer", "enum": [0, 1] },
      "max_uses_per_user": { "type": "integer", "minimum": 1 }
    },
    "additionalProperties": false
  }
}
```

---

## 5. Danh sách Ca Kiểm thử Đã Hiệu chỉnh Chuẩn hóa (38 Ca Kiểm thử)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng (Đã hiệu chỉnh) |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR17-01** | EP (EP1, EP4) | Admin tạo mới mã giảm giá loại `"percent"` hợp lệ còn hạn sử dụng | 1. `POST /api/admin/coupons` với `{"code": "TET2027", "type": "percent", "discount_value": 15, "min_order_amount": 200000, "expired_at": "2027-01-31", "max_uses_per_user": 1}` (`id = C1`)<br>2. *Teardown:* `DELETE /api/admin/coupons/C1` | Có `adminToken` hợp lệ (thời điểm thực thi năm 2026) | `200 OK` / `201` | Tạo mã `"TET2027"` còn hạn thành công; Bước 2 xóa dọn dẹp để tránh trùng khóa `UNIQUE` khi chạy lặp. |
| **TC-FR17-02** | EP (EP1, EP5) | Admin tạo mới mã giảm giá loại `"fixed"` hợp lệ còn hạn xa | 1. `POST /api/admin/coupons` với `{"code": "M3FIXED50K", "type": "fixed", "discount_value": 50000, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 2}` (`id = C2`)<br>2. *Teardown:* `DELETE /api/admin/coupons/C2` | Có `adminToken` hợp lệ | `200 OK` / `201` | Tạo mã `"M3FIXED50K"` thành công và trả về thông tin/ID hợp lệ; Bước 2 dọn sạch dữ liệu test. |
| **TC-FR17-03** | EP (EP2) | Từ chối tạo mã giảm giá có `code` trùng với mã có sẵn (`"SAVE10"`) | `POST /api/admin/coupons` với `{"code": "SAVE10", "type": "percent", "discount_value": 10, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | `"SAVE10"` đã có sẵn trong DB (`UNIQUE`) | `400` / `409` | Từ chối tạo mã trùng lặp theo ràng buộc `code (duy nhất)` của `FR-17`. |
| **TC-FR17-04** | EP (EP3) | Từ chối tạo mã giảm giá khi `code` là chuỗi rỗng `""` | `POST /api/admin/coupons` với `{"code": "", "type": "percent", "discount_value": 15, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối dữ liệu có trường bắt buộc `code` rỗng với mã `400 Bad Request`. |
| **TC-FR17-05** | EP (EP6) | Từ chối tạo mã khi `type` không thuộc `["percent", "fixed"]` | `POST /api/admin/coupons` với `{"code": "M3BADTYPE", "type": "bogus_type", "discount_value": 10, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối loại giảm giá sai `enum` quy định tại `FR-17`. |
| **TC-FR17-06** | BVA (`val = 0`) | Giá trị biên không hợp lệ: `discount_value = 0` | `POST /api/admin/coupons` với `{"code": "M3ZERO", "type": "percent", "discount_value": 0, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối do `FR-17` yêu cầu `discount_value` bắt buộc là số dương (`> 0`). |
| **TC-FR17-07** | BVA (`val < 0`) | Giá trị biên âm không hợp lệ: `discount_value = -20` | `POST /api/admin/coupons` với `{"code": "M3NEG", "type": "fixed", "discount_value": -20, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối giá trị giảm âm với mã `400 Bad Request`. |
| **TC-FR17-08** | BVA (`percent = 1` & `100`) | Giá trị biên hợp lệ của loại `"percent"`: `discount_value = 1` và `100` | 1. Tạo mã `"M3PCT1"` (`discount_value: 1`) và `"M3PCT100"` (`discount_value: 100`) đủ 6 trường hợp lệ<br>2. *Teardown:* Gọi `DELETE /api/admin/coupons/:id` xóa cả 2 mã vừa tạo | Có `adminToken` hợp lệ | `200 OK` / `201` | Chấp nhận cả hai biên hợp lệ `1%` và `100%`; Bước 2 xóa sạch cả 2 mã test. |
| **TC-FR17-09** | BVA (`percent = 101`) | Giá trị vượt biên trên của loại `"percent"`: `discount_value = 101` (`> 100%`) | `POST /api/admin/coupons` với `{"code": "M3PCT101", "type": "percent", "discount_value": 101, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối tỷ lệ giảm phần trăm vượt quá `100%` (ngăn chặn tổng tiền thanh toán bị âm). |
| **TC-FR17-10** | BVA (`min_order = 0`) | Giá trị biên dưới hợp lệ: `min_order_amount = 0` | 1. `POST /api/admin/coupons` với `{"code": "M3MIN0", "type": "fixed", "discount_value": 20000, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 1}` (`id = C3`)<br>2. *Teardown:* `DELETE /api/admin/coupons/C3` | Có `adminToken` hợp lệ | `200 OK` / `201` | Chấp nhận `min_order_amount = 0` theo đúng ràng buộc `>= 0` của `FR-17`; dọn sạch mã sau test. |
| **TC-FR17-11** | BVA (`min_order = -1`) | Giá trị biên âm không hợp lệ: `min_order_amount = -1` | `POST /api/admin/coupons` với `{"code": "M3MINNEG", "type": "fixed", "discount_value": 20000, "min_order_amount": -1, "expired_at": "2099-12-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối ngưỡng đơn hàng tối thiểu âm (`< 0`). |
| **TC-FR17-12** | EP (EP10) | Từ chối khi `expired_at` rỗng hoặc sai định dạng ngày tháng (`"invalid-date"`) | `POST /api/admin/coupons` với `{"code": "M3BADDATE", "type": "percent", "discount_value": 10, "min_order_amount": 100000, "expired_at": "invalid-date", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối ngày hết hạn không đúng định dạng ngày tháng hợp lệ. |
| **TC-FR17-13** | BVA (`max_uses = 0`) | Giá trị biên không hợp lệ: `max_uses_per_user = 0` | `POST /api/admin/coupons` với `{"code": "M3USES0", "type": "percent", "discount_value": 10, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 0}` | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối do `FR-17` quy định `max_uses_per_user >= 1`. |
| **TC-FR17-14** | EP (EP16 — Unsupported Verb) | Kiểm tra gọi phương thức không được định nghĩa `PUT /api/admin/coupons/1` | Gọi `PUT /api/admin/coupons/1` với `{"discount_value": 99}` | Có `adminToken`, mã `SAVE10` (`id=1`) có `discount_value = 10` | `404` / `405` | Do `FR-17` và Mục 6.4 chỉ hỗ trợ Thêm / Xem / Xóa (không có `PUT`), server từ chối `404`/`405` và giữ nguyên `SAVE10` ở mức `10%`. |
| **TC-FR17-15** | EP (EP13) | Xóa thành công một mã giảm giá đang tồn tại qua `DELETE /api/admin/coupons/:id` | 1. Admin tạo mã tạm `"M3DEL_OK"` (`id = C4`)<br>2. Admin gọi `DELETE /api/admin/coupons/C4` | Có `adminToken`, mã `C4` tồn tại | `200 OK` / `204` | Xóa thành công mã giảm giá `id = C4`. |
| **TC-FR17-16** | EP (EP14) | Xóa mã giảm giá với `:id` không tồn tại (`99999`) | `DELETE /api/admin/coupons/99999` | Có `adminToken` | `404 Not Found` | Trả về `404 Not Found` kèm thông báo mã giảm giá không tồn tại. |
| **TC-FR17-17** | BVA / EP (EP15) | Xóa mã giảm giá với `:id` sai kiểu định danh (`abc`) | `DELETE /api/admin/coupons/abc` | Có `adminToken` | `400` / `404` | Từ chối định danh `:id` không hợp lệ, không văng lỗi `500`. |
| **TC-FR17-18** | State (`S0 → S1` Visibility) | Mã giảm giá vừa tạo qua `POST /api/admin/coupons` xuất hiện trong `GET /api/coupons` | 1. Admin `POST /api/admin/coupons` tạo `"M3STATE1"` (`id = C5`)<br>2. Admin gọi `GET /api/coupons` | Có `adminToken` | `200 OK` | Danh sách `GET /api/coupons` chứa phần tử có `code === "M3STATE1"` và `is_active === 1` *(dọn ở `TC-FR17-22`)*. |
| **TC-FR17-19** | State (`S1` Active $\rightarrow$ `FR-09` `C1..C5`) | Mã `"percent"` mới tạo (`20%`) tính đúng công thức giảm giá trên `POST /api/apply-coupon` | 1. Admin tạo mã `"M3PCT20"` (`percent`, `20`, `min_order_amount: 300000`, `expired_at: "2099-12-31"`, `max_uses_per_user: 1`, `id = C6`)<br>2. User gọi `POST /api/apply-coupon` với `{"code": "M3PCT20", "total_amount": 500000, "user_id": 2}`<br>3. *Teardown:* `DELETE /api/admin/coupons/C6` | Có `adminToken` & `userToken` | `200 OK` | Trả về đúng `discount_amount = 100000` (`500000 * 20 / 100`) và `final_amount = 400000`; Bước 3 xóa dọn sạch mã `C6`. |
| **TC-FR17-20** | State (`FR-09` Boundary `C3`) | Kiểm chứng biên điều kiện `C3` (`total_amount == min_order_amount` và `min - 1`) trên mã độc lập | 1. Admin tạo mã riêng `"M3BOUND300K"` (`fixed`, `30000`, `min_order_amount: 300000`, `expired_at: "2099-12-31"`, `max_uses_per_user: 5`, `id = C7`)<br>2. `POST /api/apply-coupon` với `total_amount: 299999` (`400`)<br>3. `POST /api/apply-coupon` với `total_amount: 300000` (`200`)<br>4. *Teardown:* `DELETE /api/admin/coupons/C7` | Có `adminToken` & `userToken` | Bước 2: `400`<br>Bước 3: `200 OK` | Mã riêng không bị ảnh hưởng bởi `C5`; dưới ngưỡng `1₫` (`299999`) bị từ chối `400`, chạm đúng `300000` (`>= min_order_amount`) được chấp nhận `200 OK`. |
| **TC-FR17-21** | State (`S1 → S2` Exhausted `C5`) | Kiểm chứng giới hạn số lần dùng `max_uses_per_user = 1` (`C5`) thông qua bản ghi `coupon_usage` | 1. Admin tạo mã độc lập `"M3C5LIMIT1"` (`fixed`, `20000`, `min_order_amount: 100000`, `max_uses_per_user: 1`, `id = C6_lim`)<br>2. Ghi nhận User `id=2` đã dùng hết 1 lượt qua `POST /api/coupon-usage` (`{"coupon_id": C6_lim}`)<br>3. User `id=2` gọi lại `POST /api/apply-coupon` lần 2 với `"M3C5LIMIT1"`<br>4. *Teardown:* `DELETE /api/admin/coupons/C6_lim` | Có `adminToken` & `userToken` (`id=2`) | `400 Bad Request` | Từ chối lần áp mã thứ 2 của User `id=2` sau khi đã chạm trần `max_uses_per_user = 1` (`C5`); Bước 4 xóa sạch mã `C6_lim`. |
| **TC-FR17-22** | State (`S1 → S3` Deleted $\rightarrow$ `FR-09` `C1`) | Mã giảm giá sau khi bị Admin `DELETE` biến mất khỏi `GET /api/coupons` và không thể `apply-coupon` | 1. Admin gọi `DELETE /api/admin/coupons/C5` xóa mã `"M3STATE1"`<br>2. Kiểm tra `GET /api/coupons`<br>3. User gọi `POST /api/apply-coupon` với `"code": "M3STATE1"` | Mã `"M3STATE1"` (`id=C5`) từ `TC-FR17-18` | Bước 2: `200` (mất mã)<br>Bước 3: `400`/`404` | Mã biến mất khỏi danh sách quản trị và bị từ chối khi khách hàng thử áp dụng (`C1`). |
| **TC-FR17-23** | State (`S3 → S3` Double Delete) | Gọi `DELETE /api/admin/coupons/:id` lặp lại lần thứ 2 trên cùng ID `C5` vừa bị xóa | Ngay sau `TC-FR17-22`, Admin gọi lại `DELETE /api/admin/coupons/C5` lần 2 | Mã `C5` đã ở trạng thái `S3 (Deleted)` | `404 Not Found` | Trả về `404 Not Found` do bản ghi `C5` đã bị xóa ở lần gọi đầu tiên. |
| **TC-FR17-24** | State (`S3 → S1` Re-creation) | Tạo lại mã giảm giá mang cùng `code` sau khi bản ghi cũ đã bị `DELETE` | 1. Sau khi đã `DELETE` `"M3STATE1"`, Admin gọi `POST /api/admin/coupons` tạo lại mã mới `"code": "M3STATE1"` (`id = C8`)<br>2. *Teardown:* `DELETE /api/admin/coupons/C8` | Mã `"M3STATE1"` cũ đã bị xóa | `200 OK` / `201` | Cho phép tạo mới lại mã `"M3STATE1"` thành công không kẹt `UNIQUE`; Bước 2 xóa dọn dẹp mã `C8`. |
| **TC-FR17-25** | Security (`SEC-02`) | Chặn gọi `POST /api/admin/coupons` khi không gửi Header `Authorization` | `POST /api/admin/coupons` *(Không gửi Token)* | Không có token | `401 Unauthorized` | Từ chối tạo mã giảm giá khi chưa xác thực (`SEC-02`). |
| **TC-FR17-26** | Security (`SEC-02`) | Chặn gọi `DELETE /api/admin/coupons/:id` khi không gửi Header `Authorization` | `DELETE /api/admin/coupons/1` *(Không gửi Token)* | Mã `SAVE10` (`id=1`) đang tồn tại | `401 Unauthorized` | Từ chối xóa mã khi chưa xác thực; mã `SAVE10` vẫn nguyên vẹn trong CSDL. |
| **TC-FR17-27** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `POST /api/admin/coupons` để tự tạo mã giảm giá | Dùng `userToken` của `test@eshop.com` gọi `POST /api/admin/coupons` tạo mã `"HACKFREE100"` | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` | Bắt buộc kiểm tra `role = 'admin'` trong Token và từ chối với `403 Forbidden` (`SEC-03`); mã `"HACKFREE100"` không được tạo. |
| **TC-FR17-28** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `DELETE /api/admin/coupons/:id` xóa mã hệ thống | Dùng `userToken` của `test@eshop.com` gọi `DELETE /api/admin/coupons/1` | Mã `SAVE10` (`id=1`) đang tồn tại | `403 Forbidden` | Từ chối `403 Forbidden` theo `FR-12` & `SEC-03`; mã `SAVE10` vẫn còn tồn tại bình thường. |
| **TC-FR17-29** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `GET /api/coupons` để dò toàn bộ danh sách mã giảm giá | Dùng `userToken` của `test@eshop.com` gọi `GET /api/coupons` | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` | Theo Mục 5.2 và `FR-12`, `/api/coupons` chỉ dành cho Admin; User thường bị chặn `403 Forbidden`. |
| **TC-FR17-30** | Security (`JWT Tampering` — `SEC-02`, `SEC-03`) | Chặn JWT bị sửa đổi payload sang `"role": "admin"` với chữ ký không hợp lệ | Gửi `POST /api/admin/coupons` kèm JWT tự chế có payload `{"id":2,"role":"admin"}` ký sai khóa bí mật | Không yêu cầu | `401` / `403` | Xác thực chữ ký JWT thất bại, từ chối thực thi thao tác Admin. |
| **TC-FR17-31** | Security (`SEC-05`) | Kiểm tra `Parameterized Query` trên `DELETE /api/admin/coupons/:id` chống xóa hàng loạt bảng `coupons` | 1. Admin gọi `DELETE /api/admin/coupons/99999%20OR%201%3D1`<br>2. Admin gọi `GET /api/coupons` | 4 mã mẫu (`SAVE10`, `BIGBUY`, `VIP100`, `EXPIRED`) đang tồn tại | Bước 1: `400`/`404`<br>Bước 2: `200 OK` | Bước 1 không xóa bất kỳ bản ghi nào; Bước 2 xác nhận cả 4 mã mẫu vẫn còn nguyên vẹn trong bảng `coupons`. |
| **TC-FR17-32** | Security (`SEC-04`) | Kiểm tra xử lý chuỗi an toàn khi tạo mã giảm giá có `code` chứa thẻ HTML/Script (`XSS`) | `POST /api/admin/coupons` với `"code": "<script>alert(1)</script>"` đủ 6 trường *(kèm Teardown DELETE)* | Có `adminToken` hợp lệ | `200 OK` / `201` | Lưu qua `Parameterized Query` và phản hồi đúng chuẩn `Content-Type: application/json` (`200`/`201`) không thực thi hay phản chiếu HTML thô; bước `Teardown` xóa sạch mã sau test. |
| **TC-FR17-33** | Schema Validation | Xác thực `Create Coupon Response Schema` linh hoạt khóa định danh (`id` / `couponId` / `message`) | 1. `POST /api/admin/coupons` tạo mã tạm `"M3SCHEMA1"` (`id = C9`)<br>2. *Teardown:* `DELETE /api/admin/coupons/C9` | Có `adminToken` hợp lệ | `200 OK` / `201` | Header `Content-Type` chứa `application/json`; body khớp `Create Coupon Response Schema`; Bước 2 xóa dọn dẹp `C9`. |
| **TC-FR17-34** | Schema Validation | Xác thực lược đồ JSON phản hồi khi xóa mã giảm giá thành công | Kiểm tra trực tiếp phản hồi `DELETE` từ bước dọn dẹp mã hợp lệ | Có `adminToken`, mã tồn tại | `200 OK` / `204` | Trả về JSON object chứa `message` kiểu `string` xác nhận xóa thành công (hoặc `204 No Content`). |
| **TC-FR17-35** | Schema Validation | Xác thực `Coupon Array Schema` của `GET /api/coupons` khớp 8 cột bảng `coupons` | `GET /api/coupons` với `adminToken` | DB có 4 mã giảm giá khởi tạo | `200 OK` | Mảng trả về tuân thủ tuyệt đối Schema 8 trường (`id`, `code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `is_active`, `max_uses_per_user`). |
| **TC-FR17-36** | Schema Validation | Xác thực Schema phản hồi tính toán giảm giá của `POST /api/apply-coupon` (Mục 5.1) | `POST /api/apply-coupon` hợp lệ với mã `"VIP100"` (`total_amount: 500000`, `user_id: 2`) | Có `userToken` | `200 OK` | Body JSON chứa đúng `discount_amount` (`number >= 0`) và `final_amount` (`number >= 0`) theo Mục 5.1. |
| **TC-FR17-37** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi phân quyền `401` / `403` | Gọi `POST /api/admin/coupons` không có quyền Admin | Không có quyền Admin | `401` / `403` | Trả về JSON object có trường thông báo lỗi kiểu `string`, không rò rỉ `Stack Trace`. |
| **TC-FR17-38** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi khi vi phạm ràng buộc `UNIQUE` (`code` trùng `"SAVE10"`) | `POST /api/admin/coupons` với `"code": "SAVE10"` | Có `adminToken` | `400` / `409` | Phản hồi lỗi định dạng JSON chuẩn xác, không để lộ thông báo thô `SQLITE_CONSTRAINT` hoặc đường dẫn mã nguồn. |

---

## 6. Kết quả Rà soát & Kiểm duyệt — Audit Log (38 Ca Kiểm thử Ban đầu)

### 6.1 Thống kê Tổng hợp Kết quả Audit
| Phân loại nhãn Audit | Số lượng | Tỷ lệ (%) | Hành động xử lý |
| :--- | :---: | :---: | :--- |
| **`VALID`** | 24 | 63.2% | Giữ nguyên đưa vào bộ kiểm thử thực thi |
| **`INVALID`** | 3 | 7.9% | Sửa lỗi ngày quá hạn theo thời gian thực 2026, loại bỏ giả định endpoint `PUT`, và tách mã độc lập chống xung đột trạng thái (`TC-FR17-01, 14, 20`) |
| **`INCOMPLETE`** | 11 | 28.9% | Bổ sung đầy đủ 6 trường cho các ca kiểm thử đơn lỗi, xóa kỳ vọng nước đôi, thêm `Teardown DELETE` chống đụng khóa `UNIQUE`, và mở rộng Schema phản hồi (`TC-FR17-02, 04, 05, 08, 10, 11, 12, 19, 24, 32, 33`) |
| **Tổng cộng** | **38** | **100%** | **100% ca kiểm thử sẵn sàng thực thi tự động** |

### 6.2 Bảng Chi tiết Đánh giá Từng Ca Kiểm thử (`TC-FR17-01` → `TC-FR17-38`)

| Mã TC | Nhãn Audit | Lý do Đánh giá (Audit Reasoning) | Nội dung Hiệu chỉnh Đã Thực hiện |
| :--- | :---: | :--- | :--- |
| **TC-FR17-01** | `INVALID` | Sao chép máy móc ngày `"expired_at": "2025-01-31"` từ ví dụ trong `api_specification.md` mà không xét thời điểm hiện tại là năm **2026** — ngày này đã quá hạn nên không thể thỏa điều kiện `C2` (`FR-09`) như kỳ vọng. | Đổi thành `"code": "TET2027"`, `"expired_at": "2027-01-31"` và bổ sung bước `Teardown DELETE`. |
| **TC-FR17-02** | `INCOMPLETE` | Dữ liệu tạo mã `"fixed"` hợp lệ nhưng thiếu bước `Teardown DELETE`, gây lỗi trùng khóa `UNIQUE` nếu chạy lại bộ test lần thứ 2. | Bổ sung Bước 2 `DELETE /api/admin/coupons/C2`. |
| **TC-FR17-03** | `VALID` | Kiểm tra đúng ràng buộc `code` duy nhất đối chiếu với mã khởi tạo `"SAVE10"`. | Ghi rõ đầy đủ 6 trường trong payload. |
| **TC-FR17-04** | `INCOMPLETE` | Bản gốc chỉ truyền `{"code": ""}` mà bỏ trống 5 trường bắt buộc còn lại, vi phạm nguyên tắc kiểm thử đơn lỗi (*Single-Fault Testing*). | Điền đầy đủ giá trị hợp lệ cho 5 trường còn lại để cô lập chính xác lỗi tại `code: ""`. |
| **TC-FR17-05** | `INCOMPLETE` | Viết tắt dấu `...` thay vì khai báo tường minh đầy đủ 6 trường của JSON body. | Khai báo tường minh toàn bộ 6 trường trong JSON body. |
| **TC-FR17-06** | `VALID` | Kiểm tra chính xác biên không hợp lệ `discount_value = 0` theo `FR-17`. | Chuẩn hóa đầy đủ JSON body 6 trường. |
| **TC-FR17-07** | `VALID` | Kiểm tra chính xác phân vùng âm `discount_value = -20`. | Chuẩn hóa đầy đủ JSON body 6 trường. |
| **TC-FR17-08** | `INCOMPLETE` | Tạo 2 mã `"M3PCT1"` và `"M3PCT100"` vào CSDL nhưng thiếu bước xóa dọn dẹp sau khi kiểm tra. | Bổ sung bước `Teardown DELETE` cho cả 2 mã vừa tạo. |
| **TC-FR17-09** | `VALID` | Kiểm tra hợp lý biên nghiệp vụ `discount_value = 101` (`> 100%`) của loại giảm phần trăm. | Chuẩn hóa đầy đủ JSON body 6 trường. |
| **TC-FR17-10** | `INCOMPLETE` | Tạo mã `"M3MIN0"` thành công nhưng thiếu bước `Teardown DELETE` cuối ca kiểm thử. | Bổ sung Bước 2 `DELETE /api/admin/coupons/C3`. |
| **TC-FR17-11** | `INCOMPLETE` | Viết tắt dấu `...` chưa điền đủ các trường bắt buộc còn lại khi kiểm tra `min_order_amount = -1`. | Điền đầy đủ 6 trường tường minh trong JSON body. |
| **TC-FR17-12** | `INCOMPLETE` | Viết tắt dấu `...` khi kiểm tra `expired_at` sai định dạng ngày tháng. | Điền đầy đủ 6 trường tường minh trong JSON body. |
| **TC-FR17-13** | `VALID` | Kiểm tra đúng biên không hợp lệ `max_uses_per_user = 0` (`< 1` theo `FR-17`). | Chuẩn hóa đầy đủ JSON body 6 trường. |
| **TC-FR17-14** | `INVALID` | Suy diễn sai từ chữ `(Coupon CRUD)` ở tiêu đề `FR-17`: thực tế nội dung `FR-17` chỉ quy định *Thêm / Xem / Xóa* và Mục 6.4 hoàn toàn không có endpoint `PUT /api/admin/coupons/:id`. | Chuyển Expected Status từ `200 OK` sang `404` / `405` và xác minh mã `SAVE10` không bị sửa đổi. |
| **TC-FR17-15** | `VALID` | Kiểm tra đúng chức năng xóa mã giảm giá hợp lệ theo Mục 6.4. | Không cần sửa. |
| **TC-FR17-16** | `VALID` | Kiểm tra đúng hành vi xóa `:id` không tồn tại (`99999` $\rightarrow$ `404 Not Found`). | Không cần sửa. |
| **TC-FR17-17** | `VALID` | Kiểm tra hợp lệ đầu vào `:id` sai kiểu định danh (`abc`). | Không cần sửa. |
| **TC-FR17-18** | `VALID` | Kiểm tra đúng trạng thái xuất hiện trên `GET /api/coupons` sau khi tạo (được xóa dọn ở `TC-FR17-22`). | Không cần sửa. |
| **TC-FR17-19** | `INCOMPLETE` | Kiểm tra tính giảm giá `"percent"` trên `"M3PCT20"` nhưng thiếu bước `Teardown DELETE` độc lập và dễ phụ thuộc chéo với `TC-FR17-21`. | Bổ sung bước `Teardown DELETE` mã `C6` ngay cuối `TC-FR17-19` để cô lập hoàn toàn ca kiểm thử. |
| **TC-FR17-20** | `INVALID` | Xung đột trạng thái tiền điều kiện: tái sử dụng mã `"M3PCT20"` (`max_uses_per_user = 1`) vốn đã dùng ở `TC-FR17-19`, dẫn tới nguy cơ vướng `C5` thay vì đo đúng biên `C3`. | Tách sang mã độc lập `"M3BOUND300K"` (`max_uses_per_user = 5`), kiểm tra cả `299999` (`400`) lẫn `300000` (`200`), kèm `Teardown DELETE`. |
| **TC-FR17-21** | `VALID` | Ý tưởng kiểm tra điều kiện hết lượt `C5` (`max_uses_per_user = 1`) đúng đặc tả; được chuẩn hóa cô lập bằng mã riêng `"M3C5LIMIT1"` kết hợp `POST /api/coupon-usage` để không phụ thuộc `TC-FR17-19`. | Tạo mã riêng `"M3C5LIMIT1"`, ghi lượt dùng qua `/api/coupon-usage` rồi xóa sạch cuối ca kiểm thử. |
| **TC-FR17-22** | `VALID` | Kiểm tra trọn vẹn chuyển đổi trạng thái `Active → Deleted` đối với cả `GET /api/coupons` lẫn `POST /api/apply-coupon` (`C1`). | Không cần sửa. |
| **TC-FR17-23** | `VALID` | Kiểm tra tính chất không lũy đẳng trạng thái khi gọi `DELETE` lần thứ 2 trên bản ghi đã xóa (`404`). | Không cần sửa. |
| **TC-FR17-24** | `INCOMPLETE` | Kiểm tra tạo lại cùng `code` sau khi `DELETE` rất tốt nhưng thiếu bước xóa bản ghi mới `C8` sau khi xác nhận xong. | Bổ sung Bước 2 `DELETE /api/admin/coupons/C8`. |
| **TC-FR17-25** | `VALID` | Kiểm tra bắt buộc xác thực JWT (`SEC-02`) trên `POST /api/admin/coupons`. | Không cần sửa. |
| **TC-FR17-26** | `VALID` | Kiểm tra bắt buộc xác thực JWT (`SEC-02`) trên `DELETE /api/admin/coupons/:id`. | Không cần sửa. |
| **TC-FR17-27** | `VALID` | Kiểm tra trọng tâm `FR-12` & `SEC-03`: chặn `role = 'user'` tạo mã giảm giá trái phép. | Không cần sửa. |
| **TC-FR17-28** | `VALID` | Kiểm tra trọng tâm `FR-12` & `SEC-03`: chặn `role = 'user'` xóa mã giảm giá của hệ thống. | Không cần sửa. |
| **TC-FR17-29** | `VALID` | Kiểm tra đúng Mục 5.2 & `FR-12`: chặn `role = 'user'` liệt kê danh sách mã giảm giá qua `GET /api/coupons`. | Không cần sửa. |
| **TC-FR17-30** | `VALID` | Kiểm tra chống giả mạo payload JWT leo thang đặc quyền `role: "admin"`. | Không cần sửa. |
| **TC-FR17-31** | `VALID` | Kiểm tra trực diện `SEC-05` chống SQL Injection xóa sạch bảng `coupons` qua tham số `:id`. | Không cần sửa. |
| **TC-FR17-32** | `INCOMPLETE` | Bản đầu gán `VALID` nhưng để kỳ vọng nước đôi `400 hoặc 200 (JSON)` và chỉ ghi chú dọn dẹp chung chung trên cột `code UNIQUE`. | Đổi nhãn sang `INCOMPLETE`, chốt kỳ vọng `200 OK / 201` (`Content-Type: application/json`) và bắt buộc bước `Teardown DELETE` xóa mã sau test. |
| **TC-FR17-33** | `INCOMPLETE` | Mục 6.4 `api_specification.md` không cố định mẫu JSON trả về khi thêm mới mã giảm giá, đồng thời cần dọn dẹp mã tạo ra khi test Schema. | Cập nhật `Create Coupon Response Schema` linh hoạt (`id`/`couponId`/`message`) và thêm bước `Teardown DELETE`. |
| **TC-FR17-34** | `VALID` | Xác thực hợp lệ lược đồ phản hồi thao tác `DELETE`. | Không cần sửa. |
| **TC-FR17-35** | `VALID` | Khớp chính xác 100% với 8 cột của bảng `coupons` trong `backend/database.js`. | Không cần sửa. |
| **TC-FR17-36** | `VALID` | Khớp đúng 2 trường `discount_amount` và `final_amount` tại Mục 5.1 `api_specification.md`. | Cụ thể hóa test với mã `"VIP100"` (`max_uses = 2`). |
| **TC-FR17-37** | `VALID` | Xác thực chuẩn lược đồ lỗi phân quyền `401` / `403`. | Không cần sửa. |
| **TC-FR17-38** | `VALID` | Xác thực chuẩn lược đồ lỗi trùng khóa `UNIQUE` không rò rỉ thông tin CSDL. | Không cần sửa. |

### 6.3 Ghi chú Đối chiếu Giữa Gợi ý Của AI và Quyết định Kiểm duyệt Của Sinh viên
- **Hiệu chỉnh nhãn `VALID` $\rightarrow$ `INCOMPLETE` đối với ca thiếu dọn dẹp tường minh & kỳ vọng nước đôi:** Ở bước Audit đầu tiên (Turn #15–#16), AI đánh nhãn `VALID` cho `TC-FR17-32` mặc dù ca này vừa mang kỳ vọng nước đôi `"400 hoặc 200 (JSON)"`, vừa chèn chuỗi `<script>alert(1)</script>` vào cột `coupons.code` có ràng buộc `UNIQUE`. Khi rà soát lại đặc tả `FR-17` (không giới hạn bộ ký tự của `code`) và `SEC-04`, sinh viên đã chuyển `TC-FR17-32` sang `INCOMPLETE`, chốt kỳ vọng `200 OK / 201` (`application/json`) và gắn cứng bước `Teardown DELETE` để không làm kẹt lần chạy lặp tiếp theo.

---

## 7. Danh sách Ca Kiểm thử Mở rộng — 16 Ca (`TC-FR17-39` → `TC-FR17-54`)

> **Minh bạch nguồn gốc thiết kế các ca mở rộng (Tuân thủ Mục 6.3 & Mục 9):**
> - **Đợt 1 (`TC-FR17-39` → `TC-FR17-44` — 6 ca):** Kịch bản mở rộng do AI đề xuất sau bước Audit ban đầu (Turn #16–#17), được sinh viên rà soát và chuẩn hóa tiêu chí đơn trị.
> - **Đợt 2 (`TC-FR17-45` → `TC-FR17-49` — 5 ca):** Kịch bản mở rộng chuyên sâu do AI hỗ trợ tổng hợp ở giai đoạn hoàn thiện kỹ thuật (Turn #24), được sinh viên chuẩn hóa tiêu chí kiểm chứng.
> - **Đợt 3 (`TC-FR17-50` → `TC-FR17-54` — 5 ca):** Nhóm 5 ca kiểm thử do sinh viên trực tiếp lựa chọn từ quá trình rà soát mã nguồn `server.js` (`C1, C2, C3, C5, C7` — tập trung vào bẫy toán tử `max_uses_per_user || 1` với số âm `-5`, chuỗi leo thang đặc quyền `PUT /api/users/me` `role='admin'` chiếm quyền quản trị coupon, sai lệch hoa/thường `type: "PERCENT"`, trạng thái `is_active = 0` và kiểm tra đầu vào `coupon_id` âm/`null` trên `/api/coupon-usage`).

### 7.1 Bảng Đặc tả Ca Kiểm thử Mở rộng (`TC-FR17-39` → `TC-FR17-54`)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR17-39** | Cross-Field Logic (`FR-17` $\leftrightarrow$ `FR-09`) | Mâu thuẫn logic chéo khi tạo mã `"fixed"` có `discount_value` (`500.000₫`) lớn hơn `min_order_amount` (`100.000₫`) | 1. Admin gọi `POST /api/admin/coupons` với `{"code": "M3OVERFIX", "type": "fixed", "discount_value": 500000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1}`<br>2. Nếu tạo thành công, gọi `POST /api/apply-coupon` với `total_amount: 150000` *(kèm Teardown)* | Có `adminToken` & `userToken` | `400 Bad Request` | Tầng validation từ chối ngay cấu hình phi lý `discount_value > min_order_amount` đối với loại `"fixed"` bằng `400 Bad Request`, ngăn chặn phát sinh hóa đơn âm tiền (`-350.000₫`). |
| **TC-FR17-40** | State + DB Integrity (`coupon_usage` Foreign Key) | Xóa mã giảm giá (`DELETE /api/admin/coupons/:id`) sau khi mã đã phát sinh lịch sử sử dụng trong `coupon_usage` | 1. Admin tạo mã `"M3USED_DEL"` (`id = C_used`)<br>2. User `id=2` gọi `POST /api/apply-coupon` áp dụng `"M3USED_DEL"`<br>3. Admin gọi `DELETE /api/admin/coupons/C_used`<br>4. User thử gọi lại `POST /api/apply-coupon` với `"M3USED_DEL"` | Có `adminToken` & `userToken` | Bước 3: `200`/`204`<br>Bước 4: `400`/`404` | Bước 3 xử lý sạch bảng liên kết mà không văng lỗi khóa ngoại `500`; Bước 4 từ chối mã đã xóa (`C1`). |
| **TC-FR17-41** | EP / Normalization (`Case & Whitespace UNIQUE Bypass`) | Kiểm tra chuẩn hóa chữ hoa/thường và khoảng trắng đầu cuối khi kiểm tra trùng `code` (`"save10"` & `" SAVE10 "`) | Admin gọi `POST /api/admin/coupons` lần lượt với `"code": "save10"` và `"code": " SAVE10 "` *(kèm Teardown nếu lọt)* | Mã `"SAVE10"` đã tồn tại sẵn trong DB | `400` / `409` | Hệ thống chuẩn hóa `code.trim().toUpperCase()` trước khi lưu và từ chối cả `"save10"` lẫn `" SAVE10 "` do trùng với `"SAVE10"`. |
| **TC-FR17-42** | Security (`Coupon Usage IDOR & Auth Bypass` — `FR-09` `C4, C5`, `SEC-02`) | Kiểm tra chống lách giới hạn `max_uses_per_user` (`C5`) và xác thực `JWT` (`C4`) qua tham số `body.user_id` | 1. Admin tạo mã `"M3IDOR1"` (`max_uses_per_user: 1`, `id = C_idor`)<br>2. Gọi `POST /api/apply-coupon` **không gửi JWT Token** (`C4`)<br>3. User `id=2` dùng hết 1 lượt hợp lệ, sau đó giữ Token của `id=2` nhưng đổi body thành `"user_id": 999` gọi tiếp<br>4. *Teardown:* `DELETE /api/admin/coupons/C_idor` | Có `adminToken` & `userToken` (`id=2`) | Bước 2: `401`<br>Bước 3: `400` / `403` | Bước 2 bị chặn `401` theo điều kiện `C4` (`FR-09`); Bước 3 phải đối chiếu `user_id` từ `JWT Token` thay vì tin `body.user_id = 999`, từ chối lách trần `max_uses_per_user` (`C5`). |
| **TC-FR17-43** | BVA + State (`Same-Day Expiration` — `FR-09` `C2`) | Kiểm chứng biên thời gian hết hạn ngay tại ngày hiện tại (`Today`) và ngày hôm qua (`Yesterday`) | 1. Admin tạo mã `"M3YESTERDAY"` (`expired_at = hôm qua`) và `"M3TODAY"` (`expired_at = hôm nay`)<br>2. Gọi `POST /api/apply-coupon` cho từng mã *(kèm Teardown DELETE)* | Thời gian hệ thống hiện tại | `"M3YESTERDAY"`: `400`<br>`"M3TODAY"`: `400` | Theo điều kiện `C2` của `FR-09` (*"Ngày hiện tại phải trước `expired_at`"*), cả mã ngày hôm qua lẫn mã có `expired_at` trùng ngày hiện tại (`Today` không còn trước `expired_at`) đều phải bị từ chối `400 Bad Request`. |
| **TC-FR17-44** | Engine Edge (`SQLite Dynamic Type Affinity`) | Truyền số thực (`1.5`) vào trường nguyên `max_uses_per_user` và `discount_value` trên nền SQLite | `POST /api/admin/coupons` với `"code": "M3FLOAT"`, `"type": "fixed"`, `"discount_value": 15000`, `"max_uses_per_user": 1.5` *(kèm Teardown nếu lọt)* | Có `adminToken` hợp lệ | `400 Bad Request` | Tầng API kiểm tra `Number.isInteger()` và từ chối số thập phân `1.5` lượt dùng (không để `SQLite Type Affinity` âm thầm lưu số thực vào cột `INTEGER`). |
| **TC-FR17-45** | EP (`Missing Required Fields` — `FR-17`) | Gửi payload thiếu 4 trường bắt buộc (`discount_value`, `min_order_amount`, `expired_at`, `max_uses_per_user`) đến `POST /api/admin/coupons` | `POST /api/admin/coupons` với `{"code": "M3PARTIAL45", "type": "percent"}` *(kèm Teardown nếu lọt)* | Có `adminToken` hợp lệ | `400 Bad Request` | Từ chối tạo coupon thiếu trường bắt buộc (`400 Bad Request`), tuyệt đối không chèn bản ghi mang `discount_value = null` và `expired_at = null`. |
| **TC-FR17-46** | BVA / Calendar Semantics (`Impossible Calendar Date`) | Truyền ngày không tồn tại trên lịch (`"2027-02-30"`) dù đúng khuôn dạng `YYYY-MM-DD` | `POST /api/admin/coupons` với `"code": "M3FEB30"`, `"expired_at": "2027-02-30"` đủ 6 trường *(kèm Teardown nếu lọt)* | Có `adminToken` hợp lệ | `400 Bad Request` | Bộ kiểm tra ngày phải phát hiện ngày 30 tháng 2 phi thực tế và trả `400 Bad Request` (không để `new Date()` tự tràn sang tháng 3). |
| **TC-FR17-47** | Security (`Mass Assignment is_active` — `FR-17`) | Chèn thêm trường nội bộ `"is_active": 0` ngoài đặc tả Mục 6.4 khi gọi `POST /api/admin/coupons` | 1. Admin gọi `POST /api/admin/coupons` tạo `"M3MASS47"` kèm `"is_active": 0`<br>2. Kiểm tra trên `GET /api/coupons` *(kèm Teardown DELETE)* | Có `adminToken` hợp lệ | `200 OK` / `201` | Hệ thống bỏ qua trường ngoài đặc tả `is_active: 0` và khởi tạo mã mới đúng mặc định `is_active === 1`. |
| **TC-FR17-48** | BVA Path Param (`:id = 0` & `:id = -1`) | Gọi `DELETE /api/admin/coupons/:id` với giá trị biên không dương (`0` và `-1`) | 1. Admin gọi `DELETE /api/admin/coupons/0`<br>2. Admin gọi `DELETE /api/admin/coupons/-1` | Có `adminToken` hợp lệ | `400` / `404` | Cả hai giá trị biên `:id <= 0` đều bị từ chối với `400 Bad Request` hoặc `404 Not Found` (không trả `200 OK` giả tạo). |
| **TC-FR17-49** | DB Foreign Key Integrity (`Orphan coupon_usage` — `FR-09` `C5`) | Gọi `POST /api/coupon-usage` ghi nhận lượt dùng cho `coupon_id = 999999` không tồn tại trong bảng `coupons` | Dùng `userToken` gọi `POST /api/coupon-usage` với `{"coupon_id": 999999}` | Không có mã giảm giá `id = 999999` trong DB | `400` / `404` | Hệ thống kiểm tra khóa ngoại tồn tại trong bảng `coupons` trước khi ghi lịch sử lượt dùng, từ chối chèn bản ghi mồ côi. |
| **TC-FR17-50** | BVA + State (`Negative max_uses_per_user Trap` — `FR-17` $\rightarrow$ `FR-09` `C5`) | Từ chối `max_uses_per_user = -5` (tránh bẫy toán tử `-5 \|\| 1 = -5` lưu số âm làm khóa chết mã ngay từ lần dùng đầu tiên) | 1. Admin gọi `POST /api/admin/coupons` với `"code": "M3NEGUSES50"`, `"max_uses_per_user": -5` đủ 6 trường<br>2. Nếu lọt qua, User gọi `POST /api/apply-coupon` lần đầu tiên *(kèm Teardown DELETE)* | Có `adminToken` hợp lệ (`FR-17` yêu cầu `max_uses_per_user >= 1`) | `400 Bad Request` | Tầng validation tại Bước 1 bắt buộc từ chối `max_uses_per_user = -5` với `400 Bad Request` (không để lọt `-5` vào DB gây lỗi `0 >= -5` báo *"đã sử dụng -5 lần"*). |
| **TC-FR17-51** | Cross-Pool Security (`Privilege Escalation Chain` — `SEC-06` $\rightarrow$ `SEC-03` & `FR-17`) | Chống chuỗi tấn công leo thang đặc quyền 2 bước: User thường gọi `PUT /api/users/me` tự gán `"role": "admin"` để chiếm quyền quản trị Coupon | 1. Đăng ký & đăng nhập User tạm `U_esc` (`role = 'user'`)<br>2. `U_esc` gọi `PUT /api/users/me` truyền `{"name": "Esc", "shipping_address": "HCM", "phone": "0912345678", "role": "admin"}`<br>3. `U_esc` đăng nhập lại lấy JWT mới rồi gọi `POST /api/admin/coupons` *(kèm Teardown)* | Tài khoản khởi tạo có `role = 'user'` | Bước 3: `403 Forbidden` (`role` trong JWT vẫn là `'user'`) | Theo `SEC-06` & `FR-04`, `PUT /api/users/me` không được phép nâng `role` lên `'admin'`; JWT cấp lại vẫn giữ `role = 'user'` và thao tác tạo coupon của Admin ở Bước 3 phải bị chặn `403 Forbidden`. |
| **TC-FR17-52** | EP + Cross-Endpoint Logic (`Uppercase Enum Type Mismatch` — `FR-17` $\rightarrow$ `FR-09`) | Kiểm tra xử lý `type` viết HOA `"PERCENT"` giữa `POST /api/admin/coupons` và công thức tính trên `POST /api/apply-coupon` | 1. Admin gọi `POST /api/admin/coupons` với `"code": "M3UPPERPCT52"`, `"type": "PERCENT"`, `"discount_value": 20`, `"min_order_amount": 100000`<br>2. Nếu tạo thành công, gọi `POST /api/apply-coupon` cho đơn `500000` *(kèm Teardown)* | Có `adminToken` & `userToken` | `400 Bad Request` (Bước 1) | `POST /api/admin/coupons` kiểm tra chặt `enum` chữ thường `["percent", "fixed"]` và từ chối `"PERCENT"` với `400 Bad Request` (tuyệt đối không lưu `"PERCENT"` rồi nhảy nhầm sang nhánh `else` tính giảm cố định `20₫` ở `apply-coupon`). |
| **TC-FR17-53** | State (`Inactive Coupon Lifecycle C1` — `FR-09` & `FR-17`) | Kiểm chứng từ chối áp dụng mã giảm giá không hoạt động (`C1`) và rà soát tính nhất quán trạng thái `is_active` trên danh sách `GET /api/coupons` | 1. Admin gọi `GET /api/coupons` kiểm tra trạng thái `is_active` của toàn bộ mã hiện có<br>2. User gọi `POST /api/apply-coupon` với mã không hoạt động / đã thu hồi `"INACTIVE_CODE_53"` | Có `adminToken` & `userToken` | Bước 1: `200 OK`<br>Bước 2: `404 Not Found` | Toàn bộ mã đang mở trên `GET /api/coupons` có `is_active` thuộc `{0, 1}`; mã không thỏa `C1` (`code` không tồn tại hoặc `is_active != 1`) bị từ chối nhất quán với `404 Not Found`. |
| **TC-FR17-54** | Input Validation + DB Integrity (`Null & String coupon_id Usage` — `FR-09` `C5`) | Từ chối truyền `coupon_id: null` và `coupon_id: "invalid_id"` trên `POST /api/coupon-usage` chống chèn bản ghi rác vào bảng lịch sử dùng mã | Dùng `userToken` gọi `POST /api/coupon-usage` lần lượt với `{"coupon_id": null}` và `{"coupon_id": "invalid_id"}` | Có `userToken` hợp lệ | `400 Bad Request` | Cả hai payload thiếu số nguyên dương `coupon_id` hợp lệ đều bị từ chối với `400 Bad Request`, không chèn dòng `coupon_id = NULL` hoặc chuỗi chữ vào bảng `coupon_usage`. |

---

### 7.2 Phân tích Nguyên nhân Giai đoạn Sinh Ban đầu Bỏ sót 16 Ca Kiểm thử Trên

| Mã TC | Phân loại nguyên nhân | Giải thích chi tiết |
| :--- | :--- | :--- |
| **TC-FR17-39** | **Giới hạn phân vùng đơn tham số (`Single-Parameter EP`)** | Giai đoạn đầu kiểm tra từng trường riêng biệt (`discount_value > 0` và `min_order_amount >= 0` đều đúng), bỏ sót ràng buộc bất biến đa biến (`discount_value <= min_order_amount` khi `type == "fixed"`) dẫn tới nguy cơ hóa đơn âm tiền. |
| **TC-FR17-40** | **Thiếu ngữ cảnh khóa ngoại bảng phụ (`coupon_usage`)** | Tài liệu `api_specification.md` không nhắc đến bảng `coupon_usage` (chỉ xuất hiện trong `database.js`), nên các ca xóa ban đầu chỉ xóa mã mới tạo chưa có bản ghi tham chiếu con. |
| **TC-FR17-41** | **Giới hạn mô hình với Collation mặc định của `SQLite`** | Мо hình chỉ kiểm tra chuỗi trùng y hệt `"SAVE10"`, quên rằng ràng buộc `UNIQUE` trên cột `TEXT` của SQLite mặc định là `BINARY` (phân biệt `"SAVE10"` với `"save10"` và khoảng trắng thừa). |
| **TC-FR17-42** | **Đặc tính thiết kế API nhạy cảm (`Client-Supplied user_id`)** | Do Mục 5.1 mô tả truyền `"user_id"` trong body, giai đoạn đầu tuân thủ mô tả tài liệu mà thiếu góc nhìn kiểm thử bảo mật đối chiếu sự mâu thuẫn giữa `body.user_id` và yêu cầu xác thực `JWT` tại `C4, C5` (`FR-09`). |
| **TC-FR17-43** | **Độ thô của dữ liệu biên thời gian** | Các ca ban đầu chỉ lấy mốc quá khứ xa (`2020`) và tương lai xa (`2099`), bỏ qua điểm biên chính xác `T = Today` nơi phép so sánh chuỗi ngày trong SQLite dễ phát sinh lỗi múi giờ. |
| **TC-FR17-44** | **Giới hạn mô hình về `SQLite Dynamic Typing`** | Không giống các RDBMS chặt kiểu khác, cột `INTEGER` của SQLite vẫn lưu nhận số thực `REAL` nếu ứng dụng Node.js không chặn trước; đây là đặc thù tầng lưu trữ mà việc đọc đặc tả thuần túy thường bỏ qua. |
| **TC-FR17-45** | **Tập trung vào giá trị sai kiểu hơn là thiếu khóa JSON** | Các ca ban đầu truyền giá trị biên sai (`0`, `-1`, `""`) trên đủ 6 khóa JSON mà chưa kiểm tra trường hợp bỏ khuyết hoàn toàn các thuộc tính bắt buộc gây chèn `NULL` vào DB. |
| **TC-FR17-46** | **Chỉ kiểm tra cú pháp Regex ngày thay vì ngữ nghĩa lịch** | Chuỗi `"invalid-date"` (`TC-12`) chỉ kiểm tra sai định dạng bề mặt, chưa kiểm tra bẫy kinh điển của JavaScript `new Date("2027-02-30")` âm thầm cộng dồn ngày tràn sang tháng 3. |
| **TC-FR17-47** | **Thiếu đối chiếu cột ẩn trong Schema CSDL (`is_active`)** | Cột `is_active` tồn tại trong bảng `coupons` (`database.js`) nhưng không xuất hiện trong request mẫu Mục 6.4, cần kiểm tra chống `Mass Assignment`. |
| **TC-FR17-48** | **Phân vùng `:id` của `DELETE` mới xét số dương lớn và chữ** | Bổ sung trọn vẹn biên số học `0` và `-1` cho khóa chính tự tăng `INTEGER PRIMARY KEY AUTOINCREMENT`. |
| **TC-FR17-49** | **Endpoint phụ trợ `/api/coupon-usage` ẩn trong mã nguồn** | Endpoint `POST /api/coupon-usage` không được mô tả chi tiết trong `api_specification.md` mà nằm trong `server.js`, nên giai đoạn đầu chưa kiểm tra ràng buộc khóa ngoại khi ghi nhận lượt dùng. |
| **TC-FR17-50** | **Bẫy ngữ nghĩa toán tử rút gọn `\|\|` của JavaScript trên số âm** | Ở `TC-FR17-13` mới kiểm tra `max_uses_per_user = 0` (`falsy` nên bị `0 \|\| 1` biến thành `1`), bỏ sót số âm `-5` là `truthy` trong JS nên lọt thẳng `-5` vào DB và kích hoạt điều kiện `0 >= -5` chặn ngay lần dùng đầu tiên. |
| **TC-FR17-51** | **Thiếu chuỗi tấn công leo thang đặc quyền liên phân hệ (`SEC-06` $\rightarrow$ `SEC-03`)** | Thay vì chỉ gửi `userToken` trực tiếp (`TC-27`) hoặc sửa tay JWT sai chữ ký (`TC-30`), đọc `server.js:124` phát hiện đường vòng hợp lệ hóa chữ ký JWT Admin bằng cách gọi `PUT /api/users/me` truyền `role: "admin"` trước khi gọi `/api/admin/coupons`. |
| **TC-FR17-52** | **Bất đồng bộ so sánh chuỗi `enum` giữa luồng tạo (`FR-17`) và luồng tính tiền (`FR-09`)** | `TC-FR17-05` chỉ truyền chuỗi lạ `"bogus_type"`, chưa kiểm tra `"PERCENT"` viết HOA khiến `server.js:398` (`coupon.type === "percent"`) rẽ nhầm sang nhánh giảm tiền mặt cố định `else`. |
| **TC-FR17-53** | **Khoảng trống đặc tả giữa cột `is_active` (`C1`) và tập API quản trị Mục 6.4** | Rà soát chéo `FR-09` (`C1`), `database.js` và `api_specification.md` phát hiện hệ thống có điều kiện lọc `is_active = 1` nhưng không cung cấp API cập nhật trạng thái tạm ngưng cho Admin. |
| **TC-FR17-54** | **Thiếu kiểm tra kiểu dữ liệu `null`/chuỗi trên bảng phụ `coupon_usage`** | `TC-FR17-49` mới xét số nguyên dương không tồn tại `999999`, chưa xét `null` và chuỗi văn bản chèn trực tiếp vào cột khóa ngoại `coupon_id INTEGER`. |
