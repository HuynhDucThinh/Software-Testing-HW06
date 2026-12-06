# Bằng chứng Xác thực Tự động Header `X-Student-Id: 23120199` & Tuân thủ Mục 11

- **Mã số sinh viên:** `23120199` (Thành viên **M3**)
- **Thời điểm xác thực thực nghiệm:** `2026-12-06 16:32:34 +0700`
- **Công cụ kiểm chứng:** `scripts/verify_header.py` trích xuất trực tiếp từ `run.executions[].request.header` của Newman JSON Reporter và AST script của Postman Collection v2.1.

## 1. Tổng hợp Kết quả Kiểm tra Tính xác thực (Section 11 Anti-Cheat)

| Bộ kiểm thử (Newman Run) | Tổng HTTP Request chính | Có `X-Student-Id: 23120199` | Hostname khớp `localhost` / `127.0.0.1` | Lỗi Transport / Script Runtime | Tổng Assertions (Failed do Bug SUT) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Main Suite (162 TCs + 3 Setup)** | `357` | **`357/357` (100%)** | **`357/357` (100%)** | **`0`** (`prereq=0, test=0`) | `330` (`78` failed) |
| **Data-Driven CSV Runner (8 Iterations)** | `8` | **`8/8` (100%)** | **`8/8` (100%)** | **`0`** (`prereq=0, test=0`) | `8` (`0` failed) |
| **CI Regression Suite (all-pass mode)** | `162` | **`162/162` (100%)** | **`162/162` (100%)** | **`0`** (`prereq=0, test=0`) | `174` (`0` failed) |

- **Kiểm tra bổ sung các lời gọi phụ trợ `pm.sendRequest()` trong Pre-request / Test Scripts:** **`190/190` lời gọi (100%)** đều đính kèm tường minh header `"X-Student-Id": "23120199"`.
- **Kiểm tra mẫu bất đồng bộ `pm.sendRequest`:** 100% bài kiểm tra bất đồng bộ sử dụng `pm.test(..., function (done) { ... })` kèm `try/catch { done(e) }`, không có lỗi nuốt ngoại lệ bất đồng bộ.

## 2. Trích xuất Mẫu Header Thực tế từ `Main Suite` (`run.executions`)

| # | Ca kiểm thử | Phương thức & URL Thực thi | Header Định danh Ghi nhận | HTTP Status |
| :---: | :--- | :--- | :--- | :---: |
| `1` | SETUP-01: Đăng nhập Admin và lưu adminToken | `POST http://localhost:3000/api/login` | `X-Student-Id: 23120199` | `200` |
| `2` | SETUP-02: Đăng nhập User A (test@eshop.com) và lưu userTok | `POST http://localhost:3000/api/login` | `X-Student-Id: 23120199` | `200` |
| `3` | SETUP-03: Đăng ký & Đăng nhập User B phục vụ kiểm thử cô l | `POST http://localhost:3000/api/login` | `X-Student-Id: 23120199` | `200` |
| `4` | SETUP-03: Đăng ký & Đăng nhập User B phục vụ kiểm thử cô l | `POST http://localhost:3000/api/login` | `X-Student-Id: 23120199` | `200` |
| `5` | TC-FR05-01: Lấy toàn bộ danh sách sản phẩm khi không truyề | `GET http://localhost:3000/api/products` | `X-Student-Id: 23120199` | `200` |
| `6` | TC-FR05-02: Tìm kiếm với tham số search rỗng (?search=) | `GET http://localhost:3000/api/products` | `X-Student-Id: 23120199` | `200` |

> **Lưu ý đối chiếu hình ảnh GUI:** File này là bằng chứng kiểm toán tự động từ log thực thi Newman CLI (`postman/newman-report.html` có bật cờ `--reporter-htmlextra-logs`). Theo Mục 6 & Mục 11 của đề bài, sinh viên cần chụp bổ sung ảnh màn hình **Postman Console** trên ứng dụng Postman Desktop hiển thị trực quan header `X-Student-Id: 23120199` và lưu vào `postman/evidence_screenshots/`.
