#!/usr/bin/env python3
"""
EShop API Test Generator (Agent Skill) - rule-based generator, no LLM call inside.

Input : api_specification.md, SRS README.md, optional backend/database.js, target endpoint.
Output: 1. Markdown test specification
        2. Postman Collection v2.1 that runs standalone with `newman run -e <environment>`
           (it logs in by itself, creates the temporary resources it needs, injects X-Student-Id).

Pipeline (see references/design_and_pseudocode.md):
  Stage 1 parse_ground_truth()      -> EndpointIR (spec + SRS + database.js + system clock)
  Stage 2 generate_test_suite()     -> candidate cases from 4 techniques (EP/BVA, state, security, schema)
  Stage 3 self-audit gate           -> inside add(): drop duplicate requests, force body only on
                                       POST/PUT/PATCH; sanitize_baseline_body() fixes stale dates and
                                       isolates UNIQUE codes; main() enforces the >= 35 minimum
  Stage 4 export_outputs()          -> Markdown + Postman JSON
  Stage 5 verify_with_newman()      -> optional (--verify-newman): run the collection, report script
                                       errors; assertion failures are reported, never auto-fixed.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

MIN_CASES = 35
BODY_METHODS = ("POST", "PUT", "PATCH")
NONEXISTENT_ID = "99999"

# Vietnamese / English keywords used to find the SRS sections related to an endpoint path segment.
KEYWORD_MAP = {
    "products": ["sản phẩm", "product"],
    "categories": ["danh mục", "categor"],
    "coupons": ["mã giảm giá", "coupon"],
    "apply-coupon": ["mã giảm giá", "coupon"],
    "checkout": ["thanh toán", "checkout"],
    "orders": ["đơn hàng", "order"],
    "cart": ["giỏ hàng", "cart"],
    "users": ["người dùng", "user"],
    "login": ["đăng nhập"],
    "register": ["đăng ký"],
}

SQL_TO_JSON = {"INTEGER": "integer", "INT": "integer", "REAL": "number", "FLOAT": "number",
               "NUMERIC": "number", "TEXT": "string", "VARCHAR": "string", "DATETIME": "string",
               "DATE": "string", "BOOLEAN": "integer"}


@dataclass
class EndpointIR:
    method: str
    path: str
    section_title: str
    auth_level: str                      # PUBLIC | USER | ADMIN
    mode: str                            # search | pathid | body | plain
    query_params: list[str] = field(default_factory=list)
    body_sample: dict = field(default_factory=dict)
    seed_products: list[str] = field(default_factory=list)
    seed_coupons: list[str] = field(default_factory=list)
    db_columns: list[str] = field(default_factory=list)
    db_types: dict = field(default_factory=dict)
    srs_rules: list[str] = field(default_factory=list)
    sec_rules: list[str] = field(default_factory=list)
    current_year: int = field(default_factory=lambda: datetime.date.today().year)


@dataclass
class GeneratedTestCase:
    tc_id: str
    pillar: str
    title: str
    method: str
    url: str
    auth_mode: str                       # NONE | USER | ADMIN | USER_B | INVALID_JWT | FORGED_ADMIN
    body: dict | list | str | None
    expected_status: list[int]
    expected_desc: str
    audit_note: str = "Passed Self-Audit Gate"
    needs_teardown: bool = False
    setup_js: list[str] = field(default_factory=list)
    setup_note: str = ""
    extra_asserts: list[str] = field(default_factory=list)


# ----------------------------------------------------------------------------------------------
# Stage 1 - parse ground truth
# ----------------------------------------------------------------------------------------------
def extract_srs_rules(srs_text: str, path: str) -> tuple[list[str], list[str]]:
    """Return (FR sections related to the endpoint, all SEC rows) read from the SRS README."""
    segments = [s for s in re.split(r"[/:]", path) if s and s not in ("api", "admin", "id")]
    keys: list[str] = []
    for seg in segments:
        keys.extend(KEYWORD_MAP.get(seg, [seg]))
    related: list[str] = []
    for sec in re.split(r"\n(?=###\s+FR-\d+)", srs_text):
        head = re.match(r"###\s+(FR-\d+):\s*(.+)", sec)
        if not head:
            continue
        if any(k in sec.lower() for k in keys):
            bullets = [ln.strip("- ").strip() for ln in sec.splitlines()[1:] if ln.strip().startswith("- ")][:2]
            related.append(f"{head.group(1)}: {head.group(2).strip()}" + (f" ({' | '.join(bullets)})" if bullets else ""))
    sec_rows = [f"{m.group(1)}: {m.group(2).strip()}"
                for m in re.finditer(r"^\|\s*(SEC-\d+)\s*\|\s*(.+?)\s*\|\s*$", srs_text, flags=re.MULTILINE)]
    return related, sec_rows


def parse_ground_truth(spec_path: Path, srs_path: Path, db_path: Path | None, target: str) -> EndpointIR:
    spec_text = spec_path.read_text(encoding="utf-8")
    srs_text = srs_path.read_text(encoding="utf-8") if srs_path.exists() else ""
    parts = target.strip().split(None, 1)
    if len(parts) != 2:
        raise ValueError(f"Target endpoint must be '<METHOD> <PATH>', got: {target}")
    method, raw_path = parts[0].upper(), parts[1].split("?")[0].strip()

    is_admin = "/admin/" in raw_path or (
        raw_path.startswith(("/api/products", "/api/categories", "/api/coupons"))
        and method in ("POST", "PUT", "DELETE")
    ) or (raw_path == "/api/coupons" and method == "GET")
    is_public = (raw_path.startswith("/api/products") and method == "GET") or (
        raw_path == "/api/categories" and method == "GET"
    ) or raw_path in ("/api/login", "/api/register", "/api/forgot-password", "/api/reset-password")
    auth_level = "ADMIN" if is_admin else ("PUBLIC" if is_public else "USER")

    idx = spec_text.find(raw_path)
    section_title = target
    body_sample: dict = {}
    query_params: list[str] = []
    if idx != -1:
        # Read only the text that follows the endpoint, up to the next heading, so the JSON sample
        # of the previous endpoint (e.g. cart body before checkout) is never picked up.
        window = re.split(r"\n#{2,3} ", spec_text[idx: idx + 900])[0]
        headings = re.findall(r"###\s+(.+)", spec_text[:idx])
        if headings:
            section_title = headings[-1].strip()
        query_params = list(dict.fromkeys(re.findall(r"\?([a-zA-Z0-9_]+)=", window)))
        json_match = re.search(r"```json\s*(\{.*?\})\s*```", window, flags=re.DOTALL)
        if json_match:
            try:
                body_sample = json.loads(json_match.group(1))
            except json.JSONDecodeError:
                body_sample = {}

    if ":id" in raw_path:
        mode = "pathid"
    elif method == "GET" and "search" in query_params:
        mode = "search"
    elif method in BODY_METHODS:
        mode = "body"
    else:
        mode = "plain"
    if mode != "body" and not (mode == "pathid" and method in BODY_METHODS):
        body_sample = {}

    seed_products = ["iPhone 15 Pro Max", "Samsung Galaxy S24 Ultra", "MacBook Pro M3"]
    seed_coupons = ["SAVE10", "BIGBUY", "VIP100", "EXPIRED"]
    db_columns: list[str] = []
    db_types: dict = {}
    if db_path and db_path.exists():
        db_src = db_path.read_text(encoding="utf-8")
        found_prods = re.findall(r"insertProduct\.run\('([^']+)'", db_src)
        if found_prods:
            seed_products = found_prods
        found_coupons = re.findall(r"insertCoupon\.run\('([^']+)'", db_src)
        if found_coupons:
            seed_coupons = found_coupons
        table = "coupons" if "coupon" in raw_path else (
            "orders" if "checkout" in raw_path or "order" in raw_path else "products")
        tbl = re.search(rf"CREATE TABLE {table}\s*\((.*?)\)`", db_src, flags=re.DOTALL)
        if tbl:
            for line in tbl.group(1).splitlines():
                m = re.match(r"\s*([a-zA-Z_][a-zA-Z0-9_]*)\s+([A-Za-z]+)", line)
                if m and m.group(1).upper() not in ("CREATE", "PRIMARY", "FOREIGN"):
                    db_columns.append(m.group(1))
                    db_types[m.group(1)] = SQL_TO_JSON.get(m.group(2).upper(), "string")

    srs_rules, sec_rules = extract_srs_rules(srs_text, raw_path)
    return EndpointIR(method=method, path=raw_path, section_title=section_title, auth_level=auth_level,
                      mode=mode, query_params=query_params, body_sample=body_sample,
                      seed_products=seed_products, seed_coupons=seed_coupons, db_columns=db_columns,
                      db_types=db_types, srs_rules=srs_rules, sec_rules=sec_rules)


def sanitize_baseline_body(ir: EndpointIR, suffix: str = "01") -> dict:
    """Self-audit rule: fix stale dates (e.g. 2025-01-31 in the spec) and isolate UNIQUE codes."""
    b = dict(ir.body_sample)
    if "expired_at" in b:
        b["expired_at"] = f"{ir.current_year + 1}-12-31"
    if "code" in b:
        b["code"] = f"GEN_{suffix}_{ir.current_year + 1}"
    return b


# ----------------------------------------------------------------------------------------------
# JavaScript snippets used by the generated Postman collection
# ----------------------------------------------------------------------------------------------
def js_pre(student_id: str) -> str:
    return ('const base = pm.environment.get("baseUrl") || "http://localhost:3000"; '
            f'const sid = pm.environment.get("studentId") || "{student_id}";')


def js_call(method: str, path_expr: str, *, auth_env: str | None = None, body_js: str | None = None,
            inner: str = "") -> str:
    hdr = '"X-Student-Id": sid, "Content-Type": "application/json"'
    if auth_env:
        hdr += f', "Authorization": "Bearer " + pm.environment.get("{auth_env}")'
    s = f'pm.sendRequest({{ url: base + {path_expr}, method: "{method}", header: {{ {hdr} }}'
    if body_js is not None:
        s += f', body: {{ mode: "raw", raw: JSON.stringify({body_js}) }}'
    return s + f' }}, function (err, res) {{ {inner} }});'


def factory_setup(ir: EndpointIR, student_id: str, *, delete_after_create: bool = False) -> tuple[list[str], str] | None:
    """Create the temporary resource a path-id endpoint needs. Stores its id in env variable genId."""
    pre = js_pre(student_id)
    year = ir.current_year + 1
    if "/admin/coupons" in ir.path:
        set_id = 'pm.environment.set("genId", String(id));'
        inner = ('if (err || !res.json().id) { pm.environment.set("genId", "0"); return; } '
                 'const id = res.json().id; ')
        inner += (js_call("DELETE", '"/api/admin/coupons/" + id', auth_env="adminToken", inner=set_id)
                  if delete_after_create else set_id)
        body = (f'{{code: "GEN" + Date.now(), type: "percent", discount_value: 5, min_order_amount: 0, '
                f'expired_at: "{year}-12-31", max_uses_per_user: 1}}')
        return [pre + " " + js_call("POST", '"/api/admin/coupons"', auth_env="adminToken", body_js=body, inner=inner)], \
            "Admin tạo coupon tạm" + (" rồi xóa trước khi gọi API" if delete_after_create else "")
    if ir.path.startswith("/api/products/"):
        inner = ('pm.environment.set("genId", (!err && res.json().id) ? String(res.json().id) : "0");')
        body = '{name: "GEN" + Date.now(), price: 1000, description: "", imageUrl: "", category_id: 1}'
        return [pre + " " + js_call("POST", '"/api/products"', auth_env="adminToken", body_js=body, inner=inner)], \
            "Admin tạo sản phẩm tạm"
    if ir.path.startswith("/api/orders/"):
        inner = ('pm.environment.set("genId", (!err && res.json().orderId) ? String(res.json().orderId) : "0");')
        checkout = js_call("POST", '"/api/checkout"', auth_env="userToken",
                           body_js='{total_amount: 1000, shipping_address: "123 Le Loi, TP.HCM"}', inner=inner)
        cart = js_call("POST", '"/api/cart"', auth_env="userToken",
                       body_js='{id: 1, name: "Seed", price: 1000, quantity: 1}', inner=checkout)
        return [pre + " " + cart], "User thêm 1 sản phẩm vào giỏ rồi checkout để có đơn hàng"
    return None


def user_b_setup(student_id: str) -> list[str]:
    login = js_call("POST", '"/api/login"', body_js='{email: em, password: "User1234!"}',
                    inner='pm.environment.set("genTokenB", (!err && res.json().token) ? res.json().token : "");')
    reg = js_call("POST", '"/api/register"', body_js='{name: "GenB", email: em, password: "User1234!"}', inner=login)
    return [js_pre(student_id) + ' const em = "genb" + Date.now() + "@eshop.com"; ' + reg]


def cart_setup(student_id: str) -> list[str]:
    return [js_pre(student_id) + " " + js_call(
        "POST", '"/api/cart"', auth_env="userToken",
        body_js='{id: 1, name: "Seed", price: 1000, quantity: 1}')]


A_JSON_CT = ('pm.test("__TC__: Content-Type là application/json", function () { '
             'pm.expect(pm.response.headers.get("Content-Type") || "").to.include("application/json"); });')
A_NO_SQLITE = ('pm.test("__TC__: Không rò rỉ SQLITE hay stack trace", function () { '
               'const t = pm.response.text(); pm.expect(t).to.not.include("SQLITE"); '
               'pm.expect(t).to.not.include("at Object"); });')
A_NO_USER_LEAK = ('pm.test("__TC__: Không lộ dữ liệu bảng users", function () { '
                  'pm.expect(pm.response.text()).to.not.include("@eshop.com"); });')
A_PRICE_NUMBER = ('pm.test("__TC__: price luôn là kiểu number", function () { if (pm.response.code === 200) { '
                  'const j = pm.response.json(); (Array.isArray(j) ? j : [j]).forEach(function (x) { '
                  'pm.expect(typeof x.price).to.eql("number"); }); } });')


def a_schema(schema: dict, label: str) -> str:
    return (f'pm.test("__TC__: JSON Schema {label}", function () {{ if (pm.response.code === 200) {{ '
            f'pm.response.to.have.jsonSchema({json.dumps(schema)}); }} }});')


def entity_schema(ir: EndpointIR) -> dict:
    props = {c: {"type": [t, "null"]} for c, t in ir.db_types.items()}
    return {"type": "object", "required": list(ir.db_columns), "properties": props, "additionalProperties": False}


def a_tamper_check(student_id: str) -> str:
    return ('pm.test("__TC__: Server tự tính lại total_amount (không tin giá trị client)", function (done) { '
            'try { if (pm.response.code !== 200) { return done(); } '
            f'{js_pre(student_id)} const oid = pm.response.json().orderId; '
            'pm.sendRequest({ url: base + "/api/orders/" + oid, method: "GET", header: { "X-Student-Id": sid, '
            '"Authorization": "Bearer " + pm.environment.get("userToken") } }, function (err, res) { '
            'try { pm.expect(res.json().total_amount).to.not.eql(1); done(); } catch (e) { done(e); } }); '
            '} catch (e) { done(e); } });')


# ----------------------------------------------------------------------------------------------
# Stage 2 + 3 - generate candidate cases and apply the self-audit gate
# ----------------------------------------------------------------------------------------------
def generate_test_suite(ir: EndpointIR, student_id: str) -> list[GeneratedTestCase]:
    cases: list[GeneratedTestCase] = []
    seen: set[tuple] = set()
    default_auth = {"ADMIN": "ADMIN", "USER": "USER"}.get(ir.auth_level, "NONE")
    sub_path = lambda v: "{{baseUrl}}" + ir.path.replace(":id", v)   # noqa: E731

    def add(pillar: str, title: str, *, method: str | None = None, url: str | None = None,
            auth: str | list | None = None, body: dict | list | str | None = None, status: list[int], desc: str,
            audit: str = "Validated against Spec & Seed DB", teardown: bool = False,
            setup: list[str] | None = None, setup_note: str = "", asserts: list[str] | None = None) -> None:
        m = method or ir.method
        eff_url = url or (sub_path(NONEXISTENT_ID) if ir.mode == "pathid" else "{{baseUrl}}" + ir.path)
        eff_body = body if m in BODY_METHODS else None          # gate: body only on POST/PUT/PATCH
        eff_auth = auth if auth is not None else default_auth
        if setup is None and "/checkout" in ir.path and any(s in (200, 201) for s in status) and eff_auth == "USER":
            setup, setup_note = cart_setup(student_id), "User thêm 1 sản phẩm vào giỏ trước khi checkout"
        setup = ["{ " + s + " }" for s in (setup or [])]       # block scope: several setup snippets can coexist
        sig = (m, eff_url, json.dumps(eff_body, sort_keys=True), eff_auth, tuple(setup or []), tuple(asserts or []))
        if sig in seen:                                          # gate: never pad with duplicate requests
            return
        seen.add(sig)
        cases.append(GeneratedTestCase(
            tc_id=f"TC-GEN-{len(cases) + 1:02d}", pillar=pillar, title=title.replace('"', "'"), method=m,
            url=eff_url, auth_mode=eff_auth, body=eff_body, expected_status=status, expected_desc=desc,
            audit_note=audit, needs_teardown=teardown, setup_js=setup or [], setup_note=setup_note,
            extra_asserts=asserts or []))

    def bad_str_body(suffix: str, payload: str) -> dict:
        b = sanitize_baseline_body(ir, suffix)
        for k, v in b.items():
            if isinstance(v, str) and k != "expired_at":
                b[k] = payload
                break
        return b

    def injected(kind: str):
        """(url, body) that carries an adversarial value for the endpoint mode, or None if not applicable."""
        payloads = {"sqli": ("O'Reilly", "test' OR '1'='1'; --"),
                    "union": ("zz' UNION SELECT 1,email,password,4,5,6 FROM users--",) * 2,
                    "xss": ("<script>alert(1)</script>",) * 2,
                    "chars": ("'\"\\;",) * 2,
                    "large": ("a" * 4096, "a" * 4096)}
        raw = payloads[kind][0] if ir.mode in ("search", "pathid") else payloads[kind][1]
        enc = "".join(c if c.isalnum() else f"%{ord(c):02X}" for c in raw) if kind != "large" else raw
        if ir.mode == "search":
            return f"{{{{baseUrl}}}}{ir.path}?search={enc}", None
        if ir.mode == "pathid":
            return sub_path(enc), None
        if ir.mode == "body":
            return None, bad_str_body(f"INJ_{kind.upper()}", raw)
        return None

    # ---------------- Pillar 1: equivalence partitions & boundary values ----------------
    if ir.mode == "search":
        kw = ir.seed_products[0]
        first = kw.split()[0]
        second = ir.seed_products[1].split()[0] if len(ir.seed_products) > 1 else first
        s = lambda v: f"{{{{baseUrl}}}}{ir.path}?search={v}"      # noqa: E731
        add("EP (Baseline)", "Không truyền search: trả toàn bộ danh sách", status=[200],
            desc="Trả về JSON array chứa toàn bộ bản ghi khởi tạo", asserts=[A_JSON_CT])
        add("BVA (len=0)", "search rỗng (?search=)", url=s(""), status=[200], desc="Trả về toàn bộ danh sách")
        add("EP (Whitespace)", "search chỉ có khoảng trắng", url=s("%20%20%20"), status=[200], desc="Mảng rỗng, không lỗi 500")
        add("EP (Exact Match)", f"Khớp chính xác tên có thật ({kw})", url=s(kw.replace(" ", "%20")), status=[200],
            desc=f"Trả đúng phần tử '{kw}' (đối chiếu từ database.js)", audit="Self-Audit: keyword lấy từ seed thật")
        add("EP (Prefix)", f"Theo từ đầu tiên ({first})", url=s(first), status=[200], desc=f"Mọi kết quả chứa '{first}'")
        add("EP (Other Seed)", f"Theo từ khóa seed thứ hai ({second})", url=s(second), status=[200],
            desc=f"Trả về sản phẩm chứa '{second}'")
        add("EP (Lowercase)", f"Chữ thường ({first.lower()})", url=s(first.lower()), status=[200], desc="Không phân biệt hoa thường ASCII")
        add("EP (Uppercase)", f"Chữ IN HOA ({first.upper()})", url=s(first.upper()), status=[200], desc="Không phân biệt hoa thường ASCII")
        add("EP (Mixed Case)", "Chữ hoa thường lẫn lộn (iPhOnE)", url=s("iPhOnE"), status=[200], desc="Khớp không phân biệt hoa thường")
        add("EP (Surrounding Spaces)", "Từ khóa có khoảng trắng hai đầu", url=s(f"%20{first}%20"), status=[200],
            desc="Hệ thống xử lý nhất quán, không lỗi 500")
        add("EP (Digits Only)", "Từ khóa chỉ gồm chữ số (15)", url=s("15"), status=[200], desc="Tìm theo tên, không nhầm với id/price")
        add("EP (UTF-8 Vietnamese)", "Tiếng Việt có dấu chuẩn UTF-8 (Bàn phím)", url=s("B%C3%A0n%20ph%C3%ADm"), status=[200],
            desc="Giải mã UTF-8 đúng và trả về sản phẩm khớp")
        add("EP (Unaccented ASCII)", "Từ không dấu trên chuỗi có dấu (Ban phim)", url=s("Ban%20phim"), status=[200],
            desc="Trả [] theo đối sánh mặc định", audit="Self-Audit: tránh giả định tìm kiếm bỏ dấu")
        add("EP (Empty State)", "Từ khóa không tồn tại", url=s("NonExistent999"), status=[200], desc="Mảng JSON rỗng []")
        add("EP (URL Special Chars)", "Ký tự đặc biệt mã hóa URL (+, &, @)", url=s("C%2B%2B%26Java%40"), status=[200], desc="Xử lý an toàn, trả []")
        add("BVA (len=1)", "Độ dài tối thiểu dương (?search=a)", url=s("a"), status=[200], desc="Danh sách bản ghi chứa 'a'")
        add("BVA (len=255)", "Biên độ dài tên sản phẩm (255)", url=s("a" * 255), status=[200], desc="Mảng rỗng ổn định")
        add("BVA (len=256)", "Ngay trên biên 255 (256 ký tự)", url=s("a" * 256), status=[200],
            desc="200 kèm [] (không áp lỗi 400 của POST sang GET)", audit="Self-Audit: sửa kỳ vọng 400 thành 200 cho GET")
        add("EP (Unknown Param)", "Tham số ngoài đặc tả (?unknown_filter=1)", url=f"{{{{baseUrl}}}}{ir.path}?unknown_filter=1",
            status=[200], desc="Bỏ qua tham số lạ, trả đủ danh sách", audit="Self-Audit: kiểm thử chịu lỗi thuộc tính lạ")
        add("Engine Edge (SQLite LIKE _)", "Ký tự '_' là wildcard 1 ký tự (iPhone_15)", url=s("iPhone_15"), status=[200],
            desc="'_' phải được escape, không khớp khoảng trắng; kỳ vọng []",
            asserts=['pm.test("__TC__: Không khớp nhầm wildcard", function () { pm.expect(pm.response.json().length).to.eql(0); });'])
        add("Engine Edge (SQLite LIKE %)", "Ký tự '%' là wildcard (search=%25)", url=s("%25"), status=[200],
            desc="'%' phải được escape; kỳ vọng []",
            asserts=['pm.test("__TC__: Không trả toàn bộ danh sách", function () { pm.expect(pm.response.json().length).to.eql(0); });'])
        add("Engine Edge (UTF-8 Upper)", "Tiếng Việt viết HOA có dấu (BÀN PHÍM)", url=s("B%C3%80N%20PH%C3%8DM"), status=[200],
            desc="Kỳ vọng khớp 'Bàn phím...' (SQLite LIKE mặc định chỉ ASCII)",
            asserts=['pm.test("__TC__: Có kết quả cho chữ HOA tiếng Việt", function () { pm.expect(pm.response.json().length).to.be.above(0); });'])
        add("Engine Edge (Unicode NFD)", "Chữ tổ hợp NFD (Ba\u0300n phi\u0301m)", url=s("Ba%CC%80n%20phi%CC%81m"), status=[200],
            desc="Kỳ vọng khớp sau khi chuẩn hóa NFC",
            asserts=['pm.test("__TC__: Có kết quả cho NFD", function () { pm.expect(pm.response.json().length).to.be.above(0); });'])
        add("Engine Edge (Null Byte)", "Null-byte trong từ khóa (%00MacBook)", url=s("%00MacBook"), status=[200, 400],
            desc="Không lỗi 500 do cắt chuỗi C của driver", asserts=[A_NO_SQLITE])
        add("Engine Edge (Emoji UTF-8)", "Ký tự 4 byte UTF-8 trong từ khóa", url=s("%F0%9F%93%B1"), status=[200], desc="Trả [] ổn định")
    elif ir.mode == "pathid":
        bad_ids = [("zero", "0", [400, 404]), ("negative", "-1", [400, 404]), ("non-numeric", "abc", [400, 404]),
                   ("decimal", "1.5", [400, 404]), ("int32 overflow", "2147483648", [400, 404]),
                   ("huge number", "9" * 20, [400, 404]), ("whitespace", "%20", [400, 404]),
                   ("hex literal", "0x10", [400, 404]), ("scientific", "1e3", [400, 404]),
                   ("NaN", "NaN", [400, 404]), ("null literal", "null", [400, 404]),
                   ("boolean literal", "true", [400, 404]), ("Unicode", "%E1%BB%91", [400, 404]),
                   ("path traversal", "..%2F..%2Fetc%2Fpasswd", [400, 404]), ("very long", "9" * 4096, [400, 404, 414]),
                   ("space inside", "1%202", [400, 404]), ("comma list", "1%2C2", [400, 404]),
                   ("semicolon", "1%3B", [400, 404]), ("negative zero", "-0", [400, 404]),
                   ("double minus", "--1", [400, 404]), ("quote", "%27", [400, 404]),
                   ("backslash", "%5C", [400, 404]), ("percent sign", "%25", [400, 404]),
                   ("4-byte UTF-8", "%F0%9F%93%B1", [400, 404])]
        add("EP (Not Found)", f"id không tồn tại ({NONEXISTENT_ID})", status=[404], desc="404 Not Found, JSON rõ ràng",
            asserts=[A_JSON_CT, A_NO_SQLITE])
        for label, val, exp in bad_ids:
            add(f"BVA/EP (id {label})", f"id không hợp lệ dạng {label}", url=sub_path(val), status=exp,
                desc="Từ chối 400/404, không 200 và không lỗi 500", asserts=[A_NO_SQLITE])
        if ir.method == "GET" and ir.auth_level == "PUBLIC":
            for good in ("1", "2"):
                add("EP (Existing id)", f"id có thật ({good}) trả đúng bản ghi", url=sub_path(good), status=[200],
                    desc="Trả đúng 1 bản ghi, kiểu dữ liệu nhất quán với danh sách",
                    asserts=[A_JSON_CT, A_PRICE_NUMBER] + ([a_schema(entity_schema(ir), "bản ghi chuẩn")] if ir.db_columns else []))
        fac = factory_setup(ir, student_id)
        if fac and ir.method == "DELETE":
            add("State (S1 -> S3 Delete)", "Xóa bản ghi đang tồn tại", url=sub_path("{{genId}}"), status=[200, 204],
                setup=fac[0], setup_note=fac[1], desc="Xóa thành công, trả 200/204")
            dd = factory_setup(ir, student_id, delete_after_create=True)
            add("State (S3 -> S3 Double Delete)", "Xóa lần hai bản ghi đã bị xóa", url=sub_path("{{genId}}"), status=[404],
                setup=dd[0], setup_note=dd[1], desc="Từ chối thao tác lặp: 404 Not Found")
        if fac and ir.method == "GET":
            add("EP (Own Resource)", "Người sở hữu đọc bản ghi của chính mình", url=sub_path("{{genId}}"), status=[200],
                setup=fac[0], setup_note=fac[1], desc="Trả đúng bản ghi",
                asserts=[A_JSON_CT] + ([a_schema(entity_schema(ir), "bản ghi chuẩn")] if ir.db_columns else []))
    elif ir.mode == "body":
        base1 = sanitize_baseline_body(ir, "OK1")
        add("EP (Valid Baseline 1)", "Thực thi thành công với bộ tham số hợp lệ", body=base1, status=[200, 201],
            desc="Tạo/xử lý thành công và trả ID hợp lệ", teardown=True,
            audit=f"Self-Audit: ngày hết hạn đổi sang {ir.current_year + 1}-12-31, gắn Teardown", asserts=[A_JSON_CT])
        base2 = sanitize_baseline_body(ir, "OK2")
        if "type" in base2:
            base2["type"], base2["discount_value"] = "fixed", 50000
        add("EP (Valid Variant 2)", "Phân vùng hợp lệ thứ hai", body=base2, status=[200, 201],
            desc="Xử lý thành công phân vùng hợp lệ 2", teardown=True)
        add("EP (Empty Payload)", "Body rỗng {}", body={}, status=[400], desc="400 do thiếu toàn bộ trường bắt buộc")
        for fname, sample in list(ir.body_sample.items()):
            b_missing = sanitize_baseline_body(ir, f"MISS_{fname[:4].upper()}")
            b_missing.pop(fname, None)
            add(f"EP (Missing {fname})", f"Đơn lỗi: thiếu trường '{fname}'", body=b_missing, status=[400],
                desc=f"Từ chối thiếu '{fname}' (Single-Fault)")
            if isinstance(sample, str):
                b_empty = sanitize_baseline_body(ir, f"EMP_{fname[:4].upper()}")
                b_empty[fname] = ""
                add(f"BVA ({fname}='')", f"Chuỗi rỗng ở '{fname}'", body=b_empty, status=[400], desc=f"Từ chối chuỗi rỗng ở '{fname}'")
                for label, val in ("chỉ có khoảng trắng", "   "), ("null", None):
                    b_ws = sanitize_baseline_body(ir, f"WS_{fname[:4].upper()}_{label[:2]}")
                    b_ws[fname] = val
                    add(f"EP ({fname} {label})", f"'{fname}' {label}", body=b_ws, status=[400],
                        desc=f"Từ chối giá trị {label} ở '{fname}'")
                if fname == "code" and ir.seed_coupons:
                    b_dup = sanitize_baseline_body(ir, "DUP")
                    b_dup["code"] = ir.seed_coupons[0]
                    add("EP (Duplicate UNIQUE)", f"Trùng mã seed '{ir.seed_coupons[0]}'", body=b_dup, status=[400, 409],
                        desc="Từ chối trùng khóa UNIQUE, không lỗi 500", asserts=[A_NO_SQLITE])
                    b_low = sanitize_baseline_body(ir, "LOW")
                    b_low["code"] = ir.seed_coupons[0].lower()
                    add("EP (Case Variant UNIQUE)", f"Mã seed viết thường ('{ir.seed_coupons[0].lower()}')", body=b_low,
                        status=[400, 409], desc="Không lách được ràng buộc UNIQUE bằng chữ hoa/thường")
                if fname == "type":
                    b_enum = sanitize_baseline_body(ir, "ENUM")
                    b_enum["type"] = "invalid_enum_value"
                    add("EP (Invalid Enum)", "Giá trị ngoài tập cho phép của 'type'", body=b_enum, status=[400], desc="Từ chối sai enum")
                if "expired" in fname or "date" in fname:
                    b_date = sanitize_baseline_body(ir, "BADDATE")
                    b_date[fname] = "not-a-valid-date"
                    add("EP (Invalid Date)", f"Định dạng ngày sai ở '{fname}'", body=b_date, status=[400], desc="Từ chối sai định dạng ngày")
                    b_imp = sanitize_baseline_body(ir, "IMPDATE")
                    b_imp[fname] = f"{ir.current_year + 1}-02-30"
                    add("EP (Impossible Date)", f"Ngày không có trên lịch ({ir.current_year + 1}-02-30)", body=b_imp,
                        status=[400], desc="Từ chối ngày phi thực tế", teardown=True)
            elif isinstance(sample, (int, float)):
                for bval, label in [(0, "0"), (-10, "âm (-10)"), (1.5, "số thực 1.5")]:
                    b_num = sanitize_baseline_body(ir, f"NUM_{fname[:3].upper()}_{abs(int(bval))}")
                    b_num[fname] = bval
                    ok = fname == "min_order_amount" and bval == 0
                    add(f"BVA ({fname}={bval})", f"Giá trị biên {label} ở '{fname}'", body=b_num,
                        status=[200, 201] if ok else [400], desc=f"Kiểm chứng ràng buộc miền số ở '{fname}'", teardown=ok)
                b_huge = sanitize_baseline_body(ir, f"HUGE_{fname[:3].upper()}")
                b_huge[fname] = 10 ** 20
                add(f"BVA ({fname} huge)", f"Số rất lớn (10^20) ở '{fname}'", body=b_huge, status=[400],
                    desc=f"Từ chối số vượt miền hợp lý ở '{fname}'")
                for label, val in ("chuỗi chữ (type confusion)", "bon_trieu_dong"), ("null", None):
                    b_tc = sanitize_baseline_body(ir, f"TC_{fname[:3].upper()}_{label[:2]}")
                    b_tc[fname] = val
                    add(f"EP ({fname} {label})", f"'{fname}' là {label}", body=b_tc, status=[400],
                        desc=f"Từ chối kiểu dữ liệu sai ở '{fname}' (SQLite không ép kiểu cột)", asserts=[A_NO_SQLITE])
        b_unknown = sanitize_baseline_body(ir, "UNKPROP")
        b_unknown["unlisted_extra_field"] = "ignored_safely"
        add("EP (Unknown Property)", "Thuộc tính dư ngoài đặc tả", body=b_unknown, status=[200, 201],
            desc="Bỏ qua thuộc tính lạ mà không gãy câu lệnh SQL", audit="Self-Audit: chịu lỗi thuộc tính lạ", teardown=True)
        add("EP (Malformed JSON)", "Body không phải JSON hợp lệ", body='{"a":', status=[400],
            desc="400, không lộ stack trace", asserts=[A_NO_SQLITE])
        add("EP (Array Root)", "Gốc JSON là mảng thay vì object", body=[], status=[400], desc="Từ chối gốc JSON sai kiểu")
        add("EP (String Root)", "Gốc JSON là chuỗi", body='"text"', status=[400], desc="Từ chối gốc JSON sai kiểu")
        b_big = sanitize_baseline_body(ir, "BIGBODY")
        for k, v in b_big.items():
            if isinstance(v, str) and k != "expired_at":
                b_big[k] = "x" * 120000
                break
        add("BVA (Oversized Body)", "Body lớn hơn 100 KB", body=b_big, status=[400, 413],
            desc="Từ chối body vượt giới hạn của body-parser (413)", asserts=[A_NO_SQLITE])
    # mode == "plain": no parameter to partition, only auth/verb/schema cases below

    # ---------------- Pillar 2: state transitions (only endpoints that change state) ----------------
    if ir.mode == "body":
        b = sanitize_baseline_body(ir, "ST1")
        add("State (S0 -> S1 Create)", "Tạo mới rồi xác nhận trả về id", body=b, status=[200, 201],
            desc="Bản ghi mới được tạo và có id", teardown=True,
            asserts=['pm.test("__TC__: Phản hồi có id hoặc orderId", function () { if (pm.response.code < 300) { '
                     'const j = pm.response.json(); pm.expect(j.id || j.orderId).to.exist; } });'])
        if "code" in ir.body_sample or "/checkout" in ir.path:
            twice = js_pre(student_id) + " " + js_call(
                ir.method, f'"{ir.path}"', auth_env="adminToken" if ir.auth_level == "ADMIN" else "userToken",
                body_js=json.dumps(sanitize_baseline_body(ir, "ST2")))
            add("State (S1 -> S1 Double Submit)", "Gửi lại đúng request đã thành công",
                body=sanitize_baseline_body(ir, "ST2"), status=[400, 409],
                setup=[twice], setup_note="Gửi request lần 1 trước khi gửi lần 2",
                desc="Lần 2 phải bị từ chối (UNIQUE hoặc giỏ đã rỗng sau checkout)", teardown=True)
        for verb in ("PATCH", "PUT", "DELETE"):
            add(f"State (Unsupported Verb {verb})", f"{verb} trên tài nguyên không có id", method=verb, status=[404, 405],
                desc="404/405, không xóa hay ghi đè dữ liệu nào")
    elif ir.mode == "pathid":
        for verb in [v for v in ("POST", "PATCH", "GET") if v != ir.method]:
            add(f"State (Unsupported Verb {verb})", f"{verb} trên tài nguyên theo id", method=verb, status=[404, 405],
                desc="404/405, không thay đổi dữ liệu")
    if ir.mode == "search":
        add("State (Unsupported Verb PATCH)", "PATCH trên endpoint tìm kiếm", method="PATCH", status=[404, 405], desc="404/405")
        add("State (HEAD)", "HEAD trên endpoint tìm kiếm", method="HEAD", status=[200], desc="Express tự ánh xạ HEAD sang GET")
    add("State (CORS Preflight)", "OPTIONS (CORS preflight)", method="OPTIONS", status=[200, 204],
        desc="Server trả preflight hợp lệ, không lỗi 500")

    # ---------------- Pillar 3: security (SEC-01..SEC-07) ----------------
    body_for_auth = sanitize_baseline_body(ir, "SECA") if ir.mode == "body" else None
    resource_url = sub_path("{{genId}}") if (ir.mode == "pathid" and factory_setup(ir, student_id)) else None
    fac_sec = factory_setup(ir, student_id) if resource_url else None
    if ir.auth_level in ("USER", "ADMIN"):
        add("Security (SEC-02 No Token)", "Không gửi Authorization", auth="NONE", body=body_for_auth, url=resource_url,
            setup=fac_sec[0] if fac_sec else None, setup_note=fac_sec[1] if fac_sec else "", status=[401],
            desc="401 Unauthorized theo SEC-02")
        add("Security (SEC-02 Invalid JWT)", "JWT sai chữ ký hoặc hỏng cấu trúc", auth="INVALID_JWT", body=body_for_auth,
            url=resource_url, setup=fac_sec[0] if fac_sec else None, setup_note=fac_sec[1] if fac_sec else "",
            status=[401, 403], desc="Middleware từ chối chữ ký không hợp lệ")
    else:
        add("Security (SEC-02 Public Resilience)", "Endpoint công khai khi gửi kèm JWT không hợp lệ", auth="INVALID_JWT",
            status=[200, 404] if ir.mode == "pathid" else [200], desc="Không sập middleware trên API công khai")
        if ir.mode == "search":
            add("Security (HPP)", "Lặp tham số truy vấn (?search=a&search=b)", url=f"{{{{baseUrl}}}}{ir.path}?search=a&search=b",
                status=[200, 400], desc="Không lỗi 500 TypeError trên Express", asserts=[A_NO_SQLITE])
    if ir.auth_level == "ADMIN":
        add("Security (SEC-03 & FR-12 RBAC)", "User thường (role='user') gọi API Admin", auth="USER", body=body_for_auth,
            url=resource_url, setup=fac_sec[0] if fac_sec else None, setup_note=fac_sec[1] if fac_sec else "",
            status=[403], desc="Phải kiểm tra role === 'admin' và trả 403 Forbidden", teardown=True)
        add("Security (SEC-03 Forged Admin JWT)", "JWT tự sửa thành role='admin' với chữ ký giả", auth="FORGED_ADMIN",
            body=body_for_auth, url=resource_url, setup=fac_sec[0] if fac_sec else None,
            setup_note=fac_sec[1] if fac_sec else "", status=[401, 403], desc="Từ chối token giả quyền quản trị")
    if ir.mode == "pathid" and ir.auth_level == "USER" and fac_sec:
        add("Security (IDOR cross-user)", "User khác đọc tài nguyên của người sở hữu", auth="USER_B", url=resource_url,
            setup=fac_sec[0] + user_b_setup(student_id), setup_note=fac_sec[1] + "; đăng ký User B",
            status=[403, 404], desc="Từ chối đọc chéo tài khoản (SEC-02): 403/404")
    if ir.mode == "body" and "total_amount" in ir.body_sample:
        tb = sanitize_baseline_body(ir, "TAMPER")
        tb["total_amount"] = 1
        add("Security (Price Tampering)", "Client gửi total_amount = 1", body=tb, status=[200, 400],
            desc="Server phải tự tính lại tổng tiền từ giỏ hàng (FR-08)", asserts=[a_tamper_check(student_id)])
    if ir.mode == "body":
        mb = sanitize_baseline_body(ir, "MASS")
        mb.update({"id": 999, "role": "admin", "status": "delivered", "user_id": 1})
        add("Security (Mass Assignment)", "Gửi kèm id/role/status/user_id do client tự đặt", body=mb, status=[200, 201, 400],
            desc="Bỏ qua hoặc từ chối các trường nhạy cảm", teardown=True,
            asserts=['pm.test("__TC__: Không phản chiếu role=admin", function () { '
                     'pm.expect(pm.response.text()).to.not.include(\'"role":"admin"\'); });'])
    for kind, title, extra in [
        ("sqli", "Parameterized query với dấu nháy đơn và biểu thức SQL", [A_NO_SQLITE]),
        ("union", "Chống UNION SELECT dò bảng users (SEC-01, SEC-05)", [A_NO_SQLITE, A_NO_USER_LEAK]),
        ("xss", "Phản hồi giữ application/json khi đầu vào chứa thẻ script (SEC-04)", [A_JSON_CT]),
        ("chars", "Chống rò rỉ stack trace khi đầu vào dị dạng", [A_NO_SQLITE]),
        ("large", "Chuỗi đầu vào 4096 ký tự không làm server treo", [A_NO_SQLITE]),
    ]:
        inj = injected(kind)
        if inj:
            url, body = inj
            add(f"Security ({kind})", title, url=url, body=body, status=[200, 201, 400, 404, 413, 414], teardown=True,
                desc="Không lỗi 500, không rò rỉ dữ liệu", asserts=extra)

    # ---------------- Pillar 4: JSON schema validation ----------------
    schema_url = resource_url if (ir.mode == "pathid" and ir.method == "GET" and resource_url) else None
    schema = entity_schema(ir) if ir.db_columns else {"type": ["object", "array"]}
    if ir.mode == "search":
        add("Schema (List Items)", "Mỗi phần tử danh sách khớp lược đồ bảng", status=[200],
            desc="Mảng các bản ghi đúng kiểu, không thừa cột",
            asserts=[a_schema({"type": "array", "items": schema}, "danh sách")])
        add("Schema (Price Type)", "Trường price là số ở mọi phần tử", status=[200], desc="price kiểu number", asserts=[A_PRICE_NUMBER])
    elif ir.mode == "body":
        add("Schema (Success Shape)", "Phản hồi thành công là JSON object có id", body=sanitize_baseline_body(ir, "SCH1"),
            status=[200, 201], desc="Object JSON hợp lệ", teardown=True,
            asserts=[A_JSON_CT, 'pm.test("__TC__: Body là object", function () { if (pm.response.code < 300) { '
                     'pm.expect(pm.response.json()).to.be.an("object"); } });'])
    add("Schema (Error Payload Shape)", "Phản hồi lỗi là JSON nhất quán, không lộ thông tin",
        auth="NONE", url=None if ir.mode != "search" else f"{{{{baseUrl}}}}{ir.path}?search=EmptyCheck999",
        body={} if ir.mode == "body" else None, status=[401] if ir.auth_level != "PUBLIC" else [200, 404],
        desc="Cấu trúc lỗi chuẩn, không SQLITE", asserts=[A_NO_SQLITE])
    if schema_url:
        add("Schema (Entity Strict)", "Bản ghi không thừa cột nhạy cảm (additionalProperties=false)", url=schema_url,
            setup=fac_sec[0] if fac_sec else None, setup_note=fac_sec[1] if fac_sec else "", status=[200],
            desc="Không có trường ngoài danh mục đặc tả", asserts=[a_schema(schema, "bản ghi chuẩn, không thừa cột")])
    return cases


# ----------------------------------------------------------------------------------------------
# Stage 4 - export Markdown + Postman collection
# ----------------------------------------------------------------------------------------------
def export_outputs(ir: EndpointIR, cases: list[GeneratedTestCase], student_id: str, out_dir: Path,
                   warn_fewer: bool) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = f"{ir.method}_{ir.path.strip('/').replace('/', '_').replace(':', '')}"
    md_path = out_dir / f"Generated_{slug}_Cases.md"
    json_path = out_dir / f"Generated_{slug}_Collection.json"

    lines = [
        f"# Bộ Ca Kiểm thử Sinh Tự động - `{ir.method} {ir.path}` ({ir.section_title})",
        "",
        "- **Sinh bởi:** `eshop-api-test-generator` (Agent Skill, bộ sinh dựa trên quy tắc, không gọi LLM)",
        f"- **Mã số sinh viên:** `{student_id}` (`X-Student-Id: {student_id}`)",
        f"- **Mức phân quyền phát hiện từ đặc tả:** `{ir.auth_level}` (dạng endpoint: `{ir.mode}`)",
        f"- **Cột CSDL đối chiếu (`database.js`):** `{', '.join(ir.db_columns) or 'N/A'}`",
        f"- **Số ca (request độc lập, không nhân bản):** **{len(cases)} ca** (yêu cầu `>= {MIN_CASES}`)"
        + ("  - CẢNH BÁO: dưới ngưỡng, chạy với --allow-fewer" if warn_fewer else ""),
        "",
        "## Ràng buộc SRS liên quan (trích từ README.md của SUT)",
    ]
    lines += [f"- {r}" for r in ir.srs_rules] or ["- (không tìm thấy mục FR khớp với đường dẫn)"]
    lines += ["", "## Yêu cầu bảo mật áp dụng"] + [f"- {r}" for r in ir.sec_rules]
    lines += ["", "| Mã TC | Nhóm Kỹ thuật | Tên Ca Kiểm thử | Request | Tiền điều kiện | Expected Status | Kỳ vọng & Ghi chú Self-Audit |",
              "| :--- | :--- | :--- | :--- | :--- | :---: | :--- |"]
    for c in cases:
        req = f"`{c.method} {c.url if len(c.url) < 140 else c.url[:140] + '...'}`"
        if c.body is not None:
            shown = json.dumps(c.body, ensure_ascii=False)
            req += f" Body: `{shown if len(shown) < 200 else shown[:160] + '... (rút gọn)'}`"
        lines.append(f"| **{c.tc_id}** | {c.pillar} | {c.title} | {req} | {c.setup_note or '-'} | "
                     f"`{'/'.join(str(s) for s in c.expected_status)}` | {c.expected_desc} *({c.audit_note})* |")
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    auth_header = {
        "ADMIN": "Bearer {{adminToken}}", "USER": "Bearer {{userToken}}", "USER_B": "Bearer {{genTokenB}}",
        "INVALID_JWT": "Bearer invalid.jwt.token",
        "FORGED_ADMIN": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJpZCI6Miwicm9sZSI6ImFkbWluIn0.bad",
    }
    items = []
    for c in cases:
        headers = []
        if c.body is not None:
            headers.append({"key": "Content-Type", "value": "application/json", "type": "text"})
        if c.auth_mode in auth_header:
            headers.append({"key": "Authorization", "value": auth_header[c.auth_mode], "type": "text"})
        test_lines = [f'pm.test("{c.tc_id}: {c.title}", function () {{',
                      f"    pm.expect(pm.response.code).to.be.oneOf({json.dumps(c.expected_status)});", "});"]
        test_lines += [a.replace("__TC__", c.tc_id) for a in c.extra_asserts]
        if c.needs_teardown and ir.mode == "body" and "coupons" in ir.path:
            test_lines += [
                "if (pm.response.code === 200 || pm.response.code === 201) {",
                "    try {",
                "        const cid = pm.response.json().id;",
                '        if (cid > 4) pm.sendRequest({ url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid, '
                'method: "DELETE", header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), '
                f'"X-Student-Id": "{student_id}" }} }}, function () {{}});',
                "    } catch (e) {}",
                "}",
            ]
        req_obj: dict = {"method": c.method, "header": headers, "url": c.url}
        if c.body is not None:
            req_obj["body"] = {"mode": "raw", "raw": c.body if isinstance(c.body, str) else json.dumps(c.body, ensure_ascii=False, indent=2),
                               "options": {"raw": {"language": "json"}}}
        item = {"name": f"{c.tc_id}: {c.title}",
                "event": [{"listen": "test", "script": {"type": "text/javascript", "exec": test_lines}}],
                "request": req_obj, "response": []}
        if c.setup_js:
            item["event"].insert(0, {"listen": "prerequest", "script": {"type": "text/javascript", "exec": c.setup_js}})
        items.append(item)

    ensure_token = (
        'function ensureToken(tokenVar, emailVar, passVar, defEmail, defPass) { '
        'if (pm.environment.get(tokenVar)) { return; } '
        'pm.sendRequest({ url: base + "/api/login", method: "POST", header: { "Content-Type": "application/json", '
        '"X-Student-Id": sid }, body: { mode: "raw", raw: JSON.stringify({ email: pm.environment.get(emailVar) || defEmail, '
        'password: pm.environment.get(passVar) || defPass }) } }, function (err, res) { '
        'if (!err && res.code === 200) { pm.environment.set(tokenVar, res.json().token); } }); }')
    col = {
        "info": {
            "_postman_id": f"{student_id}-generated-{slug.lower()}",
            "name": f"Generated_Suite_{slug}_{student_id}",
            "description": f"Auto-generated test suite for {ir.method} {ir.path}. Run with an environment that defines "
                           "baseUrl/studentId (and optionally adminEmail/adminPassword/userEmail/userPassword).",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {"listen": "prerequest", "script": {"type": "text/javascript", "exec": [
                js_pre(student_id),
                'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
                "console.log(`[Generator X-Student-Id: ${sid}] ${pm.request.method} ${pm.request.url.toString()}`);",
                ensure_token,
                'ensureToken("adminToken", "adminEmail", "adminPassword", "admin@eshop.com", "Admin123!");',
                'ensureToken("userToken", "userEmail", "userPassword", "test@eshop.com", "Test1234!");',
            ]}},
            {"listen": "test", "script": {"type": "text/javascript", "exec": [
                f'const sid = pm.environment.get("studentId") || "{student_id}";',
                'pm.test("X-Student-Id present on request", function () { '
                'pm.expect(pm.request.headers.get("X-Student-Id")).to.eql(sid); });',
            ]}},
        ],
        "item": items,
    }
    json_path.write_text(json.dumps(col, ensure_ascii=False, indent=2), encoding="utf-8")
    return md_path, json_path


# ----------------------------------------------------------------------------------------------
# Stage 5 - optional live verification with Newman
# ----------------------------------------------------------------------------------------------
def verify_with_newman(collection: Path, env: Path) -> int:
    newman = shutil.which("newman")
    if not newman:
        print("[SKIP] newman not found on PATH (npm install -g newman).")
        return 0
    report = Path(tempfile.gettempdir()) / f"{collection.stem}_verify.json"
    subprocess.run([newman, "run", str(collection), "-e", str(env), "-r", "json", "--reporter-json-export", str(report),
                    "--silent"], check=False)
    if not report.exists():
        print("[FAIL] Newman produced no report (is the SUT running at the environment's baseUrl?).")
        return 1
    run = json.loads(report.read_text(encoding="utf-8"))["run"]
    stats = run["stats"]
    script_errors = stats["testScripts"]["failed"] + stats["prerequestScripts"]["failed"]
    transport = len([e for e in run["executions"] if e.get("requestError")])
    failed = stats["assertions"]["failed"]
    print(f"[VERIFY] requests={stats['requests']['total']} assertions={stats['assertions']['total']} "
          f"failed={failed} script_errors={script_errors} transport_errors={transport}")
    for f in run["failures"][:15]:
        print(f"   - {f['source']['name'][:70]} -> {f['error']['message'][:80]}")
    if failed:
        print("[NOTE] Assertion failures are NOT auto-fixed: audit each one manually "
              "(wrong expectation, or a genuine SUT bug).")
    return 1 if (script_errors or transport) else 0


def main() -> None:
    p = argparse.ArgumentParser(description="EShop API test generator (Agent Skill)")
    p.add_argument("--spec", type=Path, required=True, help="Path to api_specification.md")
    p.add_argument("--srs", type=Path, required=True, help="Path to SRS README.md")
    p.add_argument("--db", type=Path, default=None, help="Optional path to backend/database.js")
    p.add_argument("--endpoint", type=str, required=True, help="e.g. 'GET /api/products'")
    p.add_argument("--student-id", type=str, default="23120199")
    p.add_argument("--out-dir", type=Path, default=Path(".agents/skills/eshop-api-test-generator/examples"))
    p.add_argument("--allow-fewer", action="store_true", help=f"Write output even when fewer than {MIN_CASES} cases")
    p.add_argument("--verify-newman", action="store_true", help="Run the generated collection with Newman")
    p.add_argument("--env", type=Path, default=Path("postman/local.postman_environment.json"))
    args = p.parse_args()

    ir = parse_ground_truth(args.spec, args.srs, args.db, args.endpoint)
    suite = generate_test_suite(ir, args.student_id)
    print(f"[OK] Parsed '{ir.method} {ir.path}' (Auth={ir.auth_level}, Mode={ir.mode}, Columns={ir.db_columns})")
    if len(suite) < MIN_CASES and not args.allow_fewer:
        print(f"[FAIL] Only {len(suite)} distinct cases for this endpoint type (< {MIN_CASES}). "
              "Nothing written; padding with duplicate requests is not allowed. Use --allow-fewer to override.")
        sys.exit(2)
    md_out, json_out = export_outputs(ir, suite, args.student_id, args.out_dir, len(suite) < MIN_CASES)
    print(f"[OK] Generated {len(suite)} cases:")
    print(f"     -> Markdown Spec : {md_out}")
    print(f"     -> Postman JSON  : {json_out}")
    if args.verify_newman:
        sys.exit(verify_with_newman(json_out, args.env))


if __name__ == "__main__":
    main()
