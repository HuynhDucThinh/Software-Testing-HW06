#!/usr/bin/env python3
"""
Generates test-cases/TestCases_And_Summary_23120199_M3.xlsx from the 3 Markdown specification
files and live Newman JSON execution results (postman/newman-summary.json).
"""

import json
import re
from pathlib import Path
import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parent.parent
TC_DIR = ROOT / "test-cases"
POSTMAN_DIR = ROOT / "postman"


def load_newman_results() -> dict[str, tuple[str, str]]:
    summary_path = POSTMAN_DIR / "newman-summary.json"
    data = json.loads(summary_path.read_text(encoding="utf-8"))
    fail_map: dict[str, str] = {}
    for f in data["run"]["failures"]:
        item_name = f["source"]["name"]
        tc_id = item_name.split(":")[0].split(" ")[0].strip()
        fail_map[tc_id] = f["error"].get("message", "")

    results: dict[str, tuple[str, str]] = {}
    for ex in data["run"]["executions"]:
        item_name = ex["item"]["name"]
        if not item_name.startswith("TC-"):
            continue
        tc_id = item_name.split(":")[0].split(" ")[0].strip()
        code = ex.get("response", {}).get("code", "N/A")
        if tc_id in fail_map:
            results[tc_id] = ("FAIL", f"HTTP {code} — {fail_map[tc_id]}")
        else:
            results[tc_id] = ("PASS", f"HTTP {code} — Đạt toàn bộ assertions & JSON Schema")
    return results


def parse_md_cases(md_path: Path) -> tuple[list[dict], dict[str, tuple[str, str]]]:
    text = md_path.read_text(encoding="utf-8")
    cases: list[dict] = []
    audit_map: dict[str, tuple[str, str]] = {}

    for line in text.splitlines():
        line_s = line.strip()
        if not line_s.startswith("| **TC-"):
            continue
        cols = [c.strip() for c in line_s.strip("|").split("|")]
        tc_id = re.sub(r"\*+", "", cols[0]).strip()
        # Distinguish main/extended test table (6 cols after TC ID) vs Audit table (3 cols after TC ID)
        if len(cols) == 7:
            seq_num = int(tc_id.split("-")[-1])
            if seq_num >= 50:
                origin = "Extended Batch 3 (Student Codebase Selection)"
            elif seq_num >= 45:
                origin = "Extended Batch 2 (AI-Synthesized, Student-Refined)"
            elif seq_num >= 39:
                origin = "Extended Batch 1 (AI-Proposed, Student-Reviewed)"
            else:
                origin = "AI Generated (Human-Audited)"
            cases.append({
                "id": tc_id,
                "origin": origin,
                "technique": cols[1].replace("`", ""),
                "title": cols[2].replace("`", ""),
                "steps": cols[3].replace("<br>", "\n").replace("`", ""),
                "precond": cols[4].replace("`", ""),
                "expected_status": cols[5].replace("`", ""),
                "expected_resp": cols[6].replace("`", ""),
            })
        elif len(cols) == 4:
            label = cols[1].replace("`", "").strip()
            reason = cols[2].replace("`", "").strip()
            fix = cols[3].replace("`", "").strip()
            audit_map[tc_id] = (label, f"{reason} -> Xử lý: {fix}")
    return cases, audit_map


BUGS = [
    ("BUG-M3-01", "API 1 (FR-05)", "GET /api/products?search=", "Critical", "SEC-01, SEC-04, SEC-05", "Initial + Extended", "TC-FR05-25, 26, 27, 30, 48, 53",
     "SQL Injection nối chuỗi trực tiếp, Blind Boolean Subquery & Null-Byte C-String Truncation trên tham số search cho phép trích xuất email/mật khẩu plaintext bảng users, dò mù COUNT(*) bảng users và cắt cụt câu SQL tại %00 trả 500 HTML SQLITE_ERROR."),
    ("BUG-M3-02", "API 1 (FR-05)", "GET /api/products?search=", "Medium", "SEC-05, FR-05", "Extended (TC-39, 45)", "TC-FR05-39, 45",
     "Thiếu ESCAPE ký tự đại diện '%' và '_' trong toán tử SQL LIKE khiến '?search=%25' trả toàn bộ 5 sản phẩm và '?search=iPhone_15' khớp nhầm dấu cách trong 'iPhone 15 Pro Max'."),
    ("BUG-M3-03", "API 1 (FR-05)", "GET /api/products?search=", "Medium", "FR-05", "Extended (TC-41, 46, 54)", "TC-FR05-41, 46, 54",
     "Thiếu chuẩn hóa chuỗi truy vấn tìm kiếm: viết HOA có dấu ('BÀN PHÍM'), bảng mã tổ hợp Unicode NFD ('Ba\\u0300n phi\\u0301m') và từ khóa dư khoảng trắng đầu/cuối (' MacBook ') đều trả mảng rỗng [] do giới hạn ASCII của SQLite LIKE và thiếu .trim().normalize('NFC')."),
    ("BUG-M3-04", "API 1 (FR-05)", "POST /api/admin/import-products -> GET /api/products", "High", "FR-16, FR-15, FR-05", "Initial + Extended", "TC-FR05-23, 51",
     "Vi phạm giao dịch nguyên tử (Atomic Rollback) và bỏ sót kiểm tra price > 0 trên import-products: dòng hợp lệ đi cùng dòng lỗi không rollback, và dòng có giá âm (price=-99000) vẫn được chèn vào DB xuất hiện trên kết quả tìm kiếm."),
    ("BUG-M3-05", "API 1 (FR-05)", "POST/PUT/DELETE /api/products & /api/admin/import-products", "Critical", "FR-12, SEC-02, SEC-03", "Extended (TC-44, 50, 52)", "TC-FR05-44, 50, 52",
     "Broken Access Control trên quản trị sản phẩm: thiếu xác thực JWT trên POST/PUT/DELETE /api/products (cho phép sửa tên/giá không cần token) và thiếu kiểm tra role='admin' trên POST /api/admin/import-products."),
    ("BUG-M3-17", "API 1 (FR-05)", "GET /api/products/:id vs ?search=", "Medium", "FR-05 (Schema Contract)", "Extended (TC-49)", "TC-FR05-49",
     "Bất đồng nhất kiểu dữ liệu liên endpoint: GET /api/products/:id tự ý ép kiểu price thành string đối với sản phẩm có ID chẵn (id % 2 === 0 tại server.js:162) trong khi danh sách search trả kiểu number."),
    ("BUG-M3-06", "API 2 (FR-08)", "POST /api/checkout (+ POST /api/cart)", "Critical", "FR-08, SEC-06", "Initial + Extended", "TC-FR08-11, 12, 13, 28, 39, 43, 45, 52",
     "Lỗ hổng Price Tampering & Type Coercion: Backend không tự tính lại total_amount từ bảng products mà lưu thẳng giá trị từ client (null, 0đ, -500.000đ, 1đ, giá giả 1.000đ, quantity âm -1, chuỗi chữ 'bon_trieu_dong', số thực lẻ 4000000.75 và ép boolean true thành 1đ)."),
    ("BUG-M3-07", "API 2 (FR-08)", "POST /api/checkout & GET /api/cart", "High", "FR-08, FR-06, FR-07", "Initial + Extended", "TC-FR08-03, 17, 18, 38, 40, 41, 46, 53",
     "Quản lý trạng thái & tham chiếu giỏ hàng lỗi toàn diện: cho phép Checkout khi giỏ trống hoặc quantity=0, không xóa giỏ sau Checkout, cho mua cả sản phẩm đã xóa lẫn sản phẩm ma id=999999 chưa từng tồn tại."),
    ("BUG-M3-08", "API 2 (FR-08)", "POST /api/checkout", "Medium", "FR-08", "Initial (Audited)", "TC-FR08-04..08, 14, 36",
     "Thiếu hoàn toàn kiểm tra hợp lệ trường bắt buộc shipping_address: chấp nhận chuỗi rỗng '', khoảng trắng, null, kiểu mảng Array và body {} tạo đơn rác trong DB."),
    ("BUG-M3-09", "API 2 (FR-08)", "POST /api/cart -> POST /api/checkout", "Medium", "FR-07, FR-08", "Initial (Audited)", "TC-FR08-19",
     "Thêm trùng một sản phẩm nhiều lần vào giỏ hàng đẩy thành nhiều phần tử rời rạc thay vì gộp dòng và cộng dồn quantity theo FR-07."),
    ("BUG-M3-10", "API 2 (FR-08)", "PUT /api/orders/:id/cancel & /api/admin/orders/:id/status", "High", "FR-10, FR-12, SEC-03", "Initial + Extended", "TC-FR08-21, 23, 50",
     "Vi phạm máy trạng thái & phân quyền đơn hàng FR-10/FR-12: cho phép User tự hủy đơn đang 'shipping', Admin chuyển ngược 'canceled -> delivered', và khách hàng thường tự gọi PUT /api/admin/orders/:id/status để tự duyệt đơn của chính mình."),
    ("BUG-M3-11", "API 2 (FR-08)", "GET /api/orders/:id & GET /api/admin/orders", "Critical", "FR-11, FR-12, SEC-02, SEC-03", "Extended (TC-42, 51)", "TC-FR08-42, 51",
     "Lộ thông tin đơn hàng cá nhân & toàn hệ thống: GET /api/orders/:id không kiểm tra JWT/chủ sở hữu (Unauthenticated IDOR), và GET /api/admin/orders thiếu kiểm tra role='admin' cho phép khách hàng thường đọc toàn bộ đơn hàng hệ thống."),
    ("BUG-M3-18", "API 2 (FR-08)", "DELETE /api/admin/users/:id & POST /api/login -> POST /api/checkout", "High", "FR-02, FR-12, FR-08, SEC-02", "Extended (TC-47, 54)", "TC-FR08-47, 54",
     "Lỗi quản lý vòng đời phiên & khóa tài khoản trên luồng Checkout: JWT của User đã bị Admin xóa vẫn tạo được đơn mồ côi (TC-47), đồng thời login_attempts tăng +2 mỗi lần sai làm khóa oan tài khoản ngay sau 2 lần sai thay vì >= 3 lần theo FR-02 (TC-54)."),
    ("BUG-M3-12", "API 3 (FR-17)", "POST/DELETE /api/admin/coupons, GET /api/coupons & PUT /api/users/me", "Critical", "FR-12, SEC-03, SEC-06", "Initial + Extended", "TC-FR17-27, 28, 29, 51",
     "Lỗ hổng leo thang đặc quyền kép: cả 3 API coupon của Admin quên kiểm tra role === 'admin', đồng thời PUT /api/users/me cho phép User tự truyền role='admin' (vi phạm SEC-06) để chiếm JWT Admin thật thao túng toàn bộ coupon."),
    ("BUG-M3-13", "API 3 (FR-17)", "POST /api/admin/coupons", "Medium", "FR-17", "Initial + Extended", "TC-FR17-03..07, 09, 11..13, 38, 41, 44..46, 50, 52",
     "Thiếu toàn bộ validation đầu vào khi tạo coupon: nhận thiếu trường, ngày '2027-02-30', type viết HOA 'PERCENT' (làm sai nhánh tính tiền), bẫy max_uses=-5 (-5||1=-5 khóa mã ngay lần đầu), số thực 1.5, trùng 'save10' và lộ 500 SQLITE_CONSTRAINT."),
    ("BUG-M3-14", "API 3 (FR-17)", "DELETE /api/admin/coupons/:id", "Low", "FR-17", "Initial + Extended", "TC-FR17-16, 17, 23, 48",
     "DELETE /api/admin/coupons/:id không kiểm tra this.changes === 0, luôn trả 200 OK giả tạo ngay cả khi xóa ID không tồn tại (99999), không dương (0, -1), ID chữ ('abc'), hoặc xóa lặp lần 2."),
    ("BUG-M3-15", "API 3 (FR-17)", "POST /api/apply-coupon", "High", "FR-09, FR-17", "Initial + Extended", "TC-FR17-19, 20, 39",
     "Sai công thức tính giảm giá & biên ngưỡng: (1) Loại percent tính total*(1 - discount_value) làm mã 20% biến đơn 500k thành 10 triệu; (2) Dùng '>' thay vì '>=' từ chối đơn bằng đúng min_order_amount; (3) Loại fixed lớn hơn tổng đơn gây âm tiền thanh toán (-350.000đ)."),
    ("BUG-M3-16", "API 3 (FR-17)", "POST /api/apply-coupon", "Critical", "FR-09 (C4, C5), SEC-02", "Extended (TC-42)", "TC-FR17-42",
     "Lỗ hổng bỏ qua xác thực JWT (C4) và IDOR qua req.body.user_id trên POST /api/apply-coupon cho phép khách không đăng nhập hoặc sửa user_id=999 để vượt giới hạn max_uses_per_user (C5) vô hạn lần."),
    ("BUG-M3-19", "API 3 (FR-17)", "POST /api/coupon-usage", "Medium", "FR-09 (C5), FR-17", "Extended (TC-49, 54)", "TC-FR17-49, 54",
     "Vi phạm toàn vẹn khóa ngoại & kiểu dữ liệu bảng coupon_usage: POST /api/coupon-usage cho phép chèn bản ghi mồ côi với coupon_id=999999 không tồn tại, cũng như coupon_id=null và chuỗi chữ 'invalid_id' (trả 200 OK)."),
]


def style_sheet(ws, col_widths: list[int]) -> None:
    header_fill = PatternFill("solid", fgColor="1F4E78")
    header_font = Font(color="FFFFFF", bold=True, size=11)
    thin = Side(border_style="thin", color="D9D9D9")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    for col_idx, width in enumerate(col_widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = border

    pass_fill = PatternFill("solid", fgColor="E2EFDA")
    fail_fill = PatternFill("solid", fgColor="FCE4D6")

    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            cell.border = border
            if cell.value == "PASS":
                cell.fill = pass_fill
                cell.font = Font(color="375623", bold=True)
            elif cell.value == "FAIL":
                cell.fill = fail_fill
                cell.font = Font(color="C00000", bold=True)


def main() -> None:
    newman_res = load_newman_results()
    wb = openpyxl.Workbook()

    # Sheet 1: Summary
    ws_sum = wb.active
    ws_sum.title = "Test_Summary"
    ws_sum.append([
        "API", "Endpoint chính", "AI Generated", "Audit: VALID", "Audit: INVALID (Fixed)",
        "Audit: INCOMPLETE (Fixed)", "Extended Cases", "Total Executed", "Passed", "Failed (Bugs Hit)", "Genuine Bugs Reported"
    ])

    api_configs = [
        ("API1_FR05_Products", "API 1 (Pool A — FR-05)", "GET /api/products?search=", TC_DIR / "API1_FR05_Test_Cases.md", 6),
        ("API2_FR08_Checkout", "API 2 (Pool B — FR-08)", "POST /api/checkout", TC_DIR / "API2_FR08_Test_Cases.md", 7),
        ("API3_FR17_Coupons", "API 3 (Pool C — FR-17)", "POST/DELETE /api/admin/coupons", TC_DIR / "API3_FR17_Test_Cases.md", 6),
    ]

    totals = [0] * 9
    for sheet_name, api_label, endpoint, md_file, bug_cnt in api_configs:
        cases, audit_map = parse_md_cases(md_file)
        ai_cnt = sum(1 for c in cases if "AI Generated" in c["origin"])
        ext_cnt = sum(1 for c in cases if "Extended" in c["origin"])
        valid_cnt = sum(1 for v in audit_map.values() if v[0] == "VALID")
        inv_cnt = sum(1 for v in audit_map.values() if v[0] == "INVALID")
        inc_cnt = sum(1 for v in audit_map.values() if v[0] == "INCOMPLETE")
        pass_cnt = sum(1 for c in cases if newman_res.get(c["id"], ("", ""))[0] == "PASS")
        fail_cnt = sum(1 for c in cases if newman_res.get(c["id"], ("", ""))[0] == "FAIL")

        row_vals = [ai_cnt, valid_cnt, inv_cnt, inc_cnt, ext_cnt, len(cases), pass_cnt, fail_cnt, bug_cnt]
        totals = [a + b for a, b in zip(totals, row_vals)]
        ws_sum.append([api_label, endpoint] + row_vals)

        ws = wb.create_sheet(title=sheet_name)
        ws.append([
            "Mã TC", "Nguồn gốc", "Nhóm Kỹ thuật", "Tên Ca Kiểm thử", "Các bước / Request",
            "Tiền điều kiện", "Expected Status", "Kết quả Kỳ vọng", "Nhãn Audit",
            "Ghi chú Kiểm duyệt (Audit)", "Kết quả Thực thi (Newman)", "Chi tiết Thực tế (localhost:3000)"
        ])
        for c in cases:
            aud_label, aud_note = audit_map.get(c["id"], ("N/A (Extended)", "Ca kiểm thử mở rộng bổ sung ngoài 38 ca ban đầu"))
            status_exec, actual_detail = newman_res.get(c["id"], ("NOT RUN", ""))
            ws.append([
                c["id"], c["origin"], c["technique"], c["title"], c["steps"],
                c["precond"], c["expected_status"], c["expected_resp"],
                aud_label, aud_note, status_exec, actual_detail,
            ])
        style_sheet(ws, [14, 18, 22, 34, 42, 24, 15, 38, 15, 38, 16, 40])

    ws_sum.append(["TỔNG CỘNG (3 APIs)", "FR-05, FR-08, FR-17"] + totals)
    style_sheet(ws_sum, [24, 30, 14, 14, 18, 20, 16, 15, 12, 16, 20])

    # Sheet 5: Genuine Bugs
    ws_bugs = wb.create_sheet(title="Genuine_Bugs_19")
    ws_bugs.append([
        "Mã Bug", "API", "Endpoint liên quan", "Mức độ (Severity)", "Yêu cầu Vi phạm",
        "Nguồn Phát hiện", "Các Test Cases Bắt Lỗi", "Mô tả Chi tiết Lỗi Thực tế trên SUT"
    ])
    for b in BUGS:
        ws_bugs.append(list(b))
    style_sheet(ws_bugs, [14, 16, 32, 14, 20, 20, 24, 60])

    out_xlsx = TC_DIR / "TestCases_And_Summary_23120199_M3.xlsx"
    wb.save(out_xlsx)
    print(f"[OK] Saved Excel workbook to {out_xlsx}")
    print(f"[STATS] Totals (AI, VALID, INVALID, INCOMPLETE, EXT, EXEC, PASS, FAIL, BUGS): {totals}")


if __name__ == "__main__":
    main()
