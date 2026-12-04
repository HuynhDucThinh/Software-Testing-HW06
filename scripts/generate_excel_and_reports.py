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
            if seq_num >= 45:
                origin = "Human Extended (Student-Authored)"
            elif seq_num >= 39:
                origin = "Extended (AI-Suggested, Reviewed)"
            else:
                origin = "AI Generated (Audited)"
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
    ("BUG-M3-01", "API 1 (FR-05)", "GET /api/products?search=", "Critical", "SEC-01, SEC-04, SEC-05", "Initial (Audited)", "TC-FR05-25, 26, 27, 30",
     "SQL Injection nối chuỗi trực tiếp trên tham số search cho phép trích xuất toàn bộ email & mật khẩu plaintext bảng users qua UNION SELECT và trả HTML lỗi SQLITE_ERROR."),
    ("BUG-M3-02", "API 1 (FR-05)", "GET /api/products?search=%25", "Medium", "SEC-05, FR-05", "Extended (TC-39)", "TC-FR05-39",
     "Thiếu ESCAPE ký tự đại diện '%' trong toán tử SQL LIKE khiến truy vấn '?search=%25' trả về toàn bộ sản phẩm dù không tên nào chứa dấu %."),
    ("BUG-M3-03", "API 1 (FR-05)", "GET /api/products?search=", "Medium", "FR-05", "Extended (TC-41)", "TC-FR05-41",
     "Tìm kiếm từ khóa tiếng Việt viết HOA có dấu ('BÀN PHÍM') trả về mảng rỗng [] do giới hạn mặc định ASCII-only case-insensitive của SQLite LIKE."),
    ("BUG-M3-04", "API 1 (FR-05)", "POST /api/admin/import-products -> GET /api/products", "High", "FR-16, FR-05", "Initial (Audited)", "TC-FR05-23",
     "Vi phạm giao dịch nguyên tử (Atomic Rollback): khi batch import CSV có dòng lỗi, các dòng hợp lệ trước đó vẫn bị chèn vào DB và xuất hiện trên kết quả tìm kiếm."),
    ("BUG-M3-05", "API 1 (FR-05)", "POST/PUT/DELETE /api/products", "Critical", "FR-12, SEC-02, SEC-03", "Extended (TC-44)", "TC-FR05-44",
     "Broken Access Control trên /api/products: thiếu hoàn toàn middleware xác thực JWT và kiểm tra role='admin', cho phép User thường gọi POST thêm mới hoặc DELETE xóa sản phẩm."),
    ("BUG-M3-06", "API 2 (FR-08)", "POST /api/checkout (+ POST /api/cart)", "Critical", "FR-08, SEC-06", "Initial + Extended", "TC-FR08-11, 12, 13, 28, 39, 43",
     "Lỗ hổng Price Tampering trực tiếp & gián tiếp: Backend không tự tính lại total_amount từ bảng products mà lưu thẳng giá trị từ client (null, 0đ, -500.000đ, 1đ cho MacBook 45M, giá giả 1.000đ từ giỏ, và quantity âm -1)."),
    ("BUG-M3-07", "API 2 (FR-08)", "POST /api/checkout & GET /api/cart", "High", "FR-08", "Initial + Extended", "TC-FR08-03, 17, 18, 38, 40, 41",
     "Quản lý trạng thái giỏ hàng lỗi toàn diện: cho phép Checkout khi giỏ trống, không xóa giỏ hàng sau Checkout (dẫn đến gửi đồng thời 2 request tạo 2 đơn trùng lặp; TOCTOU chưa thể tách biệt khi thiếu xóa giỏ) và cho phép thanh toán cả sản phẩm đã bị Admin xóa."),
    ("BUG-M3-08", "API 2 (FR-08)", "POST /api/checkout", "Medium", "FR-08", "Initial (Audited)", "TC-FR08-04..08, 14, 36",
     "Thiếu hoàn toàn kiểm tra hợp lệ trường bắt buộc shipping_address: chấp nhận chuỗi rỗng '', khoảng trắng, null, kiểu mảng Array và body {} tạo đơn rác trong DB."),
    ("BUG-M3-09", "API 2 (FR-08)", "POST /api/cart -> POST /api/checkout", "Medium", "FR-07, FR-08", "Initial (Audited)", "TC-FR08-19",
     "Thêm trùng một sản phẩm nhiều lần vào giỏ hàng đẩy thành nhiều phần tử rời rạc thay vì gộp dòng và cộng dồn quantity theo FR-07."),
    ("BUG-M3-10", "API 2 (FR-08)", "PUT /api/orders/:id/cancel & /api/admin/orders/:id/status", "High", "FR-10", "Initial (Audited)", "TC-FR08-21, 23",
     "Vi phạm máy trạng thái đơn hàng FR-10: cho phép User tự hủy đơn đang ở trạng thái 'shipping' và cho phép Admin chuyển ngược từ trạng thái kết thúc 'canceled' sang 'delivered'."),
    ("BUG-M3-11", "API 2 (FR-08)", "GET /api/orders/:id", "Critical", "FR-11, SEC-02", "Extended (TC-42)", "TC-FR08-42",
     "Lỗ hổng Unauthenticated IDOR nghiêm trọng: GET /api/orders/:id không kiểm tra JWT lẫn quyền sở hữu user_id, cho phép User B xem toàn bộ địa chỉ và tổng tiền đơn hàng của User A."),
    ("BUG-M3-12", "API 3 (FR-17)", "POST/DELETE /api/admin/coupons & GET /api/coupons", "Critical", "FR-12, SEC-03", "Initial (Audited)", "TC-FR17-27, 28, 29",
     "Lỗ hổng leo thang đặc quyền (Broken Function Level Authorization): cả 3 API quản trị mã giảm giá chỉ kiểm tra có JWT mà bỏ quên kiểm tra role === 'admin', cho phép User thường tạo mã giảm 100%, xem toàn bộ mã và xóa mã hệ thống."),
    ("BUG-M3-13", "API 3 (FR-17)", "POST /api/admin/coupons", "Medium", "FR-17", "Initial + Extended", "TC-FR17-03..07, 09, 11..13, 38, 41, 44",
     "Thiếu toàn bộ validation đầu vào khi tạo coupon (nhận code rỗng, sai enum type, discount <= 0 hoặc 101%, min_order < 0, ngày sai, đổi max_uses=0 thành 1, cho trùng mã thường 'save10', nhận số thực 1.5) và trả 500 lộ SQLITE_CONSTRAINT khi trùng SAVE10."),
    ("BUG-M3-14", "API 3 (FR-17)", "DELETE /api/admin/coupons/:id", "Low", "FR-17", "Initial (Audited)", "TC-FR17-16, 17, 23",
     "DELETE /api/admin/coupons/:id không kiểm tra this.changes === 0, luôn trả 200 OK giả tạo ngay cả khi xóa ID không tồn tại (99999), ID chữ ('abc'), hoặc xóa lặp lần 2."),
    ("BUG-M3-15", "API 3 (FR-17)", "POST /api/apply-coupon", "High", "FR-09, FR-17", "Initial + Extended", "TC-FR17-19, 20, 39",
     "Sai công thức tính giảm giá & biên ngưỡng: (1) Loại percent tính total*(1 - discount_value) làm mã 20% biến đơn 500k thành 10 triệu; (2) Dùng '>' thay vì '>=' từ chối đơn bằng đúng min_order_amount; (3) Loại fixed lớn hơn tổng đơn gây âm tiền thanh toán (-350.000đ)."),
    ("BUG-M3-16", "API 3 (FR-17)", "POST /api/apply-coupon", "Critical", "FR-09 (C4, C5), SEC-02", "Extended (TC-42)", "TC-FR17-42",
     "Lỗ hổng bỏ qua xác thực JWT (C4) và IDOR qua req.body.user_id trên POST /api/apply-coupon cho phép khách không đăng nhập hoặc sửa user_id=999 để vượt giới hạn max_uses_per_user (C5) vô hạn lần."),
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
        ("API1_FR05_Products", "API 1 (Pool A — FR-05)", "GET /api/products?search=", TC_DIR / "API1_FR05_Test_Cases.md", 5),
        ("API2_FR08_Checkout", "API 2 (Pool B — FR-08)", "POST /api/checkout", TC_DIR / "API2_FR08_Test_Cases.md", 6),
        ("API3_FR17_Coupons", "API 3 (Pool C — FR-17)", "POST/DELETE /api/admin/coupons", TC_DIR / "API3_FR17_Test_Cases.md", 5),
    ]

    totals = [0] * 9
    for sheet_name, api_label, endpoint, md_file, bug_cnt in api_configs:
        cases, audit_map = parse_md_cases(md_file)
        ai_cnt = sum(1 for c in cases if c["origin"] == "AI Generated (Audited)")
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
    ws_bugs = wb.create_sheet(title="Genuine_Bugs_16")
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
