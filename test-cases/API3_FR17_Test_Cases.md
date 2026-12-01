# Đặc tả Ca Kiểm thử API 3 — Quản lý Mã Giảm Giá dành cho Admin (`FR-17`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử chính:** `POST /api/admin/coupons` & `DELETE /api/admin/coupons/:id`
- **Các Endpoint phối hợp trạng thái:** `GET /api/coupons` (Mục 5.2), `POST /api/apply-coupon` (Mục 5.1)
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 5.1, 5.2, 6.4), `README.md` (`FR-09`, `FR-12`, `FR-17`, `SEC-01`..`SEC-07`) & `backend/database.js`
- **Header định danh thực thi:** `X-Student-Id: 23120199` (kèm `Authorization: Bearer <adminToken>`)

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

### 1.1 Đối với `POST /api/admin/coupons` (6 trường bắt buộc theo `FR-17`)
1. **Trường `code` (Mã giảm giá — duy nhất, bắt buộc):**
   - **EP1 (Hợp lệ, chưa tồn tại):** Chuỗi chữ-số in hoa duy nhất (ví dụ `"M3SALE20"`).
   - **EP2 (Trùng lặp mã đã có):** Trùng với mã khởi tạo sẵn `"SAVE10"` hoặc `"VIP100"` (`400` / `409`).
   - **EP3 (Rỗng / `null` / Thiếu trường):** `""`, `"   "`, `null` hoặc bỏ trống key `code`.
2. **Trường `type` (Loại giảm giá):**
   - **EP4 (`"percent"`):** Giảm theo tỷ lệ phần trăm (`FR-09`: `total * discount_value / 100`).
   - **EP5 (`"fixed"`):** Giảm số tiền cố định (`FR-09`: `discount_value`).
   - **EP6 (Ngoài tập `enum` hợp lệ / Rỗng):** `"cashback"`, `""`, `123` (`400 Bad Request`).
3. **Trường `discount_value` (Giá trị giảm — bắt buộc dương `> 0`):**
   - **BVA1 (`discount_value = 0` và `discount_value = -10`):** Biên không hợp lệ `<= 0` (`400 Bad Request`).
   - **BVA2 (Với `type = "percent"`):** Biên dưới hợp lệ `1`, giá trị điển hình `15`, biên trên hợp lệ `100`, vượt biên `101` (`> 100%` — không hợp lệ).
   - **EP7 (Với `type = "fixed"`):** Số nguyên dương hợp lệ (`50000`).
4. **Trường `min_order_amount` (Giá trị đơn hàng tối thiểu — `>= 0`):**
   - **BVA3 (`-1` — biên âm không hợp lệ):** Từ chối `400 Bad Request`.
   - **BVA4 (`0` — biên dưới hợp lệ):** Áp dụng cho mọi đơn hàng dương.
   - **EP8 (`> 0` hợp lệ):** Ví dụ `200000`.
5. **Trường `expired_at` (Hạn sử dụng):**
   - **EP9 (Ngày hợp lệ trong tương lai):** Ví dụ `"2099-12-31"` (hoặc mẫu `"2025-01-31"` trong tài liệu đặc tả).
   - **EP10 (Ngày đã qua trong quá khứ):** Ví dụ `"2020-01-01"`.
   - **EP11 (Sai định dạng ngày / Rỗng):** `"not-a-date"`, `"2099-99-99"`, `""`.
6. **Trường `max_uses_per_user` (Số lượt dùng tối đa mỗi người — `>= 1`):**
   - **BVA5 (`0` và `-1` — biên không hợp lệ `< 1`):** Từ chối `400 Bad Request`.
   - **BVA6 (`1` — biên dưới hợp lệ):** Mỗi user chỉ dùng đúng 1 lần.
   - **EP12 (`> 1` hợp lệ):** Ví dụ `3`.

### 1.2 Đối với `DELETE /api/admin/coupons/:id`
- **EP13 (`:id` nguyên dương tồn tại):** Xóa thành công mã giảm giá tương ứng.
- **EP14 (`:id` nguyên dương không tồn tại — ví dụ `99999`):** Trả về `404 Not Found`.
- **BVA7 / EP15 (`:id = 0`, `:id = -1`, hoặc chuỗi chữ `abc`):** ID không hợp lệ (`400` / `404`).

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

- **Kiểm soát truy cập theo vai trò (`RBAC` — `FR-12`, `SEC-02`, `SEC-03`):** Đây là yêu cầu bảo mật cốt lõi của phân hệ Web Admin (`Pool C`). Tất cả các thao tác `POST /api/admin/coupons`, `DELETE /api/admin/coupons/:id` và xem danh sách `GET /api/coupons` bắt buộc phải thỏa đồng thời 2 điều kiện: (1) Có `JWT Token` hợp lệ (`SEC-02`), và (2) Trong payload của Token phải có `role = 'admin'` (`SEC-03`). Nếu chỉ kiểm tra sự tồn tại của Token mà cho phép tài khoản `test@eshop.com` (`role = 'user'`) tạo mới, xóa hoặc liệt kê toàn bộ mã giảm giá thì vi phạm trực tiếp `FR-12` và `SEC-03`.
- **Chống giả mạo đặc quyền trong JWT (`JWT Tampering` — `SEC-02`, `SEC-03`):** Thay đổi phần payload Base64 của JWT từ `"role": "user"` sang `"role": "admin"` với chữ ký không khớp hoặc `"alg": "none"` bắt buộc bị từ chối.
- **Truy vấn tham số hóa (`SEC-05`):** Tham số `:id` trên `DELETE /api/admin/coupons/:id` (ví dụ truyền `99999 OR 1=1`) và trường `code` trên `POST /api/admin/coupons` phải dùng `Parameterized Query` để ngăn chặn xóa sạch toàn bộ bảng `coupons` hoặc lỗi cú pháp SQL.
- **Xử lý chuỗi HTML/Script & Che giấu lỗi CSDL (`SEC-04`):** Chuỗi thẻ `<script>` trong `code` không được phản chiếu dạng `text/html`, và lỗi trùng khóa `UNIQUE` không được phơi bày nguyên văn `Stack Trace` nội bộ.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

Đối chiếu `api_specification.md` (Mục 5.1, 5.2, 6.4) và bảng `coupons` trong `backend/database.js`:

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

## 5. Danh sách Ca Kiểm thử (Test Cases)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR17-01** | EP (EP1, EP4) | Admin tạo mới mã giảm giá loại `"percent"` hợp lệ theo mẫu đặc tả | `POST /api/admin/coupons` với `{"code": "TET2025", "type": "percent", "discount_value": 15, "min_order_amount": 200000, "expired_at": "2025-01-31", "max_uses_per_user": 1}` | Có `adminToken` hợp lệ | `200 OK` / `201` | Tạo mã `"TET2025"` thành công và áp dụng được ngay khi khách hàng thanh toán. |
| **TC-FR17-02** | EP (EP1, EP5) | Admin tạo mới mã giảm giá loại `"fixed"` hợp lệ còn hạn xa | `POST /api/admin/coupons` với `{"code": "M3FIXED50K", "type": "fixed", "discount_value": 50000, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 2}` | Có `adminToken` hợp lệ | `200 OK` / `201` | Tạo mã `"M3FIXED50K"` thành công, trả về thông tin hoặc `id` của coupon mới. |
| **TC-FR17-03** | EP (EP2) | Từ chối tạo mã giảm giá có `code` trùng với mã có sẵn (`"SAVE10"`) | `POST /api/admin/coupons` với `"code": "SAVE10"` và các trường hợp lệ | `"SAVE10"` đã có sẵn trong DB (`UNIQUE`) | `400` / `409` | Từ chối tạo mã trùng lặp theo ràng buộc `code (duy nhất)` của `FR-17`. |
| **TC-FR17-04** | EP (EP3) | Từ chối tạo mã giảm giá khi `code` rỗng `""` hoặc thiếu trường `code` | `POST /api/admin/coupons` với `"code": ""` | Có `adminToken` | `400 Bad Request` | Từ chối dữ liệu thiếu trường bắt buộc `code` với mã `400 Bad Request`. |
| **TC-FR17-05** | EP (EP6) | Từ chối tạo mã khi `type` không thuộc `["percent", "fixed"]` | `POST /api/admin/coupons` với `"code": "M3BADTYPE"`, `"type": "bogus_type"`, `"discount_value": 10`... | Có `adminToken` | `400 Bad Request` | Từ chối loại giảm giá sai `enum` quy định tại `FR-17`. |
| **TC-FR17-06** | BVA (`val = 0`) | Giá trị biên không hợp lệ: `discount_value = 0` | `POST /api/admin/coupons` với `"code": "M3ZERO"`, `"type": "percent"`, `"discount_value": 0`... | Có `adminToken` | `400 Bad Request` | Từ chối do `FR-17` yêu cầu `discount_value` bắt buộc là số dương (`> 0`). |
| **TC-FR17-07** | BVA (`val < 0`) | Giá trị biên âm không hợp lệ: `discount_value = -20` | `POST /api/admin/coupons` với `"code": "M3NEG"`, `"type": "fixed"`, `"discount_value": -20`... | Có `adminToken` | `400 Bad Request` | Từ chối giá trị giảm âm với mã `400 Bad Request`. |
| **TC-FR17-08** | BVA (`percent = 1` & `100`) | Giá trị biên hợp lệ của loại `"percent"`: `discount_value = 1` và `100` | Tạo 2 mã `"M3PCT1"` (`discount_value: 1`) và `"M3PCT100"` (`discount_value: 100`) với hạn `"2099-12-31"` | Có `adminToken` | `200 OK` / `201` | Chấp nhận cả hai biên hợp lệ `1%` và `100%`. |
| **TC-FR17-09** | BVA (`percent = 101`) | Giá trị vượt biên trên của loại `"percent"`: `discount_value = 101` (`> 100%`) | `POST /api/admin/coupons` với `"code": "M3PCT101"`, `"type": "percent"`, `"discount_value": 101`... | Có `adminToken` | `400 Bad Request` | Từ chối tỷ lệ giảm phần trăm vượt quá `100%` (tránh làm âm tổng tiền thanh toán). |
| **TC-FR17-10** | BVA (`min_order = 0`) | Giá trị biên dưới hợp lệ: `min_order_amount = 0` | `POST /api/admin/coupons` với `"code": "M3MIN0"`, `"min_order_amount": 0`, `"expired_at": "2099-12-31"`... | Có `adminToken` | `200 OK` / `201` | Chấp nhận `min_order_amount = 0` theo đúng ràng buộc `>= 0` của `FR-17`. |
| **TC-FR17-11** | BVA (`min_order = -1`) | Giá trị biên âm không hợp lệ: `min_order_amount = -1` | `POST /api/admin/coupons` với `"code": "M3MINNEG"`, `"min_order_amount": -1`... | Có `adminToken` | `400 Bad Request` | Từ chối ngưỡng đơn hàng tối thiểu âm (`< 0`). |
| **TC-FR17-12** | EP (EP10 & EP11) | Từ chối khi `expired_at` rỗng hoặc sai định dạng ngày tháng (`"2099-99-99"`) | `POST /api/admin/coupons` với `"code": "M3BADDATE"`, `"expired_at": "invalid-date"`... | Có `adminToken` | `400 Bad Request` | Từ chối ngày hết hạn sai định dạng chuẩn ngày tháng. |
| **TC-FR17-13** | BVA (`max_uses = 0` & `-1`) | Giá trị biên không hợp lệ: `max_uses_per_user = 0` | `POST /api/admin/coupons` với `"code": "M3USES0"`, `"max_uses_per_user": 0`... | Có `adminToken` | `400 Bad Request` | Từ chối do `FR-17` quy định `max_uses_per_user >= 1`. |
| **TC-FR17-14** | EP / CRUD | Cập nhật thông tin mã giảm giá qua `PUT /api/admin/coupons/:id` | Gọi `PUT /api/admin/coupons/1` cập nhật `"discount_value": 25` | Có `adminToken`, coupon `id=1` tồn tại | `200 OK` | Cập nhật giá trị giảm của coupon thành `25%`. |
| **TC-FR17-15** | EP (EP13) | Xóa thành công một mã giảm giá đang tồn tại qua `DELETE /api/admin/coupons/:id` | 1. Admin tạo mã tạm `"M3DEL_OK"` (`id = C`)<br>2. Admin gọi `DELETE /api/admin/coupons/C` | Có `adminToken`, mã `C` tồn tại | `200 OK` / `204` | Xóa thành công mã giảm giá `id = C`. |
| **TC-FR17-16** | EP (EP14) | Xóa mã giảm giá với `:id` không tồn tại (`99999`) | `DELETE /api/admin/coupons/99999` | Có `adminToken` | `404 Not Found` | Trả về `404 Not Found` kèm thông báo mã giảm giá không tồn tại. |
| **TC-FR17-17** | BVA / EP (EP15) | Xóa mã giảm giá với `:id` âm (`-1`) hoặc chuỗi chữ (`abc`) | `DELETE /api/admin/coupons/abc` | Có `adminToken` | `400` / `404` | Từ chối định danh `:id` sai kiểu số nguyên dương, không văng lỗi `500`. |
| **TC-FR17-18** | State (`S0 → S1` Visibility) | Mã giảm giá vừa tạo qua `POST /api/admin/coupons` xuất hiện trong `GET /api/coupons` | 1. Admin `POST /api/admin/coupons` tạo `"M3STATE1"` (`id = C`)<br>2. Admin gọi `GET /api/coupons` | Có `adminToken` | `200 OK` | Danh sách `GET /api/coupons` chứa phần tử có `code === "M3STATE1"` và `is_active === 1`. |
| **TC-FR17-19** | State (`S1` Active $\rightarrow$ `FR-09` `C1..C5`) | Mã `"percent"` mới tạo áp dụng thành công trên `POST /api/apply-coupon` đúng công thức `FR-09` | 1. Tạo mã `"M3PCT20"` (`percent`, `20`, `min_order_amount: 300000`, `expired_at: "2099-12-31"`, `max_uses: 1`)<br>2. Gọi `POST /api/apply-coupon` với `{"code": "M3PCT20", "total_amount": 500000, "user_id": 2}` | Có `adminToken` & `userToken` | `200 OK` | Phản hồi trả về đúng `discount_amount = 100000` (`500000 * 20 / 100`) và `final_amount = 400000`. |
| **TC-FR17-20** | State (`FR-09` Boundary `C3`: `total == min_order_amount`) | Kiểm chứng biên điều kiện `C3` (`total_amount == min_order_amount` và `min_order_amount - 1`) cho mã mới tạo | Dùng mã `"M3PCT20"` (`min: 300000`):<br>1. `POST /api/apply-coupon` với `total_amount: 299999` (`400`)<br>2. `POST /api/apply-coupon` với `total_amount: 300000` (`200`) | Mã `"M3PCT20"` đang `Active` | Bước 1: `400`<br>Bước 2: `200 OK` | Dưới ngưỡng `1₫` bị từ chối; chạm đúng ngưỡng `300000` (`>= min_order_amount` theo `C3`) được chấp nhận giảm `60000`. |
| **TC-FR17-21** | State (`S1 → S2` Exhausted `C5`) | Kiểm chứng giới hạn số lần dùng `max_uses_per_user = 1` (`C5`) của mã mới tạo | Tiếp nối sau khi User `id=2` đã dùng `"M3PCT20"` 1 lần: Gọi lại `POST /api/apply-coupon` lần thứ 2 cho cùng `user_id = 2` | Mã `"M3PCT20"` có `max_uses_per_user = 1` | `400 Bad Request` | Từ chối lần áp dụng thứ 2 của cùng User do đã chạm trần `max_uses_per_user` (`C5`). |
| **TC-FR17-22** | State (`S1 → S3` Deleted $\rightarrow$ `FR-09` `C1`) | Mã giảm giá sau khi bị Admin `DELETE` không còn hiển thị trên `GET /api/coupons` và không thể `apply-coupon` | 1. Admin gọi `DELETE /api/admin/coupons/:id` xóa mã `"M3STATE1"`<br>2. Kiểm tra `GET /api/coupons`<br>3. User gọi `POST /api/apply-coupon` với `"code": "M3STATE1"` | Mã `"M3STATE1"` đang tồn tại | Bước 2: `200` (mất mã)<br>Bước 3: `400`/`404` | Mã biến mất khỏi danh sách quản trị và bị từ chối khi khách hàng thử áp dụng (`C1`). |
| **TC-FR17-23** | State (`S3 → S3` Double Delete) | Gọi `DELETE /api/admin/coupons/:id` lặp lại lần thứ 2 trên cùng ID vừa bị xóa | Ngay sau `TC-FR17-22`, Admin gọi lại `DELETE /api/admin/coupons/:id` lần 2 | Mã giảm giá đã ở trạng thái `S3 (Deleted)` | `404 Not Found` | Trả về `404 Not Found` do bản ghi đã bị xóa ở lần gọi đầu tiên. |
| **TC-FR17-24** | State (`S3 → S1` Re-creation) | Tạo lại mã giảm giá mang cùng `code` sau khi bản ghi cũ đã bị `DELETE` | Sau khi đã `DELETE` mã `"M3STATE1"`, Admin gọi `POST /api/admin/coupons` tạo lại mã mới có `"code": "M3STATE1"` | Mã `"M3STATE1"` cũ đã bị xóa | `200 OK` / `201` | Cho phép tạo mới lại mã `"M3STATE1"` thành công mà không bị kẹt lỗi trùng khóa `UNIQUE`. |
| **TC-FR17-25** | Security (`SEC-02`) | Chặn gọi `POST /api/admin/coupons` khi không gửi Header `Authorization` | `POST /api/admin/coupons` *(Không gửi Token)* | Không có token | `401 Unauthorized` | Từ chối tạo mã giảm giá khi chưa xác thực (`SEC-02`). |
| **TC-FR17-26** | Security (`SEC-02`) | Chặn gọi `DELETE /api/admin/coupons/:id` khi không gửi Header `Authorization` | `DELETE /api/admin/coupons/1` *(Không gửi Token)* | Mã `SAVE10` (`id=1`) đang tồn tại | `401 Unauthorized` | Từ chối xóa mã khi chưa xác thực; mã `SAVE10` vẫn nguyên vẹn trong CSDL. |
| **TC-FR17-27** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `POST /api/admin/coupons` để tự tạo mã giảm giá | Dùng `userToken` của `test@eshop.com` gọi `POST /api/admin/coupons` tạo mã `"HACKFREE100"` | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` | Bắt buộc kiểm tra `role = 'admin'` trong Token và từ chối với `403 Forbidden` (`SEC-03`); mã `"HACKFREE100"` không được tạo trong DB. |
| **TC-FR17-28** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `DELETE /api/admin/coupons/:id` xóa mã hệ thống | Dùng `userToken` của `test@eshop.com` gọi `DELETE /api/admin/coupons/1` | Mã `SAVE10` (`id=1`) đang tồn tại | `403 Forbidden` | Từ chối `403 Forbidden` theo `FR-12` & `SEC-03`; mã `SAVE10` vẫn còn tồn tại bình thường. |
| **TC-FR17-29** | Security (`RBAC` — `FR-12`, `SEC-03`) | Chặn tài khoản User thường (`role = 'user'`) gọi `GET /api/coupons` để dò toàn bộ danh sách mã giảm giá | Dùng `userToken` của `test@eshop.com` gọi `GET /api/coupons` | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` | Theo Mục 5.2 và `FR-12`, `/api/coupons` chỉ dành cho Admin; User thường bị chặn `403 Forbidden`. |
| **TC-FR17-30** | Security (`JWT Tampering` — `SEC-02`, `SEC-03`) | Chặn JWT bị sửa đổi payload sang `"role": "admin"` với chữ ký không hợp lệ | Gửi `POST /api/admin/coupons` kèm JWT tự chế có payload `{"id":2,"role":"admin"}` ký sai khóa bí mật | Không yêu cầu | `401` / `403` | Xác thực chữ ký JWT thất bại, từ chối thực thi thao tác Admin. |
| **TC-FR17-31** | Security (`SEC-05`) | Kiểm tra `Parameterized Query` trên `DELETE /api/admin/coupons/:id` chống xóa hàng loạt bảng `coupons` | 1. Admin gọi `DELETE /api/admin/coupons/99999%20OR%201%3D1`<br>2. Admin gọi `GET /api/coupons` | 4 mã mẫu (`SAVE10`, `BIGBUY`, `VIP100`, `EXPIRED`) đang tồn tại | Bước 1: `400`/`404`<br>Bước 2: `200 OK` | Bước 1 không xóa bất kỳ bản ghi nào; Bước 2 xác nhận cả 4 mã mẫu vẫn còn nguyên vẹn trong bảng `coupons`. |
| **TC-FR17-32** | Security (`SEC-04`) | Kiểm tra xử lý chuỗi an toàn khi tạo mã giảm giá có `code` chứa thẻ HTML/Script (`XSS`) | `POST /api/admin/coupons` với `"code": "<script>alert(1)</script>"` | Có `adminToken` hợp lệ | `400` hoặc `200` (`JSON`) | Từ chối ký tự không hợp lệ trong `code` (`400`) hoặc phản hồi đúng chuẩn `application/json` không thực thi HTML *(kèm dọn dẹp nếu tạo)*. |
| **TC-FR17-33** | Schema Validation | Xác thực lược đồ JSON phản hồi khi thêm mới mã giảm giá thành công | `POST /api/admin/coupons` hợp lệ | Có `adminToken` | `200 OK` / `201` | Header `Content-Type` là `application/json`; body chứa `message` (`string`) và mã định danh số nguyên dương `id` (`>= 1`). |
| **TC-FR17-34** | Schema Validation | Xác thực lược đồ JSON phản hồi khi xóa mã giảm giá thành công | `DELETE /api/admin/coupons/:id` hợp lệ | Có `adminToken`, mã tồn tại | `200 OK` / `204` | Trả về JSON object chứa `message` xác nhận xóa thành công (hoặc `204 No Content`). |
| **TC-FR17-35** | Schema Validation | Xác thực `Coupon Array Schema` của `GET /api/coupons` khớp 8 cột bảng `coupons` | `GET /api/coupons` với `adminToken` | DB có các mã giảm giá khởi tạo | `200 OK` | Mảng trả về tuân thủ tuyệt đối Schema 8 trường (`id`, `code`, `type`, `discount_value`, `min_order_amount`, `expired_at`, `is_active`, `max_uses_per_user`). |
| **TC-FR17-36** | Schema Validation | Xác thực Schema phản hồi tính toán giảm giá của `POST /api/apply-coupon` (Mục 5.1) | `POST /api/apply-coupon` hợp lệ với mã vừa tạo | Có `userToken` | `200 OK` | Body JSON chứa đúng `discount_amount` (`number >= 0`) và `final_amount` (`number >= 0`) theo Mục 5.1. |
| **TC-FR17-37** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi phân quyền `401` / `403` | Gọi `POST /api/admin/coupons` không có quyền Admin | Không có quyền Admin | `401` / `403` | Trả về JSON object có trường thông báo lỗi kiểu `string`, không rò rỉ `Stack Trace`. |
| **TC-FR17-38** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi khi vi phạm ràng buộc `UNIQUE` (`code` trùng `"SAVE10"`) | `POST /api/admin/coupons` với `"code": "SAVE10"` | Có `adminToken` | `400` / `409` | Phản hồi lỗi định dạng JSON chuẩn xác, không để lộ thông báo thô `SQLITE_CONSTRAINT` hoặc đường dẫn mã nguồn. |
