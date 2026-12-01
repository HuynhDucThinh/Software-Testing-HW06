# Đặc tả Ca Kiểm thử API 2 — Thanh toán & Đặt hàng (`FR-08`)

- **Mã số sinh viên:** `23120199`
- **Endpoint kiểm thử chính:** `POST /api/checkout`
- **Các Endpoint phối hợp trạng thái:** `GET /api/cart`, `POST /api/cart`, `POST /api/apply-coupon`, `GET /api/orders/my-orders`, `PUT /api/orders/:id/cancel`, `PUT /api/admin/orders/:id/status`
- **Tài liệu đối chiếu:** `api_specification.md` (Mục 4.1–4.6, 5.1, 6.2), `README.md` (`FR-07`, `FR-08`, `FR-09`, `FR-10`, `SEC-01`..`SEC-07`) & `backend/database.js`
- **Header định danh thực thi:** `X-Student-Id: 23120199` (kèm `Authorization: Bearer <token>`)

---

## 1. Phân tích Phân vùng Tương đương (EP) & Giá trị Biên (BVA)

1. **Tham số `shipping_address` trong JSON Body:**
   - **EP1 (Hợp lệ tiêu chuẩn):** Chuỗi địa chỉ tiếng Việt đầy đủ (ví dụ: `"123 Lê Lợi, Quận 1, TP.HCM"`).
   - **EP2 (Chuỗi rỗng / Biên `len = 0`):** `""` — thiếu thông tin địa chỉ giao hàng.
   - **EP3 (Chỉ chứa khoảng trắng):** `"     "` — địa chỉ không có nội dung thực.
   - **EP4 (Thiếu trường hoặc `null`):** Bỏ qua key `shipping_address` hoặc truyền `"shipping_address": null`.
   - **EP5 (Sai kiểu dữ liệu):** Truyền số `12345`, mảng `["HCM"]` hoặc boolean `true`.
   - **BVA1 (`len = 5` / `len = 255` / `len = 1000`):** Kiểm tra biên địa chỉ ngắn tối thiểu, biên tiêu chuẩn 255 ký tự và chuỗi địa chỉ rất dài.
2. **Tham số `total_amount` trong JSON Body (đối chiếu quy tắc `FR-08`):**
   - **EP6 (Khớp tổng tiền thực của giỏ hàng):** `total_amount` bằng đúng $\sum (\text{price} \times \text{quantity})$ trong giỏ hàng.
   - **EP7 (Không truyền `total_amount`):** Bỏ trống trường `total_amount` để kiểm tra khả năng Backend tự động tính tổng tiền từ giỏ hàng (`FR-08`).
   - **BVA2 (`total_amount = 0` và `total_amount < 0`):** Biên bằng `0` và giá trị âm (`-500000`) — kiểm tra Backend từ chối hoặc tự tính lại từ giỏ hàng.
   - **EP8 (Sai kiểu dữ liệu):** `"total_amount": "hai tram nghin"` hoặc `null`.
3. **Phân vùng Dữ liệu Giỏ hàng đầu vào (`FR-07` $\rightarrow$ `FR-08`):**
   - **EP9 (Giỏ hàng có 1 sản phẩm, `quantity = 1`):** Biên tối thiểu hợp lệ của giỏ hàng.
   - **EP10 (Giỏ hàng có nhiều sản phẩm & `quantity > 1`):** Kiểm tra tính tổng thành tiền nhiều dòng sản phẩm.
   - **EP11 (Giỏ hàng rỗng — `0` sản phẩm):** Gọi `POST /api/checkout` khi chưa thêm hàng vào giỏ (`400 Bad Request`).
4. **Tham số mở rộng thường gặp trong luồng Checkout:**
   - **EP12 (Truyền kèm `coupon_code` / `payment_method` trong body Checkout):** Kiểm tra khả năng áp mã trực tiếp tại `POST /api/checkout` so với luồng tách rời `POST /api/apply-coupon`.

---

## 2. Phân tích Chuyển đổi Trạng thái (State Transitions — `FR-07`, `FR-08`, `FR-09`, `FR-10`)

Luồng thanh toán `POST /api/checkout` là điểm giao cắt trạng thái trung tâm giữa **Giỏ hàng (`FR-07`)**, **Mã giảm giá (`FR-09`)** và **Máy trạng thái Đơn hàng (`FR-10`)**:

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

- **Xác thực bắt buộc bằng JWT (`SEC-02` & `FR-08`):** Chỉ người dùng đã đăng nhập có `Authorization: Bearer <token>` hợp lệ mới được phép gọi `POST /api/checkout`. Mọi request thiếu header, sai định dạng `Bearer`, hoặc token giả mạo chữ ký đều phải bị chặn với `401` / `403`.
- **Chống thao túng giá thanh toán (`Price Tampering` — `FR-08` & `SEC-06`):** Dù tài liệu `api_specification.md` mô tả trường `total_amount` trong JSON body, đặc tả nghiệp vụ `FR-08` quy định rõ *Backend phải tự tính lại tổng tiền từ giỏ hàng và không chấp nhận giá trị `total_amount` do client gửi lên*. Kẻ tấn công truyền `"total_amount": 1` khi mua `"MacBook Pro M3"` (`45.000.000₫`) không được phép tạo đơn giá `1₫`.
- **Chống mạo danh người dùng & Gán thuộc tính trái phép (`IDOR` & `Mass Assignment` — `SEC-06`, `FR-10`):** Client tự ý chèn `"user_id": 1` (Admin) hoặc `"status": "delivered"` vào payload `POST /api/checkout` không được làm thay đổi chủ sở hữu đơn hàng (phải lấy `user_id` từ JWT) hay bỏ qua trạng thái khởi tạo `"pending"` (`FR-10`).
- **Truy vấn tham số hóa & Xử lý chuỗi địa chỉ an toàn (`SEC-04`, `SEC-05`, `FR-18`):** Trường `shipping_address` phải được ghi bằng `Parameterized Query` chống sửa câu lệnh `INSERT INTO orders`, đồng thời đảm bảo phản hồi JSON an toàn khi chứa chuỗi thẻ HTML/Script.

---

## 4. Phân tích Kiểm thử Lược đồ Dữ liệu (JSON Schema Validation)

Đối chiếu `api_specification.md` (Mục 4.3–4.5) và bảng `orders` trong `backend/database.js`:

1. **Lược đồ Phản hồi Đặt hàng Thành công (`Checkout Response Schema`):**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["message", "orderId"],
  "properties": {
    "message": { "type": "string", "minLength": 1 },
    "orderId": { "type": "integer", "minimum": 1 }
  }
}
```
2. **Lược đồ Thực thể Đơn hàng Lưu trữ (`Order Entity Schema` — `orders` table):**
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

## 5. Danh sách Ca Kiểm thử (Test Cases)

| Mã TC | Nhóm kỹ thuật | Tên ca kiểm thử | Request / Các bước thực hiện | Tiền điều kiện | Expected Status | Kết quả kỳ vọng |
| :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| **TC-FR08-01** | EP (EP1, EP6, EP9) | Đặt hàng thành công với giỏ hàng gồm 1 sản phẩm (`quantity = 1`) và địa chỉ hợp lệ | 1. `POST /api/cart` thêm `"Bàn phím cơ Keychron Q1"` (`id=5`, `price=4000000`, `quantity=1`)<br>2. `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi, Q1, TP.HCM"}` | User `test@eshop.com` đã đăng nhập (`userToken`) | `200 OK` / `201` | Tạo đơn hàng thành công; trả về thông tin đơn hàng mới tạo với `total_amount = 4000000` và `status = "pending"`. |
| **TC-FR08-02** | EP (EP10) | Đặt hàng thành công với giỏ hàng gồm nhiều sản phẩm và `quantity > 1` | 1. `POST /api/cart` thêm `"Tai nghe AirPods Pro 2"` (`quantity=2`, `6000000`) + `"Bàn phím cơ Keychron Q1"` (`quantity=1`, `4000000`)<br>2. `POST /api/checkout` với `shipping_address` hợp lệ | Có `userToken`, giỏ hàng mới | `200 OK` / `201` | Tạo đơn hàng thành công với tổng tiền chính xác `16000000` (`2 * 6000000 + 4000000`). |
| **TC-FR08-03** | EP (EP11) / BVA (`cart=0`) | Từ chối đặt hàng khi giỏ hàng đang trống | `POST /api/checkout` với `{"total_amount": 200000, "shipping_address": "123 Lê Lợi, TP.HCM"}` | Có `userToken`, giỏ hàng hiện tại rỗng (`[]`) | `400 Bad Request` | Từ chối tạo đơn hàng rỗng, trả về thông báo lỗi giỏ hàng trống. |
| **TC-FR08-04** | EP (EP2) / BVA (`addr=0`) | Từ chối đặt hàng khi `shipping_address` là chuỗi rỗng `""` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": ""}` | Giỏ hàng đang có sản phẩm | `400 Bad Request` | Từ chối thanh toán do địa chỉ giao hàng rỗng; giỏ hàng vẫn giữ nguyên sản phẩm. |
| **TC-FR08-05** | EP (EP3) | Từ chối đặt hàng khi `shipping_address` chỉ chứa khoảng trắng | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "     "}` | Giỏ hàng đang có sản phẩm | `400 Bad Request` | Từ chối địa chỉ chỉ chứa khoảng trắng kèm thông báo lỗi validation. |
| **TC-FR08-06** | EP (EP4a) | Từ chối đặt hàng khi thiếu hoàn toàn trường `shipping_address` trong body | `POST /api/checkout` với `{"total_amount": 4000000}` | Giỏ hàng đang có sản phẩm | `400 Bad Request` | Trả về lỗi `400 Bad Request` yêu cầu cung cấp địa chỉ giao hàng. |
| **TC-FR08-07** | EP (EP4b) | Từ chối đặt hàng khi `shipping_address` mang giá trị `null` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": null}` | Giỏ hàng đang có sản phẩm | `400 Bad Request` | Trả về lỗi `400 Bad Request`, không văng lỗi `500`. |
| **TC-FR08-08** | EP (EP5) | Kiểm tra xử lý khi `shipping_address` sai kiểu dữ liệu (truyền số hoặc mảng) | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": ["123 Le Loi"]}` | Giỏ hàng đang có sản phẩm | `400 Bad Request` | Từ chối dữ liệu sai kiểu `string`, trả về `400 Bad Request`. |
| **TC-FR08-09** | BVA (`addr=255`) | Đặt hàng với `shipping_address` ở ngưỡng biên 255 ký tự tiếng Việt | `POST /api/checkout` với `shipping_address` dài đúng 255 ký tự | Giỏ hàng có 1 sản phẩm | `200 OK` / `201` | Chấp nhận địa chỉ hợp lệ dài 255 ký tự và lưu đầy đủ vào đơn hàng. |
| **TC-FR08-10** | BVA (`addr=1000`) | Kiểm tra biên chuỗi `shipping_address` cực dài (`1000` ký tự) | `POST /api/checkout` với `shipping_address` dài 1000 ký tự | Giỏ hàng có 1 sản phẩm | `400 Bad Request` | Từ chối địa chỉ vượt quá độ dài hợp lệ tối đa (255 ký tự) với mã `400`. |
| **TC-FR08-11** | EP (EP7 — `FR-08`) | Đặt hàng khi không truyền `total_amount` trong body (Backend tự tính từ giỏ hàng) | `POST /api/checkout` với `{"shipping_address": "45 Nguyễn Huệ, Q1, TP.HCM"}` | Giỏ hàng có `"Tai nghe AirPods Pro 2"` (`6000000`) | `200 OK` / `201` | Theo `FR-08`, Backend tự động tính tổng tiền từ giỏ hàng (`6000000`) và tạo đơn thành công. |
| **TC-FR08-12** | BVA (`total=0` — `FR-08`) | Truyền `"total_amount": 0` khi giỏ hàng có sản phẩm trị giá `6000000` | `POST /api/checkout` với `{"total_amount": 0, "shipping_address": "45 Nguyễn Huệ, Q1"}` | Giỏ hàng có `"Tai nghe AirPods Pro 2"` (`6000000`) | `200 OK` / `400` | Backend tuyệt đối không tạo đơn giá `0đ`; phải tự tính lại `total_amount = 6000000` (hoặc từ chối `400` nếu sai lệch). |
| **TC-FR08-13** | BVA (`total < 0`) | Truyền `"total_amount": -500000` (giá trị âm) trong body | `POST /api/checkout` với `{"total_amount": -500000, "shipping_address": "45 Nguyễn Huệ, Q1"}` | Giỏ hàng có sản phẩm (`6000000`) | `400 Bad Request` | Không chấp nhận số tiền âm; từ chối `400` hoặc bỏ qua giá âm để tính đúng `6000000` từ giỏ hàng. |
| **TC-FR08-14** | EP (EP8) | Truyền `total_amount` sai kiểu dữ liệu (`"abc"`) và body JSON rỗng `{}` | `POST /api/checkout` với `{}` | Giỏ hàng có sản phẩm | `400 Bad Request` | Từ chối yêu cầu thiếu thông tin bắt buộc với mã `400 Bad Request`. |
| **TC-FR08-15** | EP (EP12a) | Đặt hàng truyền trực tiếp trường `"coupon_code": "SAVE10"` trong body Checkout | `POST /api/checkout` với `{"total_amount": 3600000, "shipping_address": "123 Lê Lợi", "coupon_code": "SAVE10"}` | Giỏ hàng có SP giá `4000000` (`>= 300000`) | `200 OK` / `201` | Hệ thống tự động áp dụng giảm 10% (`SAVE10`) ngay trong `POST /api/checkout` và lưu đơn `3600000`. |
| **TC-FR08-16** | EP (EP12b) | Đặt hàng truyền trường `"payment_method": "INVALID_METHOD"` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "payment_method": "BITCOIN"}` | Giỏ hàng có SP giá `4000000` | `400 Bad Request` | Từ chối phương thức thanh toán không hợp lệ với mã `400 Bad Request`. |
| **TC-FR08-17** | State (`Cart Clear` — `FR-08`) | Xác minh giỏ hàng tự động được làm trống ngay sau khi `POST /api/checkout` thành công | 1. Thêm SP vào giỏ (`POST /api/cart`)<br>2. Đặt hàng thành công (`POST /api/checkout`)<br>3. Kiểm tra lại `GET /api/cart` | Có `userToken` hợp lệ | `200 OK` | Ở Bước 3, `GET /api/cart` trả về giỏ hàng rỗng (`[]`), tuân thủ yêu cầu xóa giỏ hàng của `FR-08`. |
| **TC-FR08-18** | State (`Double Checkout`) | Gọi `POST /api/checkout` liên tiếp lần thứ 2 ngay sau khi vừa đặt hàng thành công | Tiếp nối `TC-FR08-17`: Gọi lại `POST /api/checkout` lần 2 mà không thêm hàng mới | Vừa hoàn tất `TC-FR08-17` (giỏ đã trống) | `400 Bad Request` | Lần gọi thứ 2 bị từ chối `400 Bad Request` do giỏ hàng đã được xóa sau lần đặt đầu tiên. |
| **TC-FR08-19** | State (`FR-07` Merge $\rightarrow$ `FR-08`) | Cộng dồn số lượng khi thêm trùng sản phẩm vào giỏ (`FR-07`) trước khi `Checkout` | 1. `POST /api/cart` thêm SP `id=5` (`price=4000000`, `quantity=1`)<br>2. `POST /api/cart` thêm tiếp SP `id=5` (`quantity=2`)<br>3. `POST /api/checkout` | Giỏ hàng ban đầu trống | `200 OK` / `201` | Giỏ hàng gộp thành `quantity = 3` (`FR-07`), đơn hàng tạo ra từ `POST /api/checkout` có tổng tiền đúng `12000000`. |
| **TC-FR08-20** | State (`FR-08` $\rightarrow$ `FR-11` & `FR-10`) | Đơn hàng vừa tạo qua `Checkout` xuất hiện trong `GET /api/orders/my-orders` ở trạng thái `pending` | 1. Đặt hàng thành công qua `POST /api/checkout` (lấy `orderId`)<br>2. Gọi `GET /api/orders/my-orders` và `GET /api/orders/:id` | Có `userToken` hợp lệ | `200 OK` | Đơn hàng `orderId` xuất hiện trong lịch sử đơn cá nhân với trạng thái khởi tạo đúng bằng `"pending"` (`FR-10`). |
| **TC-FR08-21** | State (`FR-10`: `pending → canceled`) | User tự hủy đơn hàng vừa `Checkout` khi đang ở trạng thái `pending` | 1. Tạo đơn qua `POST /api/checkout` (`status = pending`)<br>2. User gọi `PUT /api/orders/:id/cancel` | Đơn vừa tạo thuộc về chính User | `200 OK` | Đơn hàng chuyển hợp lệ từ `pending` sang trạng thái kết thúc `canceled`; gọi cập nhật trạng thái tiếp sau đó phải bị chặn. |
| **TC-FR08-22** | State (`FR-10`: `pending → confirmed → shipping → delivered`) | Chu trình chuyển đổi trạng thái hợp lệ trọn vẹn từ lúc `Checkout` đến `delivered` | 1. User `POST /api/checkout` (`pending`)<br>2. Admin `PUT /api/admin/orders/:id/status` lần lượt: `confirmed` $\rightarrow$ `shipping` $\rightarrow$ `delivered` | Có `userToken` và `adminToken` | `200 OK` | Cả 3 bước chuyển trạng thái tuần tự thành công; ở trạng thái `delivered` không cho phép chuyển sang trạng thái khác (`FR-10`). |
| **TC-FR08-23** | State (`FR-10`: `shipping ↛ canceled` bởi User) | Chặn User tự hủy đơn hàng sau khi đơn từ `Checkout` đã chuyển sang `shipping` | 1. User `POST /api/checkout` (`pending`)<br>2. Admin chuyển đơn sang `confirmed` rồi `shipping`<br>3. User gọi `PUT /api/orders/:id/cancel` | Đơn hàng đang ở trạng thái `shipping` | `400` / `403` | Theo `FR-10`, khi đơn đã `shipping`, User không được phép tự hủy; hệ thống từ chối và giữ nguyên `status = "shipping"`. |
| **TC-FR08-24** | State (`FR-09` Coupon $\rightarrow$ `FR-08`) | Kết hợp kiểm tra áp mã giảm giá `SAVE10` (`POST /api/apply-coupon`) và thanh toán (`POST /api/checkout`) | 1. Thêm SP `4000000` vào giỏ<br>2. Gọi `POST /api/apply-coupon` với `code: "SAVE10"`, `total_amount: 4000000`<br>3. Gọi `POST /api/checkout` hoàn tất đơn | User chưa từng dùng mã `SAVE10` (`max_uses_per_user = 1`) | `200 OK` | `apply-coupon` tính đúng `discount_amount = 400000`, `final_amount = 3600000`; kiểm tra sự đồng bộ tổng tiền thanh toán tại `POST /api/checkout`. |
| **TC-FR08-25** | Security (`SEC-02`) | Chặn truy cập `POST /api/checkout` khi không gửi Header `Authorization` | `POST /api/checkout` *(Không đính kèm `Authorization`)* | Không có token | `401 Unauthorized` | Từ chối thanh toán đối với người dùng chưa đăng nhập (`FR-08`, `SEC-02`), trả về JSON thông báo lỗi xác thực. |
| **TC-FR08-26** | Security (`SEC-02`) | Chặn truy cập `POST /api/checkout` khi gửi `JWT` giả mạo chữ ký hoặc hỏng định dạng | `POST /api/checkout` *(Header: `Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.fake.sig`)* | Không yêu cầu | `401` / `403` | Middleware xác thực từ chối token không hợp lệ, không tạo đơn hàng trong CSDL. |
| **TC-FR08-27** | Security (`SEC-02`) | Chặn truy cập khi dùng sai lược đồ xác thực (`Basic Auth` hoặc thiếu tiền tố `Bearer `) | `POST /api/checkout` *(Header: `Authorization: <raw_token_không_có_Bearer>`)* | Có chuỗi token nhưng truyền sai chuẩn | `401 Unauthorized` | Từ chối request không tuân thủ chuẩn `Authorization: Bearer <token>`. |
| **TC-FR08-28** | Security (`Price Tampering` — `FR-08`) | Chống thao túng giá thanh toán: truyền `"total_amount": 1` khi giỏ hàng trị giá `45.000.000₫` | 1. `POST /api/cart` thêm `"MacBook Pro M3"` (`price=45000000`, `quantity=1`)<br>2. `POST /api/checkout` gửi `{"total_amount": 1, "shipping_address": "123 Lê Lợi"}`<br>3. Kiểm tra đơn vừa tạo qua `GET /api/orders/my-orders` | Có `userToken` hợp lệ | `200 OK` / `400` | Theo `FR-08`, Backend bắt buộc bỏ qua số `1` từ client và tự tính `total_amount = 45000000` từ giỏ hàng (hoặc từ chối `400`); tuyệt đối không lưu đơn giá `1₫`. |
| **TC-FR08-29** | Security (`IDOR` — `SEC-02`, `SEC-06`) | Chống giả mạo chủ sở hữu đơn hàng bằng cách chèn `"user_id": 1` (Admin) vào body | `POST /api/checkout` với `{"user_id": 1, "total_amount": 4000000, "shipping_address": "123 Lê Lợi"}` bằng token của `test@eshop.com` (`id=2`) | Giỏ hàng của User `id=2` có sản phẩm | `200 OK` | Đơn hàng tạo ra bắt buộc gắn với `user_id = 2` (trích từ JWT), không gắn sang tài khoản Admin `id = 1`. |
| **TC-FR08-30** | Security (`Mass Assignment` — `FR-10`) | Chống ép trạng thái đơn hàng thành `"delivered"` ngay trong payload `POST /api/checkout` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "status": "delivered"}` | Giỏ hàng có sản phẩm | `200 OK` | Hệ thống bỏ qua trường `status` từ client, đơn hàng mới bắt buộc khởi tạo ở trạng thái `"pending"` (`FR-10`). |
| **TC-FR08-31** | Security (`SEC-05`) | Kiểm tra `Parameterized Query` khi `shipping_address` chứa ký tự nháy đơn & cú pháp SQL | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "123 Le Loi', 'delivered'); --"}` | Giỏ hàng có sản phẩm | `200 OK` | Câu lệnh `INSERT` dùng tham số hóa lưu nguyên văn chuỗi địa chỉ, `status` vẫn là `"pending"`, không gây lỗi `500` hay sửa cột trạng thái. |
| **TC-FR08-32** | Security (`SEC-04`, `FR-18`) | Kiểm tra lưu trữ & phản hồi an toàn khi `shipping_address` chứa vector `Stored XSS` | `POST /api/checkout` với `{"total_amount": 4000000, "shipping_address": "<script>alert('xss')</script> Quận 1"}` | Giỏ hàng có sản phẩm | `200 OK` / `400` | Phản hồi API giữ `Content-Type: application/json`, không thực thi hay trả HTML thô (đảm bảo dữ liệu đầu vào an toàn hoặc được sanitize). |
| **TC-FR08-33** | Schema Validation | Xác thực `JSON Schema` và `Content-Type` của phản hồi `POST /api/checkout` thành công | `POST /api/checkout` hợp lệ | Giỏ hàng có sản phẩm | `200 OK` / `201` | Header `Content-Type` là `application/json`; body khớp lược đồ phản hồi gồm thông báo thành công (`string`) và mã định danh đơn hàng mới (`integer >= 1`). |
| **TC-FR08-34** | Schema Validation | Xác thực `Order Entity Schema` của đơn hàng vừa tạo khi truy xuất lại từ CSDL | 1. `POST /api/checkout` thành công<br>2. `GET /api/orders/:id` | Đơn vừa tạo | `200 OK` | Đối tượng đơn hàng có đầy đủ các trường chuẩn của bảng `orders`: `id`, `user_id`, `total_amount`, `status` (`enum`), `shipping_address`, `created_at`. |
| **TC-FR08-35** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi `401 Unauthorized` khi thiếu Token | `POST /api/checkout` không có Token | Không yêu cầu | `401 Unauthorized` | Trả về JSON object có trường thông báo lỗi kiểu `string`, không rò rỉ `Stack Trace`. |
| **TC-FR08-36** | Schema Validation | Xác thực cấu trúc JSON phản hồi lỗi `400 Bad Request` khi dữ liệu đầu vào không hợp lệ | `POST /api/checkout` khi giỏ trống hoặc thiếu địa chỉ | Có `userToken` | `400 Bad Request` | Trả về JSON object có trường thông báo lỗi rõ ràng, đúng kiểu `application/json`. |
| **TC-FR08-37** | Schema Validation | Xác thực kiểu dữ liệu số nguyên dương (`integer > 0`) của trường tiền tệ `total_amount` | `POST /api/checkout` rồi đọc lại đơn hàng | Giỏ hàng có sản phẩm | `200 OK` | Trường `total_amount` trong đơn hàng lưu trữ bắt buộc là kiểu `number` nguyên dương (`typeof === "number"`), không bị lưu thành chuỗi `"4000000"` hay `null`. |
| **TC-FR08-38** | Schema Validation | Xác thực lược đồ mảng rỗng `[]` của `GET /api/cart` ngay sau khi `Checkout` | Gọi `GET /api/cart` sau khi `POST /api/checkout` thành công | Vừa thanh toán xong | `200 OK` | Phản hồi của `GET /api/cart` là mảng JSON hợp lệ có `length === 0`. |
