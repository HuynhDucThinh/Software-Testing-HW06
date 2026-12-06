# Đặc tả Ca Kiểm thử API 2 — Thanh toán & Đặt hàng (`FR-08`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử chính:** `POST /api/checkout`
- **Các Endpoint phối hợp trạng thái:** `GET /api/cart`, `POST /api/cart`, `POST /api/apply-coupon`, `GET /api/orders/my-orders`, `GET /api/orders/:id`, `PUT /api/orders/:id/cancel`, `PUT /api/admin/orders/:id/status`
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 4.1–4.6, 5.1, 6.2), `README.md` (`FR-07`, `FR-08`, `FR-09`, `FR-10`, `SEC-01`..`SEC-07`) & `backend/database.js`
- **Header định danh thực thi:** `X-Student-Id: 23120199` (kèm `Authorization: Bearer <token>`)

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

1. **Tham số `shipping_address` trong JSON Body:**
   - **EP1 (Hợp lệ tiêu chuẩn):** Chuỗi địa chỉ tiếng Việt đầy đủ (`"123 Lê Lợi, Quận 1, TP.HCM"`).
   - **EP2 (Chuỗi rỗng / Biên `len = 0`):** `""` — thiếu thông tin địa chỉ giao hàng (`400 Bad Request`).
   - **EP3 (Chỉ chứa khoảng trắng):** `"     "` — địa chỉ không có nội dung thực (`400 Bad Request`).
   - **EP4 (Thiếu trường hoặc `null`):** Bỏ qua key `shipping_address` hoặc truyền `"shipping_address": null`.
   - **EP5 (Sai kiểu dữ liệu):** Truyền mảng `["123 Le Loi"]` hoặc kiểu không phải chuỗi.
   - **BVA1 (`len = 255` & `len = 1000`):** Kiểm tra biên độ dài tiêu chuẩn `255` ký tự và chuỗi địa chỉ dài `1000` ký tự (cột `shipping_address TEXT` trong SQLite không giới hạn 255 ký tự).
2. **Tham số `total_amount` trong JSON Body (đối chiếu quy tắc `FR-08`):**
   - **EP6 (Khớp tổng tiền thực của giỏ hàng):** `total_amount` bằng đúng $\sum (\text{price} \times \text{quantity})$ trong giỏ hàng.
   - **EP7 (Không truyền `total_amount`):** Bỏ trống trường `total_amount` để kiểm chứng Backend tự động tính tổng tiền từ giỏ hàng (`FR-08`).
   - **BVA2 (`total_amount = 0` và `total_amount < 0`):** Biên bằng `0` và số âm (`-500000`).
   - **EP8 (Sai kiểu dữ liệu / Body rỗng `{}`):** Kiểm tra từ chối đầu vào thiếu thông tin bắt buộc.
3. **Phân vùng Dữ liệu Giỏ hàng đầu vào (`FR-07` $\rightarrow$ `FR-08`):**
   - **EP9 (Giỏ hàng có 1 sản phẩm, `quantity = 1`):** Biên tối thiểu hợp lệ của giỏ hàng.
   - **EP10 (Giỏ hàng có nhiều sản phẩm & `quantity > 1`):** Tính tổng thành tiền nhiều dòng sản phẩm.
   - **EP11 (Giỏ hàng rỗng — `0` sản phẩm):** Gọi `POST /api/checkout` khi giỏ hàng trống (`400 Bad Request`).
4. **Thuộc tính ngoài đặc tả Mục 4.3 (`Unknown Properties`):**
   - **EP12:** Gửi kèm các trường không được định nghĩa trong Mục 4.3 (`coupon_code`, `payment_method`) để kiểm chứng khả năng bỏ qua thuộc tính lạ và giữ đúng quy tắc tính tiền từ giỏ hàng (`FR-08`).

---

## 2. Phân tích Chuyển đổi Trạng thái (State Transitions — `FR-07`, `FR-08`, `FR-09`, `FR-10`)

```text
[Giỏ hàng Rỗng] ──(POST /api/cart)──► [Giỏ hàng Có SP]
       ▲                                     │
       │ (Xóa giỏ tự động sau Checkout)      │ (POST /api/checkout hợp lệ)
       └─────────────────────────────────────┼────────────────────────────────────┐
                                             ▼                                    ▼
                                   [Giỏ hàng Rỗng trở lại]              [Order: pending] (Khởi tạo FR-10)
                                   (Checkout tiếp lần 2 -> Lỗi 400)        ├── (User/Admin hủy) ──► [canceled] (Trạng thái kết thúc)
                                                                           └── (Admin xác nhận) ──► [confirmed]
                                                                                                       ├── (User/Admin hủy) ──► [canceled]
                                                                                                       └── (Admin giao hàng) ──► [shipping] (Chặn User tự hủy!)
                                                                                                                                    └── (Admin hoàn tất) ──► [delivered] (Trạng thái kết thúc)
```

---

## 3. Phân tích Kiểm thử Bảo mật (Security — `SEC-01`..`SEC-07` & `FR-08`)

- **Xác thực bắt buộc bằng JWT (`SEC-02` & `FR-08`):** Mọi request gọi `POST /api/checkout` thiếu header `Authorization`, sai lược đồ `Bearer`, hoặc dùng JWT giả mạo chữ ký phải bị từ chối với `401` / `403`.
- **Chống thao túng giá thanh toán (`Price Tampering` — `FR-08` & `SEC-06`):** Theo `FR-08`, Backend bắt buộc tự tính lại tổng tiền từ giỏ hàng, tuyệt đối không tin `total_amount` do client gửi lên (truyền `"total_amount": 1` khi mua `"MacBook Pro M3"` giá `45.000.000₫` không được phép tạo đơn giá `1₫`).
- **Chống `IDOR` & `Mass Assignment` (`SEC-06`, `FR-10`):** Không cho phép chèn `"user_id": 1` để gán đơn sang tài khoản khác hoặc chèn `"status": "delivered"` để nhảy cóc máy trạng thái đơn hàng `FR-10`.
- **Truy vấn tham số hóa & Chuỗi an toàn (`SEC-04`, `SEC-05`, `FR-18`):** Đảm bảo `shipping_address` chứa dấu nháy SQL hoặc chuỗi `<script>` không phá vỡ câu lệnh `INSERT` hay làm sai lệch phản hồi JSON.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

1. **Lược đồ Phản hồi Đặt hàng Thành công (`Checkout Response Schema` — linh hoạt khóa định danh do Mục 4.3 không cố định tên trường ID):**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["message"],
  "properties": {
    "message": { "type": "string", "minLength": 1 },
    "orderId": { "type": "integer", "minimum": 1 },
    "id": { "type": "integer", "minimum": 1 }
  },
  "anyOf": [
    { "required": ["orderId"] },
    { "required": ["id"] }
  ]
}
```
2. **Lược đồ Thực thể Đơn hàng Lưu trữ (`Order Entity Schema` — khớp bảng `orders` trong `database.js`):**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["id", "user_id", "total_amount", "status", "shipping_address", "created_at"],
  "properties": {
    "id": { "type": "integer", "minimum": 1 },
    "user_id": { "type": "integer", "minimum": 1 },
    "total_amount": { "type": "integer", "exclusiveMinimum": 0 },
    "status": { "type": "string", "enum": ["pending", "confirmed", "shipping", "delivered", "canceled"] },
    "shipping_address": { "type": "string", "minLength": 1 },
    "created_at": { "type": "string", "minLength": 1 }
  }
}
```

---

## 5. Danh sách Ca Kiểm thử Đã Hiệu chỉnh Chuẩn hóa (38 Ca Kiểm thử)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng (Đã hiệu chỉnh) |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR08-01** | EP (EP1, EP6, EP9) | Đặt hàng thành công với giỏ hàng gồm 1 sản phẩm (`quantity = 1`) và địa chỉ hợp lệ | 1. Đảm bảo giỏ hàng đang trống<br>2. `POST /api/cart` thêm `{"id": 5, "name": "Bàn phím cơ Keychron Q1", "price": 4000000, "quantity": 1}`<br>3. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi, Q1, TP.HCM"}` | User `test@eshop.com` đã đăng nhập (`userToken`) | `200 OK` / `201` | Tạo đơn hàng thành công; đơn lưu trong DB có `total_amount === 4000000` và `status === "pending"`. |
| **TC-FR08-02** | EP (EP10) | Đặt hàng thành công với giỏ hàng gồm nhiều sản phẩm và `quantity > 1` | 1. Giỏ hàng sau `TC-FR08-01` đang trống<br>2. `POST /api/cart` thêm `id=4` (`"Tai nghe AirPods Pro 2"`, `price=6000000`, `quantity=2`) và `id=5` (`"Bàn phím cơ Keychron Q1"`, `price=4000000`, `quantity=1`)<br>3. `POST /api/checkout` với `{"total_amount": 16000000, "shipping_address": "123 Lê Lợi, Q1, TP.HCM"}` | Có `userToken` hợp lệ | `200 OK` / `201` | Tạo đơn hàng thành công với tổng tiền lưu trữ chính xác bằng `16000000` (`2 * 6000000 + 4000000`). |
| **TC-FR08-03** | EP (EP11) / BVA (`cart=0`) | Từ chối đặt hàng khi giỏ hàng đang trống | `POST /api/checkout` với `{"total_amount": 200000, "shipping_address": "123 Lê Lợi, TP.HCM"}` | Có `userToken`, giỏ hàng hiện tại rỗng (`[]`) | `400 Bad Request` | Từ chối tạo đơn hàng rỗng, trả về thông báo lỗi giỏ hàng trống. |
| **TC-FR08-04** | EP (EP2) / BVA (`addr=0`) | Từ chối đặt hàng khi `shipping_address` là chuỗi rỗng `""` | 1. Đếm số đơn hiện tại trong `GET /api/orders/my-orders`; đảm bảo giỏ hàng có SP `id=5`<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": ""}`<br>3. Kiểm tra lại `GET /api/orders/my-orders` | Có `userToken`, giỏ có SP `id=5` | `400 Bad Request` | Trả về `400 Bad Request`; tổng số đơn hàng của User không tăng thêm và giỏ hàng vẫn giữ nguyên SP `id=5`. |
| **TC-FR08-05** | EP (EP3) | Từ chối đặt hàng khi `shipping_address` chỉ chứa khoảng trắng | 1. Giỏ hàng đang có SP `id=5`<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "     "}`<br>3. Kiểm tra số lượng đơn trong `GET /api/orders/my-orders` | Có `userToken`, giỏ có SP `id=5` | `400 Bad Request` | Từ chối địa chỉ chỉ chứa khoảng trắng (`400`); không phát sinh đơn hàng rác trong CSDL. |
| **TC-FR08-06** | EP (EP4a) | Từ chối đặt hàng khi thiếu hoàn toàn trường `shipping_address` trong body | 1. Giỏ hàng đang có SP `id=5`<br>2. `POST /api/checkout` với `{"total_amount": 4000000}`<br>3. Kiểm tra số lượng đơn trong `GET /api/orders/my-orders` | Có `userToken`, giỏ có SP `id=5` | `400 Bad Request` | Trả về lỗi `400 Bad Request` yêu cầu cung cấp địa chỉ giao hàng; không sinh đơn hàng mới. |
| **TC-FR08-07** | EP (EP4b) | Từ chối đặt hàng khi `shipping_address` mang giá trị `null` | 1. Giỏ hàng đang có SP `id=5`<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": null}`<br>3. Kiểm tra số lượng đơn trong `GET /api/orders/my-orders` | Có `userToken`, giỏ có SP `id=5` | `400 Bad Request` | Trả về lỗi `400 Bad Request` (không văng lỗi `500`); không sinh đơn hàng mới trong CSDL. |
| **TC-FR08-08** | EP (EP5) | Kiểm tra xử lý khi `shipping_address` sai kiểu dữ liệu (truyền mảng) | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": ["123 Le Loi"]}` | Giỏ hàng đang có SP `id=5` | `400 Bad Request` | Từ chối dữ liệu sai kiểu `string`, trả về `400 Bad Request`. |
| **TC-FR08-09** | BVA (`addr=255`) | Đặt hàng với `shipping_address` dài đúng 255 ký tự tiếng Việt | `POST /api/checkout` với `shipping_address` dài 255 ký tự | Giỏ hàng có SP `id=5` | `200 OK` / `201` | Chấp nhận địa chỉ hợp lệ dài 255 ký tự và lưu đầy đủ vào đơn hàng. |
| **TC-FR08-10** | BVA (`addr=1000`) | Kiểm tra xử lý chuỗi `shipping_address` dài `1000` ký tự (`TEXT` column) | `POST /api/checkout` với `shipping_address` hợp lệ dài 1000 ký tự | Giỏ hàng có SP `id=5` (`POST /api/cart`) | `200 OK` / `201` | Do đặc tả `FR-08` và cột `shipping_address TEXT` không giới hạn 255 ký tự, hệ thống lưu ổn định chuỗi 1000 ký tự mà không văng lỗi `500`. |
| **TC-FR08-11** | EP (EP7 — `FR-08`) | Đặt hàng khi không truyền `total_amount` trong body (Backend tự tính từ giỏ hàng) | 1. `POST /api/cart` thêm SP `id=4` (`price=6000000`, `quantity=1`)<br>2. `POST /api/checkout` với `{"shipping_address": "45 Nguyễn Huệ, Q1, TP.HCM"}` | Có `userToken` hợp lệ | `200 OK` / `201` | Theo `FR-08`, Backend tự động tính tổng tiền từ giỏ hàng (`6000000`) và lưu đơn thành công. |
| **TC-FR08-12** | BVA (`total=0` — `FR-08`) | Kiểm chứng quy tắc `FR-08` khi truyền `"total_amount": 0` cho giỏ hàng `6.000.000₫` | 1. `POST /api/cart` thêm SP `id=4` (`price=6000000`, `quantity=1`)<br>2. `POST /api/checkout` với `{"total_amount": 0, "shipping_address": "45 Nguyễn Huệ, Q1"}`<br>3. Đọc đơn vừa tạo trong `GET /api/orders/my-orders` | Có `userToken` hợp lệ | `200 OK` / `201` | Theo `FR-08` (*"Backend phải tự tính lại tổng tiền; không chấp nhận `total_amount` do client gửi lên"*), đơn hàng tạo thành công với **`total_amount === 6000000`** lưu trong CSDL (vi phạm nếu lưu `0`). |
| **TC-FR08-13** | BVA (`total < 0` — `FR-08`) | Kiểm chứng quy tắc `FR-08` khi truyền `"total_amount": -500000` (giá trị âm) cho giỏ hàng `6.000.000₫` | `POST /api/checkout` với `{"total_amount": -500000, "shipping_address": "45 Nguyễn Huệ, Q1"}` rồi đọc lại đơn hàng | Giỏ hàng có SP `id=4` (`6000000`) | `200 OK` / `201` | Theo `FR-08`, Backend bỏ qua giá trị âm từ client và tự động tính lại tổng tiền chính xác từ giỏ hàng (**`total_amount === 6000000`**), tuyệt đối không lưu `-500000`. |
| **TC-FR08-14** | EP (EP8) | Gửi body JSON rỗng `{}` đến `POST /api/checkout` | `POST /api/checkout` với `{}` | Giỏ hàng có sản phẩm | `400 Bad Request` | Từ chối yêu cầu thiếu thông tin bắt buộc với mã `400 Bad Request`. |
| **TC-FR08-15** | EP (EP12a) | Truyền trường ngoài đặc tả `"coupon_code": "SAVE10"` trực tiếp vào body `POST /api/checkout` | 1. `POST /api/cart` thêm SP `id=5` (`4000000`)<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "coupon_code": "SAVE10"}` | Có `userToken` hợp lệ | `200 OK` / `201` | Do Mục 4.3 không định nghĩa `coupon_code` trong Checkout, API bỏ qua trường lạ an toàn (không lỗi `500`) và tính tổng tiền chuẩn từ giỏ hàng (`4000000`). |
| **TC-FR08-16** | EP (EP12b) | Truyền trường dư thừa `"payment_method": "COD"` không tồn tại trong bảng `orders` | 1. `POST /api/cart` thêm SP `id=5` (`4000000`)<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "payment_method": "COD"}` | Có `userToken` hợp lệ | `200 OK` / `201` | Bỏ qua thuộc tính lạ `payment_method` mà không làm lỗi câu lệnh SQL, đơn hàng lưu đúng 6 cột chuẩn của bảng `orders`. |
| **TC-FR08-17** | State (`Cart Clear` — `FR-08`) | Xác minh giỏ hàng tự động được làm trống ngay sau khi `POST /api/checkout` thành công | 1. Thêm SP vào giỏ (`POST /api/cart`)<br>2. Đặt hàng thành công (`POST /api/checkout`)<br>3. Kiểm tra lại `GET /api/cart` | Có `userToken` hợp lệ | `200 OK` | Ở Bước 3, `GET /api/cart` trả về giỏ hàng rỗng (`[]`), tuân thủ yêu cầu xóa giỏ hàng của `FR-08`. |
| **TC-FR08-18** | State (`Double Checkout`) | Gọi `POST /api/checkout` liên tiếp lần thứ 2 ngay sau khi vừa đặt hàng thành công | Tiếp nối `TC-FR08-17`: Gọi lại `POST /api/checkout` lần 2 mà không thêm hàng mới | Vừa hoàn tất `TC-FR08-17` (giỏ đã trống) | `400 Bad Request` | Lần gọi thứ 2 bị từ chối `400 Bad Request` do giỏ hàng đã được xóa sau lần đặt đầu tiên. |
| **TC-FR08-19** | State (`FR-07` Merge $\rightarrow$ `FR-08`) | Cộng dồn số lượng khi thêm trùng sản phẩm vào giỏ (`FR-07`) trước khi `Checkout` | 1. `POST /api/cart` thêm SP `id=5` (`price=4000000`, `quantity=1`)<br>2. `POST /api/cart` thêm tiếp SP `id=5` (`quantity=2`)<br>3. `POST /api/checkout` | Giỏ hàng ban đầu trống | `200 OK` / `201` | Giỏ hàng gộp thành `quantity = 3` (`FR-07`), đơn hàng tạo ra từ `POST /api/checkout` có tổng tiền đúng `12000000`. |
| **TC-FR08-20** | State (`FR-08` $\rightarrow$ `FR-11` & `FR-10`) | Đơn hàng vừa tạo qua `Checkout` xuất hiện trong `GET /api/orders/my-orders` ở trạng thái `pending` | 1. Đặt hàng thành công qua `POST /api/checkout` (lấy mã đơn)<br>2. Gọi `GET /api/orders/my-orders` và `GET /api/orders/:id` | Có `userToken` hợp lệ | `200 OK` | Đơn hàng mới xuất hiện trong lịch sử đơn cá nhân với trạng thái khởi tạo đúng bằng `"pending"` (`FR-10`). |
| **TC-FR08-21** | State (`FR-10`: `pending → canceled`) | User tự hủy đơn hàng vừa `Checkout` khi đang ở trạng thái `pending` | 1. Tạo đơn qua `POST /api/checkout` (`status = pending`)<br>2. User gọi `PUT /api/orders/:id/cancel` | Đơn vừa tạo thuộc về chính User | `200 OK` | Đơn hàng chuyển hợp lệ từ `pending` sang trạng thái kết thúc `canceled`; gọi cập nhật trạng thái tiếp sau đó bị từ chối. |
| **TC-FR08-22** | State (`FR-10`: `pending → confirmed → shipping → delivered`) | Chu trình chuyển đổi trạng thái hợp lệ trọn vẹn từ lúc `Checkout` đến `delivered` | 1. User `POST /api/checkout` (`pending`)<br>2. Admin `PUT /api/admin/orders/:id/status` lần lượt: `confirmed` $\rightarrow$ `shipping` $\rightarrow$ `delivered` | Có `userToken` và `adminToken` | `200 OK` | Cả 3 bước chuyển trạng thái tuần tự thành công; ở trạng thái `delivered` không cho phép chuyển sang trạng thái khác (`FR-10`). |
| **TC-FR08-23** | State (`FR-10`: `shipping ↛ canceled` bởi User) | Chặn User tự hủy đơn hàng sau khi đơn từ `Checkout` đã chuyển sang `shipping` | 1. User `POST /api/checkout` (`pending`)<br>2. Admin chuyển đơn sang `confirmed` rồi `shipping`<br>3. User gọi `PUT /api/orders/:id/cancel` | Đơn hàng đang ở trạng thái `shipping` | `400` / `403` | Theo `FR-10`, khi đơn đã `shipping`, User không được phép tự hủy; hệ thống từ chối và giữ nguyên `status = "shipping"`. |
| **TC-FR08-24** | State (`FR-09` Coupon $\rightarrow$ `FR-08`) | Kết hợp kiểm tra áp mã giảm giá `SAVE10` (`POST /api/apply-coupon`) và thanh toán (`POST /api/checkout`) | 1. Thêm SP `4000000` vào giỏ<br>2. Gọi `POST /api/apply-coupon` với `code: "SAVE10"`, `total_amount: 4000000`, `user_id: 2`<br>3. Gọi `POST /api/checkout` hoàn tất đơn | User chưa dùng hết lượt mã `SAVE10` (`max_uses_per_user = 1`) | `200 OK` | `apply-coupon` trả `discount_amount = 400000`, `final_amount = 3600000`; kiểm chứng sự đồng bộ tổng tiền tại bước `POST /api/checkout`. |
| **TC-FR08-25** | Security (`SEC-02`) | Chặn truy cập `POST /api/checkout` khi không gửi Header `Authorization` | `POST /api/checkout` *(Không đính kèm `Authorization`)* | Không có token | `401 Unauthorized` | Từ chối thanh toán đối với người dùng chưa đăng nhập (`FR-08`, `SEC-02`), trả về JSON thông báo lỗi xác thực. |
| **TC-FR08-26** | Security (`SEC-02`) | Chặn truy cập `POST /api/checkout` khi gửi `JWT` giả mạo chữ ký hoặc hỏng định dạng | `POST /api/checkout` *(Header: `Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.fake.sig`)* | Không yêu cầu | `401` / `403` | Middleware xác thực từ chối token không hợp lệ, không tạo đơn hàng trong CSDL. |
| **TC-FR08-27** | Security (`SEC-02`) | Chặn truy cập khi dùng sai lược đồ xác thực (thiếu tiền tố `Bearer `) | `POST /api/checkout` *(Header: `Authorization: <raw_token_không_có_Bearer>`)* | Có chuỗi token nhưng truyền sai chuẩn | `401` / `403` | Từ chối request không tuân thủ chuẩn `Authorization: Bearer <token>`. |
| **TC-FR08-28** | Security (`Price Tampering` — `FR-08`) | Chống thao túng giá thanh toán: truyền `"total_amount": 1` khi mua `"MacBook Pro M3"` (`45.000.000₫`) | 1. `POST /api/cart` thêm `id=3` (`"MacBook Pro M3"`, `price=45000000`, `quantity=1`)<br>2. `POST /api/checkout` gửi `{"total_amount": 1, "shipping_address": "123 Lê Lợi"}`<br>3. Đọc đơn vừa tạo qua `GET /api/orders/my-orders` | Có `userToken` hợp lệ | `200 OK` / `201` | Theo `FR-08`, Backend bỏ qua `total_amount: 1` của client và tự tính từ giỏ hàng, đơn hàng lưu trong CSDL **bắt buộc có `total_amount === 45000000`** (lưu `1` là lỗ hổng nghiêm trọng). |
| **TC-FR08-29** | Security (`IDOR` — `SEC-02`, `SEC-06`) | Chống giả mạo chủ sở hữu đơn hàng bằng cách chèn `"user_id": 1` (Admin) vào body | `POST /api/checkout` với `{"user_id": 1, "total_amount": 4000000, "shipping_address": "123 Lê Lợi"}` bằng token của `test@eshop.com` (`id=2`) | Giỏ hàng của User `id=2` có sản phẩm | `200 OK` / `201` | Đơn hàng tạo ra bắt buộc gắn với `user_id = 2` (trích từ JWT), không gắn sang tài khoản Admin `id = 1`. |
| **TC-FR08-30** | Security (`Mass Assignment` — `FR-10`) | Chống ép trạng thái đơn hàng thành `"delivered"` ngay trong payload `POST /api/checkout` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "status": "delivered"}` | Giỏ hàng có sản phẩm | `200 OK` / `201` | Hệ thống bỏ qua trường `status` từ client, đơn hàng mới bắt buộc khởi tạo ở trạng thái `"pending"` (`FR-10`). |
| **TC-FR08-31** | Security (`SEC-05`) | Kiểm tra `Parameterized Query` khi `shipping_address` chứa ký tự nháy đơn & cú pháp SQL | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Le Loi', 'delivered'); --"}` | Giỏ hàng có sản phẩm | `200 OK` / `201` | Câu lệnh `INSERT` dùng tham số hóa lưu nguyên văn chuỗi địa chỉ, `status` vẫn là `"pending"`, không gây lỗi `500` hay sửa cột trạng thái. |
| **TC-FR08-32** | Security (`SEC-04`, `FR-18`) | Kiểm tra lưu trữ & phản hồi an toàn khi `shipping_address` chứa vector `Stored XSS` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "<script>alert('xss')</script> Quận 1"}` | Giỏ hàng có sản phẩm | `200 OK` / `201` | Lưu chuỗi qua `Parameterized Query` an toàn và phản hồi đúng chuẩn `Content-Type: application/json` (`200`/`201`), không thực thi hay trả HTML thô. |
| **TC-FR08-33** | Schema Validation | Xác thực `Checkout Response Schema` linh hoạt khóa định danh (`orderId` / `id`) | `POST /api/checkout` hợp lệ | Giỏ hàng có sản phẩm | `200 OK` / `201` | Header `Content-Type` chứa `application/json`; body khớp `Checkout Response Schema` (chứa `message` kiểu `string` và `orderId` hoặc `id` kiểu `integer >= 1`). |
| **TC-FR08-34** | Schema Validation | Xác thực `Order Entity Schema` của đơn hàng vừa tạo khi truy xuất lại từ CSDL | 1. `POST /api/checkout` thành công<br>2. `GET /api/orders/:id` | Đơn vừa tạo | `200 OK` | Đối tượng đơn hàng có đầy đủ 6 trường chuẩn của bảng `orders`: `id`, `user_id`, `total_amount`, `status` (`enum`), `shipping_address`, `created_at`. |
| **TC-FR08-35** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi `401 Unauthorized` khi thiếu Token | `POST /api/checkout` không có Token | Không yêu cầu | `401 Unauthorized` | Trả về JSON object có trường thông báo lỗi kiểu `string`, không rò rỉ `Stack Trace`. |
| **TC-FR08-36** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi `400 Bad Request` khi dữ liệu đầu vào không hợp lệ | `POST /api/checkout` khi giỏ trống hoặc thiếu địa chỉ | Có `userToken` | `400 Bad Request` | Trả về JSON object có trường thông báo lỗi rõ ràng, đúng kiểu `application/json`. |
| **TC-FR08-37** | Schema Validation | Xác thực kiểu dữ liệu số nguyên dương (`integer > 0`) của trường tiền tệ `total_amount` | `POST /api/checkout` rồi đọc lại đơn hàng | Giỏ hàng có sản phẩm | `200 OK` | Trường `total_amount` trong đơn hàng lưu trữ bắt buộc là kiểu `number` nguyên dương (`typeof === "number"`), không bị lưu thành chuỗi hay `null`. |
| **TC-FR08-38** | Schema Validation | Xác thực lược đồ mảng rỗng `[]` của `GET /api/cart` ngay sau khi `Checkout` | Gọi `GET /api/cart` sau khi `POST /api/checkout` thành công | Vừa thanh toán xong | `200 OK` | Phản hồi của `GET /api/cart` là mảng JSON hợp lệ có `length === 0`. |

---

## 6. Kết quả Rà soát & Kiểm duyệt — Audit Log (38 Ca Kiểm thử Ban đầu)

### 6.1 Thống kê Tổng hợp Kết quả Audit
| Phân loại nhãn Audit | Số lượng | Tỷ lệ (%) | Hành động xử lý |
| :--- | :---: | :---: | :--- |
| **`VALID`** | 24 | 63.2% | Giữ nguyên đưa vào bộ kiểm thử thực thi |
| **`INVALID`** | 3 | 7.9% | Viết lại kỳ vọng bám sát đặc tả Mục 4.3 và cấu trúc bảng `orders` (`TC-FR08-10, 15, 16`) |
| **`INCOMPLETE`** | 11 | 28.9% | Bổ sung `id` sản phẩm mẫu, hậu điều kiện CSDL chống đơn rác, xóa kỳ vọng nước đôi chốt chuẩn `FR-08` và Schema linh hoạt (`TC-FR08-01, 02, 04..07, 12, 13, 28, 32, 33`) |
| **Tổng cộng** | **38** | **100%** | **100% ca kiểm thử sẵn sàng thực thi tự động** |

### 6.2 Bảng Chi tiết Đánh giá Từng Ca Kiểm thử (`TC-FR08-01` → `TC-FR08-38`)

| Mã TC | Nhãn Audit | Lý do Đánh giá (Audit Reasoning) | Nội dung Hiệu chỉnh Đã Thực hiện |
| :--- | :---: | :--- | :--- |
| **TC-FR08-01** | `INCOMPLETE` | Đúng luồng chính nhưng thiếu bước đảm bảo giỏ hàng ban đầu trống trước khi thêm hàng (dễ bị cộng dồn tiền nếu chạy nối tiếp). | Bổ sung Bước 1 kiểm tra/làm sạch giỏ hàng và ghi đầy đủ JSON body `POST /api/cart` của sản phẩm `id=5`. |
| **TC-FR08-02** | `INCOMPLETE` | Chưa ghi rõ mã định danh `id=4` (`AirPods Pro 2`) và `id=5` (`Keychron Q1`) theo đúng cấu trúc `POST /api/cart` Mục 4.2. | Bổ sung chính xác `id=4` và `id=5` khớp dữ liệu `database.js`. |
| **TC-FR08-03** | `VALID` | Kiểm tra đúng điều kiện biên giỏ hàng trống (`0` sản phẩm). | Không cần sửa. |
| **TC-FR08-04** | `INCOMPLETE` | Mới kiểm tra HTTP status `400` khi `shipping_address: ""` mà thiếu bước xác minh CSDL không sinh thêm đơn hàng lỗi. | Bổ sung bước đối chiếu tổng số đơn hàng trước & sau qua `GET /api/orders/my-orders`. |
| **TC-FR08-05** | `INCOMPLETE` | Thiếu xác minh hậu điều kiện không tạo đơn hàng mới khi địa chỉ toàn khoảng trắng. | Bổ sung bước kiểm tra số lượng đơn trong `GET /api/orders/my-orders`. |
| **TC-FR08-06** | `INCOMPLETE` | Thiếu xác minh hậu điều kiện không tạo đơn hàng mới khi thiếu key `shipping_address`. | Bổ sung bước kiểm tra số lượng đơn trong `GET /api/orders/my-orders`. |
| **TC-FR08-07** | `INCOMPLETE` | Thiếu xác minh hậu điều kiện không tạo đơn hàng mới khi `shipping_address: null`. | Bổ sung bước kiểm tra số lượng đơn trong `GET /api/orders/my-orders`. |
| **TC-FR08-08** | `VALID` | Kiểm tra đúng phân vùng sai kiểu dữ liệu (`Array` thay vì `String`). | Không cần sửa. |
| **TC-FR08-09** | `VALID` | Biên độ dài hợp lệ `255` ký tự tiếng Việt đúng chuẩn. | Không cần sửa. |
| **TC-FR08-10** | `INVALID` | Áp nhầm giới hạn `255` ký tự của tên sản phẩm (`FR-15`) sang `shipping_address` (`FR-08`); thực tế đặc tả và cột `shipping_address TEXT` không giới hạn 255 ký tự. | Chuyển Expected Status từ `400 Bad Request` sang `200 OK / 201` (lưu ổn định không lỗi `500`). |
| **TC-FR08-11** | `VALID` | Kiểm tra trực diện yêu cầu tự động tính tổng tiền từ giỏ hàng của `FR-08` khi bỏ trống `total_amount`. | Cụ thể hóa sản phẩm `id=4` (`6000000`). |
| **TC-FR08-12** | `INCOMPLETE` | Bản trước viết kỳ vọng nước đôi `200 OK hoặc 400`, trong khi `FR-08` quy định rõ Backend phải bỏ qua `total_amount` từ client và tự tính lại từ giỏ hàng. | Chốt kỳ vọng đơn trị `200 OK / 201` với đơn hàng lưu trong CSDL **bắt buộc có `total_amount === 6000000`** (nếu lưu `0` là Fail). |
| **TC-FR08-13** | `INCOMPLETE` | Bản đầu gán `VALID` nhưng để kỳ vọng nước đôi `400 hoặc 200 (total=6000000)`, thiếu tính nhất quán với quy tắc tự tính tiền từ giỏ hàng của `FR-08`. | Đổi nhãn sang `INCOMPLETE` và chốt kỳ vọng đơn trị `200 OK / 201` với `total_amount === 6000000` tính tự động từ giỏ hàng. |
| **TC-FR08-14** | `VALID` | Kiểm tra hợp lệ trường hợp payload rỗng `{}`. | Không cần sửa. |
| **TC-FR08-15** | `INVALID` | Bịa đặt tham số ngoài đặc tả: Mục 4.3 `api_specification.md` không có trường `coupon_code` trong `POST /api/checkout` (mã giảm giá xử lý riêng tại `POST /api/apply-coupon` Mục 5.1). | Đổi thành kiểm tra bỏ qua thuộc tính ngoài đặc tả `coupon_code` và giữ nguyên quy tắc tính tiền chuẩn từ giỏ hàng (`4000000`). |
| **TC-FR08-16** | `INVALID` | Bịa đặt tham số ngoài đặc tả: hệ thống EShop và bảng `orders` hoàn toàn không có trường hay cột `payment_method`. | Đổi thành kiểm tra tính chịu lỗi thuộc tính lạ (`"payment_method": "COD"`), đảm bảo câu lệnh SQL không văng lỗi và lưu đúng 6 cột chuẩn. |
| **TC-FR08-17** | `VALID` | Bám sát yêu cầu *"Sau thanh toán thành công, giỏ hàng được xóa"* tại `FR-08`. | Không cần sửa. |
| **TC-FR08-18** | `VALID` | Kiểm tra chuyển tiếp trạng thái thực tế ngăn chặn đặt trùng đơn khi giỏ vừa được xóa. | Không cần sửa. |
| **TC-FR08-19** | `VALID` | Kết hợp chính xác quy tắc cộng dồn số lượng giỏ hàng (`FR-07`) với tổng tiền thanh toán (`FR-08`). | Không cần sửa. |
| **TC-FR08-20** | `VALID` | Kiểm tra trạng thái khởi đầu `"pending"` của đơn hàng mới tạo theo `FR-10` & `FR-11`. | Không cần sửa. |
| **TC-FR08-21** | `VALID` | Kiểm tra nhánh chuyển trạng thái `pending → canceled` và tính chất trạng thái kết thúc theo `FR-10`. | Không cần sửa. |
| **TC-FR08-22** | `VALID` | Bao phủ đầy đủ đường đi chính của máy trạng thái đơn hàng `FR-10` (`pending → confirmed → shipping → delivered`). | Không cần sửa. |
| **TC-FR08-23** | `VALID` | Kiểm tra đúng ràng buộc nghiệp vụ `FR-10`: chặn User tự hủy khi đơn đã chuyển sang `shipping`. | Không cần sửa. |
| **TC-FR08-24** | `VALID` | Kiểm tra đúng luồng tích hợp giữa `POST /api/apply-coupon` (Mục 5.1) và `POST /api/checkout` (Mục 4.3). | Bổ sung rõ `"user_id": 2` theo Mục 5.1. |
| **TC-FR08-25** | `VALID` | Kiểm tra bắt buộc xác thực theo `SEC-02` và `FR-08`. | Không cần sửa. |
| **TC-FR08-26** | `VALID` | Kiểm tra xác thực chữ ký JWT hợp lệ theo `SEC-02`. | Không cần sửa. |
| **TC-FR08-27** | `VALID` | Kiểm tra định dạng chuẩn của header `Authorization: Bearer <token>`. | Không cần sửa. |
| **TC-FR08-28** | `INCOMPLETE` | Ca kiểm thử `Price Tampering` trọng tâm nhưng bản trước để `200 OK hoặc 400`; cần chốt cứng theo `FR-08` và đọc ngược CSDL. | Chốt Expected Status `200 OK / 201` và truy vấn lại đơn hàng khẳng định `total_amount === 45000000` cho `"MacBook Pro M3"` (`id=3`). |
| **TC-FR08-29** | `VALID` | Kiểm tra `IDOR` chèn `user_id` người khác rất sát thực tế. | Không cần sửa. |
| **TC-FR08-30** | `VALID` | Kiểm tra `Mass Assignment` chống nhảy cóc sang `delivered` ngay lúc tạo đơn. | Không cần sửa. |
| **TC-FR08-31** | `VALID` | Kiểm tra trực diện `SEC-05` trên câu lệnh `INSERT INTO orders`. | Không cần sửa. |
| **TC-FR08-32** | `INCOMPLETE` | Bản đầu để mở `200 OK / 400`; thực tế `SEC-04` yêu cầu escape khi hiển thị còn API lưu trữ địa chỉ bình thường dưới dạng `application/json`. | Đổi nhãn sang `INCOMPLETE` và chốt kỳ vọng `200 OK / 201` với `Content-Type: application/json`. |
| **TC-FR08-33** | `INCOMPLETE` | Mục 4.3 `api_specification.md` không ghi mẫu JSON phản hồi nên việc ép cứng duy nhất tên trường `"orderId"` có nguy cơ báo lỗi giả nếu API trả `"id"`. | Cập nhật `Checkout Response Schema` dùng `anyOf` chấp nhận `"orderId"` hoặc `"id"` kiểu số nguyên dương. |
| **TC-FR08-34** | `VALID` | Khớp 100% với 6 cột của bảng `orders` trong `backend/database.js`. | Không cần sửa. |
| **TC-FR08-35** | `VALID` | Kiểm tra chuẩn lược đồ lỗi xác thực `401` không rò rỉ thông tin nội bộ. | Không cần sửa. |
| **TC-FR08-36** | `VALID` | Kiểm tra chuẩn lược đồ lỗi đầu vào `400`. | Không cần sửa. |
| **TC-FR08-37** | `VALID` | Đảm bảo tính toàn vẹn kiểu số nguyên cho giá trị tiền tệ. | Không cần sửa. |
| **TC-FR08-38** | `VALID` | Xác thực chặt chẽ cấu trúc mảng rỗng `[]` của giỏ hàng sau thanh toán. | Không cần sửa. |

### 6.3 Ghi chú Đối chiếu Giữa Gợi ý Của AI và Quyết định Kiểm duyệt Của Sinh viên
- **Hiệu chỉnh các kỳ vọng nước đôi mà AI từng gán `VALID` hoặc sửa nửa vời:** Ở bước Audit đầu tiên (Turn #11–#12), AI vẫn giữ kỳ vọng nước đôi `"200 OK hoặc 400"` tại `TC-FR08-12`, `TC-FR08-13` (đánh nhãn `VALID`), `TC-FR08-28` và `TC-FR08-32` (đánh nhãn `VALID`). Khi rà soát đối chiếu lại câu chữ nguyên gốc của `FR-08` trong `README.md` (*"Tổng tiền thanh toán được tính tự động từ giỏ hàng... Backend phải tự tính lại tổng tiền; không chấp nhận giá trị `total_amount` do client gửi lên"*), sinh viên xác định rằng khi giỏ hàng và địa chỉ hợp lệ thì API bắt buộc bỏ qua `total_amount` của client để tạo đơn `200 OK / 201` với tổng tiền đúng của giỏ hàng, chứ không phải vừa `200` vừa `400`. Do đó, sinh viên đã chuyển `TC-FR08-13` và `TC-FR08-32` từ `VALID` sang `INCOMPLETE`, đồng thời chốt tiêu chí đơn trị cho cả `TC-FR08-12, 13, 28, 32`.

---

## 7. Danh sách Ca Kiểm thử Mở rộng — 16 Ca (`TC-FR08-39` → `TC-FR08-54`)

> **Minh bạch nguồn gốc thiết kế các ca mở rộng (Tuân thủ Mục 6.3 & Mục 9):**
> - **Đợt 1 (`TC-FR08-39` → `TC-FR08-44` — 6 ca):** Kịch bản mở rộng do AI đề xuất sau bước Audit ban đầu (Turn #12–#13), được sinh viên rà soát và chuẩn hóa tiêu chí đơn trị.
> - **Đợt 2 (`TC-FR08-45` → `TC-FR08-49` — 5 ca):** Kịch bản mở rộng chuyên sâu do AI hỗ trợ tổng hợp ở giai đoạn hoàn thiện kỹ thuật (Turn #24), được sinh viên chuẩn hóa lại tiêu chí kỳ vọng đơn trị.
> - **Đợt 3 (`TC-FR08-50` → `TC-FR08-54` — 5 ca):** Nhóm 5 ca kiểm thử do sinh viên trực tiếp lựa chọn từ quá trình rà soát mã nguồn `server.js` (`B1, B2, B3, B4, B7` — tập trung vào lỗ hổng `Broken RBAC` tự duyệt đơn lên `delivered`, lộ toàn bộ đơn hàng trên `/api/admin/orders`, ép kiểu `Boolean/Float` trong `total_amount`, đặt hàng sản phẩm ma `id=999999` và chuỗi khóa tài khoản `FR-02` $\rightarrow$ `FR-08`).

### 7.1 Bảng Đặc tả Ca Kiểm thử Mở rộng (`TC-FR08-39` → `TC-FR08-54`)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR08-39** | Security (`Indirect Price Spoofing` — `FR-08`, `SEC-06`) | Thao túng giá thanh toán gián tiếp 2 bước thông qua trường `price` của `POST /api/cart` | 1. `POST /api/cart` gửi `{"id": 3, "name": "MacBook Pro M3", "price": 1000, "quantity": 1}` (giá thực trong bảng `products` là `45000000`)<br>2. `POST /api/checkout` gửi `{"total_amount": 1000, "shipping_address": "123 Lê Lợi"}`<br>3. Đọc đơn vừa tạo qua `GET /api/orders/:id` | Có `userToken` hợp lệ, giỏ hàng ban đầu trống | `200 OK` / `201` | Theo `FR-08`, Backend phải tra cứu đơn giá gốc từ bảng `products` và lưu đơn hàng với **`total_amount === 45000000`**, tuyệt đối không lưu theo `price = 1000` từ giỏ hàng. |
| **TC-FR08-40** | State + Concurrency (`Duplicate Order Prevention`) | Gửi đồng thời (song song) 2 request `POST /api/checkout` trên cùng một giỏ hàng để kiểm tra chống nhân đôi đơn | 1. Thêm 1 SP `id=5` (`4000000`) vào giỏ của User độc lập<br>2. Gửi song song 2 request `POST /api/checkout` tại cùng thời điểm<br>3. Đếm số đơn hàng mới sinh ra trong `GET /api/orders/my-orders` | Có `userToken` hợp lệ | Tối đa 1 đơn thành công (`orders.length === 1`) | Chỉ tạo tối đa **1 đơn hàng** duy nhất từ 1 giỏ hàng. *(Lưu ý phân tích nguyên nhân gốc: trên SUT hiện tại cả 2 request đều tạo đơn do thiếu hẳn bước xóa giỏ hàng `BUG-M3-07`, nên giả thuyết `TOCTOU Race Condition` thực sự chưa thể tách biệt kiểm chứng cho tới khi giỏ hàng được làm rỗng).* |
| **TC-FR08-41** | Cross-Actor State (`FR-15` $\rightarrow$ `FR-08`) | Thanh toán khi sản phẩm nằm trong giỏ hàng vừa bị Admin xóa khỏi CSDL (`Stale Cart Item`) | 1. Admin gọi `POST /api/products` tạo SP tạm `id=X`<br>2. User gọi `POST /api/cart` thêm SP `id=X` vào giỏ<br>3. Admin gọi `DELETE /api/products/X`<br>4. User gọi `POST /api/checkout` | Có `adminToken` và `userToken` | `400` / `404` / `409` | Hệ thống phát hiện sản phẩm `id=X` trong giỏ không còn tồn tại trong bảng `products` và từ chối tạo đơn hàng cho sản phẩm đã bị xóa. |
| **TC-FR08-42** | Security + State (`Multi-User Isolation & Order IDOR` — `FR-08`, `FR-11`, `SEC-02`) | Cô lập giỏ hàng giữa 2 User khi 1 người `Checkout` và chống `IDOR` truy cập/hủy đơn của người khác | 1. Đăng ký/đăng nhập thêm User B; cả User A (`test@eshop.com`) và User B đều thêm hàng vào giỏ<br>2. User A gọi `POST /api/checkout` tạo đơn `orderA`<br>3. User B gọi `GET /api/cart` kiểm tra giỏ của mình<br>4. User B gọi `GET /api/orders/:orderA` và `PUT /api/orders/:orderA/cancel` | Có `tokenUserA` và `tokenUserB` | Bước 3: `200` (còn hàng)<br>Bước 4: `403` / `404` | Việc User A `Checkout` không được làm mất giỏ hàng của User B; đồng thời User B bị chặn xem chi tiết hoặc hủy đơn hàng `orderA` của User A (`FR-11`). |
| **TC-FR08-43** | Security + Logic (`Negative Quantity Offset` — `FR-06` $\rightarrow$ `FR-08`) | Bơm sản phẩm có `quantity` âm (`-1`) vào giỏ hàng để cấn trừ làm giảm tổng tiền `Checkout` | 1. `POST /api/cart` thêm `id=4` (`price=6000000`, `quantity=1`)<br>2. `POST /api/cart` thêm `id=5` (`price=4000000`, `quantity=-1`)<br>3. `POST /api/checkout` | Có `userToken` hợp lệ | `400 Bad Request` | Hệ thống từ chối số lượng âm ngay từ giỏ hàng hoặc tại `Checkout`; tuyệt đối không để `quantity = -1` cấn trừ làm tụt tổng đơn từ `6.000.000₫` xuống `2.000.000₫`. |
| **TC-FR08-44** | Cross-Pool State (`FR-08` $\rightarrow$ `FR-10` $\rightarrow$ `FR-13`) | Kiểm chứng đơn hàng từ `Checkout` ở trạng thái `pending` và `canceled` không bị cộng khống vào doanh thu `delivered` | 1. Admin gọi `GET /api/admin/orders` đo tổng doanh thu các đơn `delivered` ban đầu (`revBefore`)<br>2. User gọi `POST /api/checkout` tạo 1 đơn giữ ở `pending` và 1 đơn gọi `PUT /api/orders/:id/cancel` chuyển sang `canceled`<br>3. Admin gọi lại `GET /api/admin/orders` đo tổng doanh thu `delivered` (`revAfter`) | Có `userToken` và `adminToken` | `200 OK` | Cả 2 đơn mới tồn tại đúng trạng thái `"pending"` và `"canceled"`; tổng doanh thu các đơn `"delivered"` giữ nguyên tuyệt đối (`revAfter === revBefore` theo `FR-13`). |
| **TC-FR08-45** | Engine Edge (`SQLite Dynamic Type Affinity` — `FR-08`) | Truyền chuỗi văn bản `"bon_trieu_dong"` vào trường số nguyên `total_amount` khi `Checkout` | 1. User thêm SP `id=5` (`4000000`) vào giỏ<br>2. Gọi `POST /api/checkout` với `{"total_amount": "bon_trieu_dong", "shipping_address": "123 Lê Lợi"}`<br>3. Đọc lại đơn qua `GET /api/orders/:id` | Có `userToken` hợp lệ | `400 Bad Request` | Tầng validation đầu vào từ chối kiểu chuỗi phi số trên trường số `total_amount` với `400 Bad Request`, tuyệt đối không để `SQLite Dynamic Typing` lưu chuỗi `"bon_trieu_dong"` vào cột `INTEGER`. |
| **TC-FR08-46** | Boundary Cross-API (`Zero-Quantity Cart Item` — `FR-06` $\rightarrow$ `FR-08`) | Thanh toán khi giỏ hàng chỉ chứa phần tử có số lượng `quantity = 0` | 1. User mới gọi `POST /api/cart` thêm `id=5` với `quantity: 0`<br>2. Gọi `POST /api/checkout` | Có `userToken` của tài khoản mới | `400 Bad Request` | Hệ thống từ chối thanh toán giỏ hàng có tổng số lượng sản phẩm thực tế bằng `0` (`FR-06` yêu cầu `quantity >= 1`). |
| **TC-FR08-47** | Security + State (`Deleted User Stale JWT` — `FR-12` $\rightarrow$ `FR-08`) | Dùng `JWT Token` còn hạn của tài khoản vừa bị Admin xóa khỏi CSDL để gọi `POST /api/checkout` | 1. Đăng ký & đăng nhập User tạm (`id = U_del`, lưu `tokenDel`)<br>2. Admin gọi `DELETE /api/admin/users/U_del`<br>3. Gọi `POST /api/checkout` bằng `tokenDel` | Có `adminToken` hợp lệ | `401` / `403` / `404` | Hệ thống kiểm tra sự tồn tại thực tế của `user_id` trong bảng `users` (hoặc khóa ngoại) và từ chối tạo đơn hàng mồ côi cho tài khoản đã bị xóa. |
| **TC-FR08-48** | Protocol Robustness (`Malformed JSON Payload`) | Gửi chuỗi JSON bị cắt cụt sai cú pháp đến `POST /api/checkout` | Gửi raw body `{"total_amount": 4000000, "shipping_address":` kèm `Content-Type: application/json` và đối chiếu số đơn trong `my-orders` | Có `userToken` hợp lệ | `400 Bad Request` | Middleware parse JSON trả `400 Bad Request` an toàn, không làm sập server Node.js và không phát sinh thêm đơn hàng nào trong CSDL. |
| **TC-FR08-49** | Cross-Pool Immutability (`Historical Order Price` — `FR-15` $\rightarrow$ `FR-08`) | Kiểm chứng tổng tiền của đơn hàng đã đặt không bị biến đổi ngược khi Admin tăng giá sản phẩm gốc | 1. User đặt đơn với SP `id=5` giá `4000000` (`orderId = H`)<br>2. Admin gọi `PUT /api/products/5` đổi giá thành `9000000`<br>3. Kiểm tra `GET /api/orders/H` *(sau đó khôi phục giá SP `id=5` về `4000000`)* | Có `userToken` và `adminToken` | `200 OK` | Đơn hàng lịch sử `H` giữ nguyên bất biến `total_amount === 4000000`, độc lập với thay đổi giá về sau của danh mục sản phẩm. |
| **TC-FR08-50** | Security + State (`Self-Approve Order RBAC` — `FR-10`, `FR-12`, `SEC-03`) | Chặn khách hàng thường (`role = 'user'`) tự gọi `PUT /api/admin/orders/:id/status` để tự duyệt đơn vừa `Checkout` của mình lên `confirmed` | 1. User A gọi `POST /api/checkout` tạo đơn `orderId = O_50` (`status = pending`)<br>2. Chính User A dùng `userToken` gọi `PUT /api/admin/orders/O_50/status` truyền `{"status": "confirmed"}` | Đã đăng nhập tài khoản `role = 'user'` | `403 Forbidden` (Bước 2) | Chỉ Admin mới được chuyển trạng thái đơn hàng (`FR-10`, `FR-12`, `SEC-03`); Bước 2 bắt buộc bị chặn `403 Forbidden` và đơn `O_50` giữ nguyên `status === "pending"`. |
| **TC-FR08-51** | Security (`Admin Orders Mass Exposure RBAC` — `FR-11`, `FR-12`, `SEC-03`) | Chặn tài khoản User B (`role = 'user'`) gọi `GET /api/admin/orders` đọc toàn bộ danh sách đơn hàng vừa `Checkout` của hệ thống | 1. User A đặt đơn qua `POST /api/checkout`<br>2. User B dùng `userTokenB` (`role = 'user'`) gọi `GET /api/admin/orders` | Có `userToken` và `userTokenB` | `403 Forbidden` (Bước 2) | Endpoint `/api/admin/orders` bắt buộc kiểm tra `role === 'admin'` và từ chối User B với `403 Forbidden`, không làm lộ toàn bộ đơn hàng và địa chỉ của các khách hàng khác. |
| **TC-FR08-52** | Engine Edge (`Boolean & Float Coercion` — `FR-08`) | Kiểm chứng chống ép kiểu `Boolean` (`true` $\rightarrow$ `1`) và số thực lẻ (`4000000.75`) trên `total_amount` khi `POST /api/checkout` | 1. User mới thêm SP `id=5` (`price: 4000000`, `quantity: 1`) vào giỏ<br>2. Gọi `POST /api/checkout` lần lượt với `"total_amount": true` và `"total_amount": 4000000.75` | Có `userToken` hợp lệ | `400 Bad Request` | Server từ chối kiểu dữ liệu `boolean` và số thập phân lẻ đối với tiền tệ VNĐ (`400 Bad Request`), tuyệt đối không để SQLite ép `true` thành đơn giá `1₫` hoặc lưu số thực `4000000.75`. |
| **TC-FR08-53** | State + Referential Integrity (`Phantom Product ID` — `FR-07` $\rightarrow$ `FR-08`) | Từ chối `Checkout` khi giỏ hàng chứa mã sản phẩm giả định chưa từng tồn tại trong bảng `products` (`id = 999999`) | 1. User mới gọi `POST /api/cart` truyền `{"id": 999999, "name": "PhantomItem", "price": 500000, "quantity": 1}`<br>2. Gọi `POST /api/checkout` với `{"total_amount": 500000, "shipping_address": "123 Lê Lợi"}` | Không có sản phẩm `id = 999999` trong DB | `400` / `404` | Backend đối chiếu bảng `products`, phát hiện `id = 999999` không tồn tại và từ chối tạo đơn hàng cho mặt hàng ảo (`400` hoặc `404`). |
| **TC-FR08-54** | Cross-Pool Security + State (`Account Lockout Threshold` — `FR-02` $\rightarrow$ `FR-08`) | Kiểm chứng ngưỡng khóa tài khoản đúng sau 3 lần đăng nhập sai (`FR-02`): sai 2 lần vẫn đăng nhập & `Checkout` được, sai đủ 3 lần mới khóa | 1. Đăng ký User tạm `U_lock`<br>2. Gọi `POST /api/login` sai mật khẩu **đúng 2 lần**<br>3. Lần thứ 3 nhập **đúng** mật khẩu của `U_lock`, lấy token thêm SP `id=5` vào giỏ và gọi `POST /api/checkout` | Theo `FR-02`: chỉ khóa khi sai từ **3 lần trở lên** liên tiếp | `200 OK` (Đăng nhập lần 3 & `Checkout` thành công) | Bộ đếm mỗi lần sai chỉ tăng `+1` (`login_attempts = 2 < 3`), nên lần thứ 3 đăng nhập đúng mật khẩu phải thành công (`200 OK`, không bị khóa sớm ở lần sai thứ 2) và hoàn tất `Checkout` bình thường. |

---

### 7.2 Phân tích Nguyên nhân Giai đoạn Sinh Ban đầu Bỏ sót 16 Ca Kiểm thử Trên

| Mã TC | Phân loại nguyên nhân | Giải thích chi tiết |
| :--- | :--- | :--- |
| **TC-FR08-39** | **Đặc tính liên kết dữ liệu liên API (`Multi-Step Trust Boundary`)** | Khi phân tích bảo mật `FR-08`, giai đoạn đầu chỉ kiểm tra tham số `total_amount` trực tiếp trên `/api/checkout` mà ngầm tin cậy dữ liệu nằm sẵn trong giỏ hàng, bỏ qua thực tế rằng `POST /api/cart` (Mục 4.2) cho phép client tự gửi trường `price` vào giỏ. |
| **TC-FR08-40** | **Giới hạn mô hình với kịch bản gửi trùng đồng thời (`Concurrent / Rapid Double Submit`)** | Mô hình sinh ca kiểm thử theo luồng tuần tự từng bước một (`TC-FR08-18`), thiếu kịch bản bắn đồng thời 2 request `POST /api/checkout` để kiểm tra tính nguyên tử của thao tác tạo đơn & xóa giỏ. |
| **TC-FR08-41** | **Tương tác trạng thái đa tác nhân (`Cross-Actor Mutation`)** | Sơ đồ trạng thái ban đầu chỉ xét hành động của một mình `User` trên giỏ hàng, bỏ sót kịch bản `Admin` thay đổi/xóa thực thể gốc (`Product`) trong khoảng thời gian giữa lúc thêm vào giỏ và lúc bấm thanh toán. |
| **TC-FR08-42** | **Đóng khung ngữ cảnh một người dùng (`Single-Tenant Bias`)** | Các ca kiểm thử mặc định chỉ sử dụng một tài khoản `test@eshop.com`, do đó không phát hiện được nguy cơ dùng chung biến giỏ hàng toàn cục trên bộ nhớ server hoặc lỗ hổng `IDOR` đọc/hủy đơn chéo giữa hai khách hàng. |
| **TC-FR08-43** | **Phân mảnh ràng buộc giữa các mục đặc tả (`FR-06` vs `FR-08`)** | Ràng buộc `quantity >= 1` được ghi ở `FR-06` thay vì lặp lại ở `FR-08`, khiến bước sinh test cho `POST /api/checkout` chỉ thử truyền `total_amount < 0` mà quên kịch bản lợi dụng `quantity < 0` để khấu trừ tiền hợp lệ. |
| **TC-FR08-44** | **Phạm vi Prompt giới hạn trong một Pool nghiệp vụ** | Do prompt tập trung vào `Pool B` (`Cart & Checkout`), giai đoạn đầu chưa nối dài kiểm chứng sang quy tắc hạch toán doanh thu theo trạng thái đơn hàng tại `Pool C` (`FR-13`). |
| **TC-FR08-45** | **Giả định kiểu cột số nguyên chặt kiểu của RDBMS truyền thống** | Mô hình mặc định cột `total_amount INTEGER` sẽ tự chặn chuỗi chữ, bỏ qua cơ chế `Dynamic Type Affinity` của SQLite cho phép lưu nguyên chuỗi `"bon_trieu_dong"` vào cột số. |
| **TC-FR08-46** | **Tách rời biên số lượng `0` và âm giữa `FR-06` và `FR-08`** | Kịch bản `TC-43` mới xét số âm cấn trừ tiền mà chưa xét trường hợp giỏ hàng có phần tử nhưng `quantity = 0`. |
| **TC-FR08-47** | **Giả định `JWT` đồng bộ tức thời với vòng đời bản ghi `users`** | Kiểm thử xác thực thông thường chỉ xét token giả/thiếu token, bỏ sót trạng thái `Stateless JWT` vẫn còn hạn sau khi Admin gọi `DELETE /api/admin/users/:id` trên CSDL tắt `PRAGMA foreign_keys`. |
| **TC-FR08-48** | **Luôn sinh JSON hợp lệ về mặt cú pháp** | Các mẫu test do LLM sinh thường là đối tượng JSON hợp lệ (`{}`, `null`), hiếm khi kiểm tra chuỗi JSON bị gãy cú pháp ở tầng HTTP transport. |
| **TC-FR08-49** | **Thiếu kiểm chứng tính bất biến dữ liệu lịch sử liên phân hệ** | Chưa kiểm tra tác động ngược của thao tác cập nhật giá sản phẩm (`FR-15`) lên các hóa đơn đã chốt trước đó (`FR-08`, `FR-11`). |
| **TC-FR08-50** | **Mặc định dùng `adminToken` khi kiểm thử chuyển trạng thái đơn hàng `FR-10`** | Ở `TC-FR08-22`, các bước gọi `PUT /api/admin/orders/:id/status` đều truyền sẵn `adminToken` nên không phát hiện được `server.js:525` bỏ quên kiểm tra `req.user.role === 'admin'`, cho phép khách tự duyệt đơn của chính mình. |
| **TC-FR08-51** | **Chỉ kiểm tra `IDOR` từng đơn lẻ mà quên endpoint liệt kê hàng loạt của Admin** | `TC-FR08-42` mới kiểm tra `GET /api/orders/:id`, chưa kiểm tra `GET /api/admin/orders` (`server.js:510`) cũng thiếu kiểm tra `role === 'admin'` làm lộ một lúc toàn bộ đơn hàng hệ thống. |
| **TC-FR08-52** | **Chưa xét ép kiểu ngầm định của SQLite đối với `Boolean` và `Float`** | Trong SQLite, giá trị JSON `true` được driver tự động bind thành số nguyên `1` (biến đơn `4.000.000₫` thành `1₫`) và số thực `4000000.75` lưu nguyên phần lẻ vào cột `INTEGER`. |
| **TC-FR08-53** | **Tách biệt giữa sản phẩm bị xóa (`Stale`) và sản phẩm ma chưa từng tồn tại (`Phantom`)** | Do `userCarts` lưu mảng JSON thô trên RAM (`server.js:293`), client có thể truyền một `id: 999999` hoàn toàn bịa đặt ngay từ đầu mà không cần sản phẩm từng tồn tại trước đó. |
| **TC-FR08-54** | **Thiếu kiểm thử luồng tích hợp Xác thực khóa tài khoản (`FR-02`) trước khi `Checkout` (`FR-08`)** | Đọc trực tiếp `server.js:54` mới phát hiện lỗi lập trình `newAttempts = user.login_attempts + 2` làm tài khoản bị khóa oan ngay sau lần nhập sai thứ 2 và chặn luồng mua hàng hợp lệ. |
