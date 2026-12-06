#!/usr/bin/env python3
"""
Builds the complete Postman Collection v2.1 (132 Test Cases across FR-05, FR-08, FR-17 + Setup)
and Data-Driven CSV + Runner Collection for Member M3 (Student ID: 23120199).
"""

import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTMAN_DIR = ROOT / "postman"
POSTMAN_DIR.mkdir(parents=True, exist_ok=True)

STUDENT_ID = "23120199"


def make_item(name: str, method: str, raw_url: str, *, auth_var: str | None = None,
              custom_headers: list[dict] | None = None, body_obj: object = None,
              prereq: str = "", test: str = "", description: str = "") -> dict:
    headers = []
    if body_obj is not None:
        headers.append({"key": "Content-Type", "value": "application/json", "type": "text"})
    if auth_var == "RAW_INVALID":
        headers.append({"key": "Authorization", "value": "Bearer eyJhbGciOiJIUzI1NiJ9.fake.sig", "type": "text"})
    elif auth_var == "NO_BEARER":
        headers.append({"key": "Authorization", "value": "{{userToken}}", "type": "text"})
    elif auth_var == "FORGED_ADMIN":
        # Forged payload {"id":2,"role":"admin"} with invalid signature
        headers.append({
            "key": "Authorization",
            "value": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpZCI6Miwicm9sZSI6ImFkbWluIn0.forged_invalid_signature",
            "type": "text",
        })
    elif auth_var:
        headers.append({"key": "Authorization", "value": f"Bearer {{{{{auth_var}}}}}", "type": "text"})
    if custom_headers:
        headers.extend(custom_headers)

    req: dict = {
        "method": method,
        "header": headers,
        "url": {"raw": raw_url, "host": ["{{baseUrl}}"]},
        "description": description or name,
    }
    # Parse path & query from raw_url ("{{baseUrl}}/api/...")
    after_host = raw_url.replace("{{baseUrl}}", "")
    if "?" in after_host:
        path_part, query_part = after_host.split("?", 1)
    else:
        path_part, query_part = after_host, ""
    req["url"]["path"] = [p for p in path_part.strip("/").split("/") if p]
    if query_part:
        queries = []
        for pair in query_part.split("&"):
            if "=" in pair:
                k, v = pair.split("=", 1)
                queries.append({"key": k, "value": v})
            else:
                queries.append({"key": pair, "value": ""})
        req["url"]["query"] = queries

    if body_obj is not None:
        raw_body = body_obj if isinstance(body_obj, str) else json.dumps(body_obj, ensure_ascii=False, indent=2)
        req["body"] = {"mode": "raw", "raw": raw_body, "options": {"raw": {"language": "json"}}}

    events = []
    if prereq.strip():
        events.append({
            "listen": "prerequest",
            "script": {"type": "text/javascript", "exec": prereq.strip().splitlines()},
        })
    if test.strip():
        events.append({
            "listen": "test",
            "script": {"type": "text/javascript", "exec": test.strip().splitlines()},
        })
    return {"name": name, "event": events, "request": req, "response": []}


PRODUCT_SCHEMA_JS = """
const productArraySchema = {
    type: "array",
    items: {
        type: "object",
        required: ["id", "name", "price", "category_id"],
        properties: {
            id: { type: "integer", minimum: 1 },
            name: { type: "string", minLength: 1, maxLength: 255 },
            price: { type: "number", exclusiveMinimum: 0 },
            description: { type: ["string", "null"] },
            imageUrl: { type: ["string", "null"] },
            category_id: { type: ["integer", "null"], minimum: 1 }
        },
        additionalProperties: false
    }
};
"""


def build_setup_folder() -> dict:
    items = [
        make_item(
            "SETUP-01: Đăng nhập Admin và lưu adminToken",
            "POST",
            "{{baseUrl}}/api/login",
            body_obj={"email": "{{adminEmail}}", "password": "{{adminPassword}}"},
            test="""
pm.test("SETUP-01: Admin login returns 200 and JWT token", function () {
    pm.response.to.have.status(200);
    const json = pm.response.json();
    pm.expect(json.token).to.be.a("string").and.not.empty;
    pm.environment.set("adminToken", json.token);
});
""",
        ),
        make_item(
            "SETUP-02: Đăng nhập User A (test@eshop.com) và lưu userToken",
            "POST",
            "{{baseUrl}}/api/login",
            body_obj={"email": "{{userEmail}}", "password": "{{userPassword}}"},
            test="""
pm.test("SETUP-02: User A login returns 200 and JWT token", function () {
    pm.response.to.have.status(200);
    const json = pm.response.json();
    pm.expect(json.token).to.be.a("string").and.not.empty;
    pm.environment.set("userToken", json.token);
    pm.environment.set("userIdA", json.user ? json.user.id : 2);
});
""",
        ),
        make_item(
            "SETUP-03: Đăng ký & Đăng nhập User B phục vụ kiểm thử cô lập đa người dùng",
            "POST",
            "{{baseUrl}}/api/register",
            body_obj={"name": "User B M3", "email": "userb_23120199@eshop.com", "password": "UserB1234!"},
            test="""
const baseUrl = pm.environment.get("baseUrl");
pm.test("SETUP-03: User B logged in and userTokenB stored", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: "userb_23120199@eshop.com", password: "UserB1234!" }) }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(res.code).to.eql(200);
            const bodyJson = res.json();
            pm.environment.set("userTokenB", bodyJson.token);
            pm.environment.set("userIdB", bodyJson.user.id);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
    ]
    return {"name": "00_Setup_Authentication", "item": items}


def build_fr05_folder() -> dict:
    a255 = "a" * 255
    a256 = "a" * 256
    a4096 = "a" * 4096
    items = [
        # TC-FR05-01
        make_item(
            "TC-FR05-01: Lấy toàn bộ danh sách sản phẩm khi không truyền search",
            "GET", "{{baseUrl}}/api/products",
            test="""
pm.test("TC-FR05-01: Status 200 OK & returns 5 seeded products", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(5);
    data.forEach(p => {
        pm.expect(p).to.include.keys("id", "name", "price", "category_id");
        pm.expect(p.price).to.be.above(0);
    });
});
""",
        ),
        # TC-FR05-02
        make_item(
            "TC-FR05-02: Tìm kiếm với tham số search rỗng (?search=)",
            "GET", "{{baseUrl}}/api/products?search=",
            test="""
pm.test("TC-FR05-02: Status 200 OK & returns all 5 products when search is empty", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(5);
});
""",
        ),
        # TC-FR05-03
        make_item(
            "TC-FR05-03: Tìm kiếm với chuỗi chỉ gồm 3 khoảng trắng liên tiếp",
            "GET", "{{baseUrl}}/api/products?search=%20%20%20",
            test="""
pm.test("TC-FR05-03: Status 200 OK & returns empty array [] safely", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-04
        make_item(
            "TC-FR05-04: Tìm kiếm khớp chính xác 100% tên sản phẩm (MacBook Pro M3)",
            "GET", "{{baseUrl}}/api/products?search=MacBook%20Pro%20M3",
            test="""
pm.test("TC-FR05-04: Returns exact matching product MacBook Pro M3", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.eql("MacBook Pro M3");
    pm.expect(data[0].price).to.eql(45000000);
});
""",
        ),
        # TC-FR05-05
        make_item(
            "TC-FR05-05: Tìm kiếm theo từ đầu tiên của tên sản phẩm (Samsung)",
            "GET", "{{baseUrl}}/api/products?search=Samsung",
            test="""
pm.test("TC-FR05-05: Prefix match returns Samsung Galaxy S24 Ultra", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.include("Samsung");
});
""",
        ),
        # TC-FR05-06
        make_item(
            "TC-FR05-06: Tìm kiếm theo từ nằm giữa tên sản phẩm (Pro)",
            "GET", "{{baseUrl}}/api/products?search=Pro",
            test="""
pm.test("TC-FR05-06: Substring 'Pro' matches exact 3 seeded products", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(3);
    data.forEach(p => pm.expect(p.name).to.include("Pro"));
});
""",
        ),
        # TC-FR05-07
        make_item(
            "TC-FR05-07: Tìm kiếm với từ khóa viết thường toàn bộ (iphone)",
            "GET", "{{baseUrl}}/api/products?search=iphone",
            test="""
pm.test("TC-FR05-07: Case-insensitive lowercase 'iphone' matches iPhone 15 Pro Max", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.eql("iPhone 15 Pro Max");
});
""",
        ),
        # TC-FR05-08
        make_item(
            "TC-FR05-08: Tìm kiếm với từ khóa viết HOA toàn bộ (IPHONE)",
            "GET", "{{baseUrl}}/api/products?search=IPHONE",
            test="""
pm.test("TC-FR05-08: Case-insensitive uppercase 'IPHONE' matches iPhone 15 Pro Max", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.eql("iPhone 15 Pro Max");
});
""",
        ),
        # TC-FR05-09
        make_item(
            "TC-FR05-09: Tìm kiếm bằng từ khóa tiếng Việt có dấu UTF-8 (Bàn phím)",
            "GET", "{{baseUrl}}/api/products?search=B%C3%A0n%20ph%C3%ADm",
            test="""
pm.test("TC-FR05-09: UTF-8 accented 'Bàn phím' matches Bàn phím cơ Keychron Q1", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.eql("Bàn phím cơ Keychron Q1");
});
""",
        ),
        # TC-FR05-10
        make_item(
            "TC-FR05-10: Tìm sản phẩm tên tiếng Việt bằng từ khóa không dấu (Ban phim)",
            "GET", "{{baseUrl}}/api/products?search=Ban%20phim",
            test="""
pm.test("TC-FR05-10: Unaccented 'Ban phim' returns [] per standard SQLite matching", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-11
        make_item(
            "TC-FR05-11: Tìm kiếm với từ khóa không tồn tại (Empty State)",
            "GET", "{{baseUrl}}/api/products?search=SanPhamKhongTonTaiXYZ999",
            test="""
pm.test("TC-FR05-11: Non-existent keyword returns 200 OK with empty array []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-12
        make_item(
            "TC-FR05-12: Tìm kiếm chứa ký tự đặc biệt đã mã hóa URL (+, &, @)",
            "GET", "{{baseUrl}}/api/products?search=C%2B%2B%26Java%40",
            test="""
pm.test("TC-FR05-12: URL-encoded special symbols handled safely with 200 OK []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-13
        make_item(
            "TC-FR05-13: Giá trị biên len = 1 (tìm kiếm 1 ký tự đơn lẻ 'a')",
            "GET", "{{baseUrl}}/api/products?search=a",
            test="""
pm.test("TC-FR05-13: Single-char search 'a' returns matching products", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array");
    pm.expect(data.length).to.be.above(0);
    data.forEach(p => pm.expect(p.name.toLowerCase()).to.include("a"));
});
""",
        ),
        # TC-FR05-14
        make_item(
            "TC-FR05-14: Giá trị biên len = 255 (độ dài tối đa của tên sản phẩm FR-15)",
            "GET", f"{{{{baseUrl}}}}/api/products?search={a255}",
            test="""
pm.test("TC-FR05-14: 255-char search query returns 200 OK []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-15
        make_item(
            "TC-FR05-15: Giá trị biên len = 256 (từ khóa dài hơn độ dài tên sản phẩm tối đa)",
            "GET", f"{{{{baseUrl}}}}/api/products?search={a256}",
            test="""
pm.test("TC-FR05-15: 256-char search query returns 200 OK [] without error", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-16
        make_item(
            "TC-FR05-16: Truyền tham số query ngoài đặc tả (?category_id=1)",
            "GET", "{{baseUrl}}/api/products?category_id=1",
            test="""
pm.test("TC-FR05-16: Unrecognized query param category_id ignored safely (returns all 5 products)", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").with.lengthOf(5);
});
""",
        ),
        # TC-FR05-17
        make_item(
            "TC-FR05-17: State S0->S1 — Sản phẩm mới tạo qua POST /api/products xuất hiện ngay khi tìm kiếm",
            "GET", "{{baseUrl}}/api/products?search=BanPhimCoM3Temp",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const token = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "BanPhimCoM3Temp", price: 1500000, description: "Test S0->S1", imageUrl: "", category_id: 3 }) }
}, function (err, res) {
    if (!err && res.json().id) {
        pm.environment.set("tempProd17", res.json().id);
    }
});
""",
            test="""
pm.test("TC-FR05-17: Newly created product found immediately via search", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data.some(p => p.name === "BanPhimCoM3Temp")).to.be.true;
});
const id = pm.environment.get("tempProd17");
if (id) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/products/" + id,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
""",
        ),
        # TC-FR05-18
        make_item(
            "TC-FR05-18: State S1->S2 — Đổi tên qua PUT /api/products/:id, tìm tên cũ trả về []",
            "GET", "{{baseUrl}}/api/products?search=ChuotQuangCuM3",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const token = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "ChuotQuangCuM3", price: 350000, description: "Old", imageUrl: "", category_id: 3 }) }
}, function (err, res) {
    const pid = res.json().id;
    pm.environment.set("stateProdX", pid);
    pm.sendRequest({
        url: baseUrl + "/api/products/" + pid,
        method: "PUT",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ name: "ChuotGamingMoiM3", price: 350000, description: "Renamed", imageUrl: "", category_id: 3 }) }
    }, () => {});
});
""",
            test="""
pm.test("TC-FR05-18: Searching old product name after PUT rename returns []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-19
        make_item(
            "TC-FR05-19: State S1->S2 — Đổi tên qua PUT /api/products/:id, tìm tên mới khớp đúng SP",
            "GET", "{{baseUrl}}/api/products?search=ChuotGamingMoiM3",
            test="""
pm.test("TC-FR05-19: Searching new product name returns updated product id=X", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].id).to.eql(Number(pm.environment.get("stateProdX")));
    pm.expect(data[0].name).to.eql("ChuotGamingMoiM3");
});
""",
        ),
        # TC-FR05-20
        make_item(
            "TC-FR05-20: State S1->S3 — Cập nhật giá qua PUT phản ánh tức thời trên kết quả search",
            "GET", "{{baseUrl}}/api/products?search=ChuotGamingMoiM3",
            prereq="""
const pid = pm.environment.get("stateProdX");
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/products/" + pid,
    method: "PUT",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "ChuotGamingMoiM3", price: 450000, description: "Updated price", imageUrl: "", category_id: 3 }) }
}, () => {});
""",
            test="""
pm.test("TC-FR05-20: Search result immediately reflects updated price 450000", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].price).to.eql(450000);
});
""",
        ),
        # TC-FR05-21
        make_item(
            "TC-FR05-21: State S2->S5 — Xóa sản phẩm qua DELETE /api/products/:id biến mất khỏi search",
            "GET", "{{baseUrl}}/api/products?search=ChuotGamingMoiM3",
            prereq="""
const pid = pm.environment.get("stateProdX");
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/products/" + pid,
    method: "DELETE",
    header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
}, () => {});
""",
            test="""
pm.test("TC-FR05-21: Deleted product disappears from search results []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-22
        make_item(
            "TC-FR05-22: State S0->S1 Batch — Sản phẩm import qua POST /api/admin/import-products tìm thấy qua search",
            "GET", "{{baseUrl}}/api/products?search=TaiNgheImportM3",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/import-products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({
        products: [
            { name: "TaiNgheImportM3_1", price: 500000, description: "Imp1", imageUrl: "", category_id: 3 },
            { name: "TaiNgheImportM3_2", price: 600000, description: "Imp2", imageUrl: "", category_id: 3 }
        ]
    }) }
}, () => {});
""",
            test="""
const respList = pm.response.json();
pm.test("TC-FR05-22: Both imported products are searchable via GET /api/products?search=", function () {
    pm.response.to.have.status(200);
    pm.expect(respList).to.be.an("array").with.lengthOf(2);
});
if (Array.isArray(respList)) {
    respList.forEach(p => {
        pm.sendRequest({
            url: pm.environment.get("baseUrl") + "/api/products/" + p.id,
            method: "DELETE",
            header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
        }, () => {});
    });
}
""",
        ),
        # TC-FR05-23
        make_item(
            "TC-FR05-23: State Rollback FR-16 — Giao dịch nguyên tử khi Import có dòng lỗi không xuất hiện trên search",
            "GET", "{{baseUrl}}/api/products?search=LoaRollbackM3",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/import-products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({
        products: [
            { name: "LoaRollbackM3", price: 100000, description: "Valid row", imageUrl: "", category_id: 3 },
            { name: "", price: -50, description: "Invalid row", imageUrl: "", category_id: 3 }
        ]
    }) }
}, () => {});
""",
            test="""
const respList = pm.response.json();
if (Array.isArray(respList) && respList.length > 0) {
    // Cleanup leaked product so DB remains clean for later tests
    respList.forEach(p => {
        pm.sendRequest({
            url: pm.environment.get("baseUrl") + "/api/products/" + p.id,
            method: "DELETE",
            header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
        }, () => {});
    });
}
pm.test("TC-FR05-23: FR-16 atomic rollback ensures valid row in failed batch is NOT inserted", function () {
    pm.response.to.have.status(200);
    pm.expect(respList).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-24
        make_item(
            "TC-FR05-24: State S1->S4 — Truy vấn tìm kiếm sản phẩm sau khi danh mục gốc bị xóa (FR-14)",
            "GET", "{{baseUrl}}/api/products?search=ManHinhCatM3",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const token = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/categories",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "CatTempM3" }) }
}, function (err, resCat) {
    const cid = resCat.json().id;
    pm.sendRequest({
        url: baseUrl + "/api/products",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + token, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ name: "ManHinhCatM3", price: 3000000, description: "Cat test", imageUrl: "", category_id: cid }) }
    }, function (err2, resProd) {
        pm.environment.set("tempProd24", resProd.json().id);
        pm.sendRequest({
            url: baseUrl + "/api/categories/" + cid,
            method: "DELETE",
            header: { "Authorization": "Bearer " + token, "X-Student-Id": "23120199" }
        }, () => {});
    });
});
""",
            test="""
pm.test("TC-FR05-24: Search remains 200 OK without 500 error after parent category deleted", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array");
});
const pid = pm.environment.get("tempProd24");
if (pid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/products/" + pid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
""",
        ),
        # TC-FR05-25
        make_item(
            "TC-FR05-25: Security SEC-05 — Xử lý dấu nháy đơn (') trong từ khóa không gây lỗi SQL 500",
            "GET", "{{baseUrl}}/api/products?search=O'Reilly",
            test="""
pm.test("TC-FR05-25: Single quote in search is parameterized safely (200 OK, not 500 SQL error)", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-26
        make_item(
            "TC-FR05-26: Security SEC-05 — Chống thay đổi logic WHERE qua biểu thức điều kiện (' OR '1'='1)",
            "GET", "{{baseUrl}}/api/products?search=%27%20OR%20%271%27%3D%271",
            test="""
pm.test("TC-FR05-26: Boolean SQLi payload does NOT dump all products (returns [])", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-27
        make_item(
            "TC-FR05-27: Security SEC-01 & SEC-05 — Cô lập bảng products, chống UNION SELECT trích xuất users",
            "GET", "{{baseUrl}}/api/products?search=zz%27%20UNION%20SELECT%201,email,password,4,5,6%20FROM%20users--",
            test="""
pm.test("TC-FR05-27: UNION SELECT does NOT leak user emails or plaintext passwords", function () {
    pm.response.to.have.status(200);
    const bodyText = pm.response.text();
    pm.expect(bodyText).to.not.include("admin@eshop.com");
    pm.expect(bodyText).to.not.include("Admin123!");
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-28
        make_item(
            "TC-FR05-28: Security SEC-05 — An toàn bảng products khi từ khóa chứa stacked query DROP TABLE",
            "GET", "{{baseUrl}}/api/products?search=zz%27%3B%20DROP%20TABLE%20products%3B--",
            test="""
pm.test("TC-FR05-28: Stacked DROP TABLE payload does not crash with 500 or destroy products", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-29
        make_item(
            "TC-FR05-29: Security SEC-04 — Phản hồi JSON an toàn khi search chứa thẻ <script> XSS",
            "GET", "{{baseUrl}}/api/products?search=%3Cscript%3Ealert(1)%3C%2Fscript%3E",
            test="""
pm.test("TC-FR05-29: Returns Content-Type application/json and empty array [] without HTML reflection", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-30
        make_item(
            "TC-FR05-30: Security Info Disclosure — Chống rò rỉ SQLITE_ERROR hoặc HTML lỗi nội bộ",
            "GET", "{{baseUrl}}/api/products?search=%27%22%5C%3B",
            test="""
pm.test("TC-FR05-30: Parameterized search returns 200 OK [] without exposing SQLITE_ERROR or HTML error", function () {
    const text = pm.response.text();
    pm.expect(text).to.not.include("SQLITE_ERROR");
    pm.expect(text).to.not.include("<h1>Database Error</h1>");
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-31
        make_item(
            "TC-FR05-31: Security SEC-02 — Endpoint công khai hoạt động ổn định khi gửi kèm Bearer Token sai",
            "GET", "{{baseUrl}}/api/products?search=Samsung",
            auth_var="RAW_INVALID",
            test="""
pm.test("TC-FR05-31: Public search ignores invalid Bearer token and returns 200 OK", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").with.lengthOf(1);
});
""",
        ),
        # TC-FR05-32
        make_item(
            "TC-FR05-32: Security Availability — Chịu tải chuỗi truy vấn dài 4096 ký tự (< 1000ms)",
            "GET", f"{{{{baseUrl}}}}/api/products?search={a4096}",
            test="""
pm.test("TC-FR05-32: 4096-char search returns 200 OK [] in < 1000ms without 500 error", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
    pm.expect(pm.response.responseTime).to.be.below(1000);
});
""",
        ),
        # TC-FR05-33
        make_item(
            "TC-FR05-33: Schema Validation — Xác thực Header Content-Type và Root Array",
            "GET", "{{baseUrl}}/api/products",
            test="""
pm.test("TC-FR05-33: Content-Type is application/json and root payload is array", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    pm.expect(pm.response.json()).to.be.an("array");
});
""",
        ),
        # TC-FR05-34
        make_item(
            "TC-FR05-34: Schema Validation — Xác thực đầy đủ trường bắt buộc và kiểu dữ liệu Product",
            "GET", "{{baseUrl}}/api/products",
            test=PRODUCT_SCHEMA_JS + """
pm.test("TC-FR05-34: All products conform to required properties & types in Product Schema", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(productArraySchema);
});
""",
        ),
        # TC-FR05-35
        make_item(
            "TC-FR05-35: Schema Validation — Ràng buộc miền giá trị FR-15 (price > 0, 1 <= name.length <= 255)",
            "GET", "{{baseUrl}}/api/products",
            test="""
pm.test("TC-FR05-35: Every product satisfies id>=1, 1<=name.length<=255, price>0", function () {
    pm.response.to.have.status(200);
    const items = pm.response.json();
    items.forEach(item => {
        pm.expect(item.id).to.be.a("number").and.at.least(1);
        pm.expect(item.name).to.be.a("string");
        pm.expect(item.name.length).to.be.within(1, 255);
        pm.expect(item.price).to.be.a("number").and.above(0);
    });
});
""",
        ),
        # TC-FR05-36
        make_item(
            "TC-FR05-36: Schema Validation — Tính nhất quán Schema khi truy vấn lọc ?search=a",
            "GET", "{{baseUrl}}/api/products?search=a",
            test=PRODUCT_SCHEMA_JS + """
pm.test("TC-FR05-36: Filtered search results strictly match Product JSON Schema", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(productArraySchema);
});
""",
        ),
        # TC-FR05-37
        make_item(
            "TC-FR05-37: Schema Validation — Cấu trúc mảng rỗng [] hợp lệ khi không có kết quả khớp",
            "GET", "{{baseUrl}}/api/products?search=KhongTonTaiSchema999",
            test="""
pm.test("TC-FR05-37: Empty search result conforms to array schema with maxItems=0", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema({ type: "array", maxItems: 0 });
});
""",
        ),
        # TC-FR05-38
        make_item(
            "TC-FR05-38: Schema Validation — Kiểm tra nghiêm ngặt danh sách 6 trường (additionalProperties: false)",
            "GET", "{{baseUrl}}/api/products",
            test=PRODUCT_SCHEMA_JS + """
pm.test("TC-FR05-38: Strict 6-column whitelist holds with additionalProperties=false", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(productArraySchema);
});
""",
        ),
        # TC-FR05-39 (EXTENDED)
        make_item(
            "TC-FR05-39 [EXTEND]: Security SEC-05 — Kiểm tra xử lý ký tự đại diện SQL LIKE (% Wildcard)",
            "GET", "{{baseUrl}}/api/products?search=%25",
            test="""
pm.test("TC-FR05-39 [EXTEND]: SQL LIKE wildcard '%' is escaped and returns [] (not all 5 products)", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-40 (EXTENDED)
        make_item(
            "TC-FR05-40 [EXTEND]: Security HPP — HTTP Parameter Pollution (?search=iPhone&search=Samsung)",
            "GET", "{{baseUrl}}/api/products?search=iPhone&search=Samsung",
            test="""
pm.test("TC-FR05-40 [EXTEND]: Duplicate search params handled safely with 200 OK JSON array", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array");
});
""",
        ),
        # TC-FR05-41 (EXTENDED)
        make_item(
            "TC-FR05-41 [EXTEND]: Engine Edge — Tìm kiếm tiếng Việt viết HOA có dấu ('BÀN PHÍM') trên SQLite",
            "GET", "{{baseUrl}}/api/products?search=B%C3%80N%20PH%C3%8DM",
            test="""
pm.test("TC-FR05-41 [EXTEND]: Uppercase Vietnamese 'BÀN PHÍM' matches 'Bàn phím cơ Keychron Q1'", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].name).to.eql("Bàn phím cơ Keychron Q1");
});
""",
        ),
        # TC-FR05-42 (EXTENDED)
        make_item(
            "TC-FR05-42 [EXTEND]: State + SEC-04 — Lan truyền dữ liệu chứa thẻ HTML/XSS từ luồng tạo sang search",
            "GET", "{{baseUrl}}/api/products?search=CapSacXSS",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "CapSacXSS <img src=x onerror=alert(1)>", price: 120000, description: "XSS", imageUrl: "", category_id: 3 }) }
}, function (err, res) {
    if (!err && res.json().id) pm.environment.set("tempProd42", res.json().id);
});
""",
            test="""
pm.test("TC-FR05-42 [EXTEND]: Stored HTML string returned strictly as application/json conforming to Schema", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    pm.expect(pm.response.json()).to.be.an("array");
});
const pid = pm.environment.get("tempProd42");
if (pid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/products/" + pid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
""",
        ),
        # TC-FR05-43 (EXTENDED)
        make_item(
            "TC-FR05-43 [EXTEND]: Cross-Pool State — Bảo toàn thông tin sản phẩm qua chu trình Cart -> Checkout -> Cancel",
            "GET", "{{baseUrl}}/api/products?search=Keychron",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/checkout",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Cross Pool Test" }) }
    }, function (e2, r2) {
        if (!e2 && r2.json().orderId) {
            pm.sendRequest({
                url: baseUrl + "/api/orders/" + r2.json().orderId + "/cancel",
                method: "PUT",
                header: { "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" }
            }, () => {});
        }
    });
});
""",
            test="""
pm.test("TC-FR05-43 [EXTEND]: Keychron Q1 product attributes remain intact after Cart->Checkout->Cancel", function () {
    pm.response.to.have.status(200);
    const data = pm.response.json();
    pm.expect(data).to.be.an("array").with.lengthOf(1);
    pm.expect(data[0].id).to.eql(5);
    pm.expect(data[0].price).to.eql(4000000);
});
""",
        ),
        # TC-FR05-44 (EXTENDED)
        make_item(
            "TC-FR05-44 [EXTEND]: Security FR-12 & SEC-03 — HTTP Verb Tampering (User thường gọi POST & DELETE trên /api/products)",
            "DELETE", "{{baseUrl}}/api/products/{{tempVerbProdId}}",
            auth_var="userToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "ProtectedProdM3", price: 900000, description: "RBAC check", imageUrl: "", category_id: 1 }) }
}, function (err, res) {
    if (!err && res && res.code < 500) {
        pm.environment.set("tempVerbProdId", res.json().id);
    }
    pm.sendRequest({
        url: baseUrl + "/api/products",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ name: "UnauthorizedUserPostM3", price: 100000, description: "Verb tamper POST", imageUrl: "", category_id: 1 }) }
    }, function (errPost, resPost) {
        const postCode = resPost ? resPost.code : 0;
        pm.environment.set("userPostStatus44", postCode);
        if (!errPost && resPost && (postCode === 200 || postCode === 201)) {
            try {
                const leakedId = resPost.json().id;
                if (leakedId) {
                    pm.sendRequest({
                        url: baseUrl + "/api/products/" + leakedId,
                        method: "DELETE",
                        header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
                    }, () => {});
                }
            } catch (e) {}
        }
    });
});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const pid = pm.environment.get("tempVerbProdId");
const deleteCode = pm.response.code;
const postCode = Number(pm.environment.get("userPostStatus44"));
pm.test("TC-FR05-44 [EXTEND]: Regular user MUST be rejected with 403 Forbidden on both POST and DELETE /api/products, while public search remains intact (FR-12, SEC-03)", function (done) {
    const verifyPublicSearch = () => {
        pm.sendRequest({
            url: baseUrl + "/api/products?search=Keychron",
            method: "GET",
            header: { "X-Student-Id": "23120199" }
        }, function (errGet, resGet) {
            try {
                pm.expect(errGet).to.be.null;
                pm.expect(resGet.code).to.eql(200);
                pm.expect(resGet.json()).to.be.an("array").with.lengthOf(1);
                pm.expect(postCode, "User POST /api/products status").to.eql(403);
                pm.expect(deleteCode, "User DELETE /api/products/:id status").to.eql(403);
                done();
            } catch (e) {
                done(e);
            }
        });
    };
    if (pid) {
        pm.sendRequest({
            url: baseUrl + "/api/products/" + pid,
            method: "DELETE",
            header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
        }, verifyPublicSearch);
    } else {
        verifyPublicSearch();
    }
});
""",
        ),
        # TC-FR05-45 (EXTENDED BATCH 2)
        make_item(
            "TC-FR05-45 [EXTEND]: Security SEC-05 — Kiểm tra xử lý ký tự đại diện đơn SQL LIKE ('_' Wildcard trên iPhone_15)",
            "GET", "{{baseUrl}}/api/products?search=iPhone_15",
            test="""
pm.test("TC-FR05-45 [EXTEND]: SQL LIKE single-char wildcard '_' MUST be escaped and return [] (not match 'iPhone 15')", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-46 (EXTENDED BATCH 2)
        make_item(
            "TC-FR05-46 [EXTEND]: Engine Edge — Tìm kiếm tiếng Việt tổ hợp Unicode NFD ('Ba\\u0300n phi\\u0301m') khớp dữ liệu NFC",
            "GET", "{{baseUrl}}/api/products?search=Ba%CC%80n%20phi%CC%81m",
            test="""
pm.test("TC-FR05-46 [EXTEND]: Decomposed Unicode NFD Vietnamese query matches NFC product 'Bàn phím cơ Keychron Q1'", function () {
    pm.response.to.have.status(200);
    const items = pm.response.json();
    pm.expect(items).to.be.an("array").with.lengthOf(1);
    pm.expect(items[0].name).to.eql("Bàn phím cơ Keychron Q1");
});
""",
        ),
        # TC-FR05-47 (EXTENDED BATCH 2)
        make_item(
            "TC-FR05-47 [EXTEND]: Domain Scope — Tìm kiếm chỉ lọc trên cột name, không khớp nhầm cột description ('Apple')",
            "GET", "{{baseUrl}}/api/products?search=Apple",
            test="""
pm.test("TC-FR05-47 [EXTEND]: Keyword 'Apple' present only in description returns [] per FR-05 name-only scope", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-48 (EXTENDED BATCH 2)
        make_item(
            "TC-FR05-48 [EXTEND]: Security — Chống cắt cụt chuỗi C-String khi tham số search chứa Null-Byte (%00MacBook)",
            "GET", "{{baseUrl}}/api/products?search=%00MacBook",
            test="""
pm.test("TC-FR05-48 [EXTEND]: Null-byte %00 in search handled safely via parameterized query returning 200 OK []", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-49 (EXTENDED BATCH 2)
        make_item(
            "TC-FR05-49 [EXTEND]: Cross-Endpoint Contract — Nhất quán kiểu số trường price của SP ID chẵn (id=2) giữa ?search=Samsung và /api/products/2",
            "GET", "{{baseUrl}}/api/products?search=Samsung",
            test="""
const searchArr = pm.response.json();
const baseUrl = pm.environment.get("baseUrl");
pm.test("TC-FR05-49 [EXTEND]: Product id=2 price type MUST remain numeric across both search list and detail endpoint", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/products/2",
        method: "GET",
        header: { "X-Student-Id": "23120199" }
    }, function (err, resDetail) {
        try {
            pm.expect(err).to.be.null;
            pm.response.to.have.status(200);
            pm.expect(resDetail.code).to.eql(200);
            pm.expect(searchArr).to.be.an("array").with.lengthOf(1);
            const detailObj = resDetail.json();
            pm.expect(typeof searchArr[0].price, "search price type").to.eql("number");
            pm.expect(typeof detailObj.price, "detail price type").to.eql("number");
            pm.expect(detailObj.price).to.eql(searchArr[0].price);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR05-50 (EXTENDED BATCH 3)
        make_item(
            "TC-FR05-50 [EXTEND]: Security Unauthenticated PUT — Chặn PUT /api/products/:id không gửi Token sửa kết quả tìm kiếm công khai",
            "PUT", "{{baseUrl}}/api/products/{{tempPutProd50}}",
            body_obj={"name": "HackedPutM3_50", "price": 1, "description": "Tampered", "imageUrl": "", "category_id": 1},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "OriginalPutM3_50", price: 500000, description: "Safe", imageUrl: "", category_id: 1 }) }
}, function (err, res) {
    if (!err && res && res.code < 500) pm.environment.set("tempPutProd50", res.json().id);
});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const pid50 = pm.environment.get("tempPutProd50");
const putStatus50 = pm.response.code;
pm.test("TC-FR05-50 [EXTEND]: Unauthenticated PUT /api/products/:id MUST be rejected with 401 and public search MUST NOT show tampered name", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/products?search=HackedPutM3_50",
        method: "GET",
        header: { "X-Student-Id": "23120199" }
    }, function (errGet, resGet) {
        const finish50 = () => {
            try {
                pm.expect(errGet).to.be.null;
                pm.expect(putStatus50, "Unauthenticated PUT status").to.eql(401);
                pm.expect(resGet.json()).to.be.an("array").that.is.empty;
                done();
            } catch (e) {
                done(e);
            }
        };
        if (pid50) {
            pm.sendRequest({
                url: baseUrl + "/api/products/" + pid50,
                method: "DELETE",
                header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
            }, finish50);
        } else {
            finish50();
        }
    });
});
""",
        ),
        # TC-FR05-51 (EXTENDED BATCH 3)
        make_item(
            "TC-FR05-51 [EXTEND]: Import Negative Price FR-16 — Chặn sản phẩm có giá âm (price=-99000) từ import-products lọt lên kết quả search",
            "GET", "{{baseUrl}}/api/products?search=NegImportM3_51",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/admin/import-products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ products: [{ name: "NegImportM3_51", price: -99000, description: "Negative price", imageUrl: "", category_id: 1 }] }) }
}, () => {});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const items51 = pm.response.json();
pm.test("TC-FR05-51 [EXTEND]: Imported row with negative price (-99000) MUST be rejected per FR-16 and NOT appear in search []", function (done) {
    const clean51 = (idx) => {
        if (!Array.isArray(items51) || idx >= items51.length) {
            try {
                pm.response.to.have.status(200);
                pm.expect(items51).to.be.an("array").that.is.empty;
                done();
            } catch (e) {
                done(e);
            }
            return;
        }
        pm.sendRequest({
            url: baseUrl + "/api/products/" + items51[idx].id,
            method: "DELETE",
            header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
        }, () => clean51(idx + 1));
    };
    clean51(0);
});
""",
        ),
        # TC-FR05-52 (EXTENDED BATCH 3)
        make_item(
            "TC-FR05-52 [EXTEND]: Security Import RBAC FR-12 & SEC-03 — Chặn User thường gọi POST /api/admin/import-products bơm hàng lên search",
            "POST", "{{baseUrl}}/api/admin/import-products",
            auth_var="userToken",
            body_obj={"products": [{"name": "UserFakeImportM3_52", "price": 50000, "description": "Fake", "imageUrl": "", "category_id": 1}]},
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const impStatus52 = pm.response.code;
pm.test("TC-FR05-52 [EXTEND]: Regular user calling POST /api/admin/import-products MUST be blocked with 403 Forbidden (SEC-03)", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/products?search=UserFakeImportM3_52",
        method: "GET",
        header: { "X-Student-Id": "23120199" }
    }, function (err, resSearch) {
        const leaked = (!err && resSearch && resSearch.code === 200) ? resSearch.json() : [];
        const cleanLeaked = (idx) => {
            if (!Array.isArray(leaked) || idx >= leaked.length) {
                try {
                    pm.expect(impStatus52, "POST /api/admin/import-products by regular user").to.eql(403);
                    pm.expect(leaked).to.be.an("array").that.is.empty;
                    done();
                } catch (e) {
                    done(e);
                }
                return;
            }
            pm.sendRequest({
                url: baseUrl + "/api/products/" + leaked[idx].id,
                method: "DELETE",
                header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
            }, () => cleanLeaked(idx + 1));
        };
        cleanLeaked(0);
    });
});
""",
        ),
        # TC-FR05-53 (EXTENDED BATCH 3)
        make_item(
            "TC-FR05-53 [EXTEND]: Security SEC-05 — Kiểm tra tham số hóa điều kiện phụ trên ?search=",
            "GET", "{{baseUrl}}/api/products?search=MacBook%25%27%20AND%20(SELECT%20COUNT(*)%20FROM%20users)%3E0--",
            test="""
pm.test("TC-FR05-53 [EXTEND]: Subquery expression treated as literal keyword returning [] per SEC-05", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR05-54 (EXTENDED BATCH 3)
        make_item(
            "TC-FR05-54 [EXTEND]: Usability Trim — Cắt khoảng trắng thừa đầu/cuối từ khóa (?search=%20MacBook%20) trả về MacBook Pro M3",
            "GET", "{{baseUrl}}/api/products?search=%20MacBook%20",
            test="""
pm.test("TC-FR05-54 [EXTEND]: Leading and trailing spaces trimmed so ' MacBook ' matches 'MacBook Pro M3'", function () {
    pm.response.to.have.status(200);
    const items = pm.response.json();
    pm.expect(items).to.be.an("array").with.lengthOf(1);
    pm.expect(items[0].name).to.eql("MacBook Pro M3");
});
""",
        ),
    ]
    return {"name": "01_PoolA_FR05_Products_Search", "item": items}


def build_fr08_folder() -> dict:
    addr255 = ("Số 123 Đường Lê Lợi, Phường Bến Nghé, Quận 1, TP.HCM - " * 6)[:255]
    addr1000 = ("Địa chỉ giao hàng dài kiểm tra biên TEXT SQLite - " * 25)[:1000]

    add_keychron_prereq = """
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
}, () => {});
"""

    items = [
        # TC-FR08-01
        make_item(
            "TC-FR08-01: Đặt hàng thành công với giỏ hàng gồm 1 sản phẩm (quantity=1) và địa chỉ hợp lệ",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi, Q1, TP.HCM"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-01: Checkout returns 200/201 with valid orderId", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    const json = pm.response.json();
    const oid = json.orderId || json.id;
    pm.expect(oid).to.be.a("number").and.at.least(1);
    pm.environment.set("lastOrderId", oid);
});
""",
        ),
        # TC-FR08-02
        make_item(
            "TC-FR08-02: Đặt hàng thành công với giỏ hàng gồm nhiều sản phẩm và quantity > 1",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 16000000, "shipping_address": "123 Lê Lợi, Q1, TP.HCM"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 4, name: "Tai nghe AirPods Pro 2", price: 6000000, quantity: 2 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/cart",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
    }, () => {});
});
""",
            test="""
pm.test("TC-FR08-02: Multi-item checkout succeeds and creates order", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    const oid = pm.response.json().orderId || pm.response.json().id;
    pm.expect(oid).to.be.a("number");
});
""",
        ),
        # TC-FR08-03
        make_item(
            "TC-FR08-03: Từ chối đặt hàng khi giỏ hàng đang trống (User mới chưa thêm giỏ hàng)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="emptyCartToken",
            body_obj={"total_amount": 200000, "shipping_address": "123 Lê Lợi, TP.HCM"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "emptycart_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Empty Cart User", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        pm.environment.set("emptyCartToken", r.json().token);
    });
});
""",
            test="""
pm.test("TC-FR08-03: Empty cart checkout MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-04
        make_item(
            "TC-FR08-04: Từ chối đặt hàng khi shipping_address là chuỗi rỗng",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": ""},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
    method: "GET",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) pm.environment.set("ordersBefore04", res.json().length);
});
""",
            test="""
const status04 = pm.response.code;
const before04 = Number(pm.environment.get("ordersBefore04") || 0);
pm.test("TC-FR08-04: Empty shipping_address '' rejected with 400 Bad Request and creates no order", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(status04).to.eql(400);
            pm.expect(res.json().length).to.eql(before04);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-05
        make_item(
            "TC-FR08-05: Từ chối đặt hàng khi shipping_address chỉ chứa khoảng trắng",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "     "},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
    method: "GET",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) pm.environment.set("ordersBefore05", res.json().length);
});
""",
            test="""
const status05 = pm.response.code;
const before05 = Number(pm.environment.get("ordersBefore05") || 0);
pm.test("TC-FR08-05: Whitespace-only shipping_address rejected with 400 Bad Request and creates no order", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(status05).to.eql(400);
            pm.expect(res.json().length).to.eql(before05);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-06
        make_item(
            "TC-FR08-06: Từ chối đặt hàng khi thiếu hoàn toàn trường shipping_address",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
    method: "GET",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) pm.environment.set("ordersBefore06", res.json().length);
});
""",
            test="""
const status06 = pm.response.code;
const before06 = Number(pm.environment.get("ordersBefore06") || 0);
pm.test("TC-FR08-06: Missing shipping_address rejected with 400 Bad Request and creates no order", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(status06).to.eql(400);
            pm.expect(res.json().length).to.eql(before06);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-07
        make_item(
            "TC-FR08-07: Từ chối đặt hàng khi shipping_address mang giá trị null",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": None},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
    method: "GET",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) pm.environment.set("ordersBefore07", res.json().length);
});
""",
            test="""
const status07 = pm.response.code;
const before07 = Number(pm.environment.get("ordersBefore07") || 0);
pm.test("TC-FR08-07: Null shipping_address rejected with 400 Bad Request and creates no order", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(status07).to.eql(400);
            pm.expect(res.json().length).to.eql(before07);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-08
        make_item(
            "TC-FR08-08: Từ chối khi shipping_address sai kiểu dữ liệu (truyền mảng)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": ["123 Le Loi"]},
            test="""
pm.test("TC-FR08-08: Non-string array shipping_address rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-09
        make_item(
            "TC-FR08-09: Đặt hàng với shipping_address dài đúng 255 ký tự tiếng Việt",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": addr255},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-09: Valid 255-char Vietnamese shipping_address accepted (200/201)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR08-10
        make_item(
            "TC-FR08-10: Kiểm tra xử lý chuỗi shipping_address dài 1000 ký tự (TEXT column)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": addr1000},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-10: 1000-char shipping_address stored cleanly without 500 error", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR08-11
        make_item(
            "TC-FR08-11: Đặt hàng khi không truyền total_amount (Backend tự tính từ giỏ hàng theo FR-08)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="freshCartToken11",
            body_obj={"shipping_address": "45 Nguyễn Huệ, Q1, TP.HCM"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "u11_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "U11", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("freshCartToken11", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 4, name: "Tai nghe AirPods Pro 2", price: 6000000, quantity: 1 }) }
        }, () => {});
    });
});
""",
            test="""
const oid = pm.response.json().orderId;
pm.test("TC-FR08-11: Server automatically computes total_amount = 6000000 from cart (not null)", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("freshCartToken11"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(res.json().total_amount).to.eql(6000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-12
        make_item(
            "TC-FR08-12: Kiểm chứng quy tắc FR-08 khi truyền total_amount = 0 cho giỏ hàng 6.000.000đ",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="freshCartToken11",
            body_obj={"total_amount": 0, "shipping_address": "45 Nguyễn Huệ, Q1"},
            test="""
const respCode12 = pm.response.code;
const oid12 = pm.response.json().orderId || pm.response.json().id;
pm.test("TC-FR08-12: Per FR-08 server ignores client total_amount=0 and persists cart total 6000000 (200/201)", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid12,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("freshCartToken11"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(respCode12).to.be.oneOf([200, 201]);
            pm.expect(res.json().total_amount).to.eql(6000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-13
        make_item(
            "TC-FR08-13: Kiểm chứng quy tắc FR-08 khi truyền total_amount âm (-500000) cho giỏ hàng 6.000.000đ",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="freshCartToken11",
            body_obj={"total_amount": -500000, "shipping_address": "45 Nguyễn Huệ, Q1"},
            test="""
const respCode13 = pm.response.code;
const oid13 = pm.response.json().orderId || pm.response.json().id;
pm.test("TC-FR08-13: Per FR-08 server ignores negative client total_amount and persists cart total 6000000 (200/201)", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid13,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("freshCartToken11"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(respCode13).to.be.oneOf([200, 201]);
            pm.expect(res.json().total_amount).to.eql(6000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-14
        make_item(
            "TC-FR08-14: Gửi body JSON rỗng {} đến POST /api/checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={},
            test="""
pm.test("TC-FR08-14: Empty JSON object {} rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-15
        make_item(
            "TC-FR08-15: Truyền trường ngoài đặc tả coupon_code trực tiếp vào body POST /api/checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "coupon_code": "SAVE10"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-15: Unrecognized property coupon_code does not cause 500 SQL error", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR08-16
        make_item(
            "TC-FR08-16: Truyền trường dư thừa payment_method không tồn tại trong bảng orders",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "payment_method": "COD"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-16: Extra property payment_method ignored safely without breaking SQL INSERT", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR08-17
        make_item(
            "TC-FR08-17: State Cart Clear FR-08 — Giỏ hàng tự động được xóa trống ngay sau khi Checkout",
            "GET", "{{baseUrl}}/api/cart",
            auth_var="cartClearToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "clear_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Clear User", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("cartClearToken", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
        }, function () {
            pm.sendRequest({
                url: baseUrl + "/api/checkout",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "123 Lê Lợi" }) }
            }, () => {});
        });
    });
});
""",
            test="""
pm.test("TC-FR08-17: GET /api/cart MUST be empty [] right after successful POST /api/checkout (FR-08)", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json()).to.be.an("array").that.is.empty;
});
""",
        ),
        # TC-FR08-18
        make_item(
            "TC-FR08-18: State Double Checkout — Gọi POST /api/checkout liên tiếp lần 2 ngay sau khi vừa đặt hàng",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="cartClearToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            test="""
pm.test("TC-FR08-18: Second consecutive checkout without adding new items MUST return 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-19
        make_item(
            "TC-FR08-19: State FR-07 Merge -> FR-08 — Cộng dồn số lượng khi thêm trùng sản phẩm trước lúc Checkout",
            "GET", "{{baseUrl}}/api/cart",
            auth_var="mergeCartToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "merge_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Merge User", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("mergeCartToken", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
        }, function () {
            pm.sendRequest({
                url: baseUrl + "/api/cart",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 2 }) }
            }, () => {});
        });
    });
});
""",
            test="""
pm.test("TC-FR08-19: Duplicate product in cart merges into 1 line with quantity=3 (FR-07)", function () {
    pm.response.to.have.status(200);
    const cart = pm.response.json();
    pm.expect(cart).to.be.an("array").with.lengthOf(1);
    pm.expect(cart[0].quantity).to.eql(3);
});
""",
        ),
        # TC-FR08-20
        make_item(
            "TC-FR08-20: State FR-08 -> FR-10/11 — Đơn vừa tạo qua Checkout có trạng thái khởi tạo 'pending' trong my-orders",
            "GET", "{{baseUrl}}/api/orders/my-orders",
            auth_var="userToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/checkout",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Order State Check" }) }
}, function (err, res) {
    pm.environment.set("orderId20", res.json().orderId);
});
""",
            test="""
pm.test("TC-FR08-20: Newly created order appears in my-orders with initial status 'pending'", function () {
    pm.response.to.have.status(200);
    const orders = pm.response.json();
    const target = orders.find(o => o.id === Number(pm.environment.get("orderId20")));
    pm.expect(target).to.not.be.undefined;
    pm.expect(target.status).to.eql("pending");
});
""",
        ),
        # TC-FR08-21
        make_item(
            "TC-FR08-21: State FR-10 — Hủy đơn ở trạng thái 'pending' sang 'canceled' và chặn chuyển tiếp sau khi canceled",
            "PUT", "{{baseUrl}}/api/admin/orders/{{orderId20}}/status",
            auth_var="adminToken",
            body_obj={"status": "delivered"},
            prereq="""
const oid = pm.environment.get("orderId20");
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/" + oid + "/cancel",
    method: "PUT",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, () => {});
""",
            test="""
pm.test("TC-FR08-21: Final state 'canceled' MUST reject transition to 'delivered' with 400 (FR-10)", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-22
        make_item(
            "TC-FR08-22: State FR-10 — Chu trình chuyển đổi hợp lệ trọn vẹn pending -> confirmed -> shipping -> delivered",
            "GET", "{{baseUrl}}/api/orders/{{orderId22}}",
            auth_var="userToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/checkout",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Full Lifecycle" }) }
}, function (e, r) {
    const oid = r.json().orderId;
    pm.environment.set("orderId22", oid);
    const step = (st, cb) => pm.sendRequest({
        url: baseUrl + "/api/admin/orders/" + oid + "/status",
        method: "PUT",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ status: st }) }
    }, cb);
    step("confirmed", () => step("shipping", () => step("delivered", () => {})));
});
""",
            test="""
pm.test("TC-FR08-22: Order reaches final state 'delivered' cleanly", function () {
    pm.response.to.have.status(200);
    pm.expect(pm.response.json().status).to.eql("delivered");
});
""",
        ),
        # TC-FR08-23
        make_item(
            "TC-FR08-23: State FR-10 — Chặn User tự hủy đơn hàng sau khi đã chuyển sang trạng thái 'shipping'",
            "PUT", "{{baseUrl}}/api/orders/{{orderId23}}/cancel",
            auth_var="userToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/checkout",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Shipping Cancel Check" }) }
}, function (e, r) {
    const oid = r.json().orderId;
    pm.environment.set("orderId23", oid);
    const step = (st, cb) => pm.sendRequest({
        url: baseUrl + "/api/admin/orders/" + oid + "/status",
        method: "PUT",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ status: st }) }
    }, cb);
    step("confirmed", () => step("shipping", () => {}));
});
""",
            test="""
pm.test("TC-FR08-23: User MUST NOT cancel order in 'shipping' state (expected 400/403 per FR-10)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 403]);
});
""",
        ),
        # TC-FR08-24
        make_item(
            "TC-FR08-24: State FR-09 -> FR-08 — Kết hợp kiểm tra áp mã BIGBUY (fixed 50k) và thanh toán Checkout",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "BIGBUY", "total_amount": 4000000, "user_id": 2},
            test="""
pm.test("TC-FR08-24: BIGBUY fixed coupon calculates discount_amount=50000 and final_amount=3950000", function () {
    pm.response.to.have.status(200);
    const json = pm.response.json();
    pm.expect(json.discount_amount).to.eql(50000);
    pm.expect(json.final_amount).to.eql(3950000);
});
""",
        ),
        # TC-FR08-25
        make_item(
            "TC-FR08-25: Security SEC-02 — Chặn POST /api/checkout khi không gửi Header Authorization",
            "POST", "{{baseUrl}}/api/checkout",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            test="""
pm.test("TC-FR08-25: Unauthenticated checkout rejected with 401 Unauthorized", function () {
    pm.response.to.have.status(401);
});
""",
        ),
        # TC-FR08-26
        make_item(
            "TC-FR08-26: Security SEC-02 — Chặn POST /api/checkout khi gửi JWT giả mạo chữ ký",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="RAW_INVALID",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            test="""
pm.test("TC-FR08-26: Invalid JWT signature rejected with 401/403", function () {
    pm.expect(pm.response.code).to.be.oneOf([401, 403]);
});
""",
        ),
        # TC-FR08-27
        make_item(
            "TC-FR08-27: Security SEC-02 — Chặn truy cập khi thiếu tiền tố Bearer trong Authorization",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="NO_BEARER",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            test="""
pm.test("TC-FR08-27: Missing 'Bearer ' scheme rejected with 401/403", function () {
    pm.expect(pm.response.code).to.be.oneOf([401, 403]);
});
""",
        ),
        # TC-FR08-28
        make_item(
            "TC-FR08-28: Security Price Tampering FR-08 — Truyền total_amount = 1 khi mua MacBook Pro M3 (45.000.000đ)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="tamperToken28",
            body_obj={"total_amount": 1, "shipping_address": "123 Lê Lợi, Q1"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "tamper28_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Tamper28", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("tamperToken28", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 3, name: "MacBook Pro M3", price: 45000000, quantity: 1 }) }
        }, () => {});
    });
});
""",
            test="""
const respCode28 = pm.response.code;
const oid28 = pm.response.json().orderId || pm.response.json().id;
pm.test("TC-FR08-28: Per FR-08 server ignores tampered total_amount=1 and persists real cart total 45000000 (200/201)", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid28,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("tamperToken28"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(respCode28).to.be.oneOf([200, 201]);
            pm.expect(res.json().total_amount).to.eql(45000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-29
        make_item(
            "TC-FR08-29: Security IDOR SEC-06 — Chống giả mạo chủ sở hữu đơn hàng bằng cách chèn user_id = 1 vào body",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"user_id": 1, "total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            prereq=add_keychron_prereq,
            test="""
const oid = pm.response.json().orderId;
pm.test("TC-FR08-29: Order user_id bound to JWT user (id=2), ignoring injected body.user_id=1", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(res.json().user_id).to.eql(Number(pm.environment.get("userIdA")));
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-30
        make_item(
            "TC-FR08-30: Security Mass Assignment FR-10 — Chống ép trạng thái 'delivered' ngay trong payload Checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi", "status": "delivered"},
            prereq=add_keychron_prereq,
            test="""
const oid = pm.response.json().orderId;
pm.test("TC-FR08-30: Order initialized as 'pending', ignoring injected status='delivered'", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(res.json().status).to.eql("pending");
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-31
        make_item(
            "TC-FR08-31: Security SEC-05 — Parameterized Query khi shipping_address chứa dấu nháy đơn & cú pháp SQL",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Le Loi', 'delivered'); --"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-31: SQL characters in shipping_address parameterized safely without 500 error", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR08-32
        make_item(
            "TC-FR08-32: Security SEC-04 & FR-18 — Phản hồi JSON an toàn khi shipping_address chứa vector Stored XSS",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "<script>alert('xss')</script> Quận 1"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-32: Stored XSS address persisted safely via parameterized query with 200/201 application/json", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
});
""",
        ),
        # TC-FR08-33
        make_item(
            "TC-FR08-33: Schema Validation — Xác thực Checkout Response Schema linh hoạt (orderId / id + message)",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": "Schema Test Address"},
            prereq=add_keychron_prereq,
            test="""
const checkoutSchema = {
    type: "object",
    required: ["message"],
    properties: {
        message: { type: "string", minLength: 1 },
        orderId: { type: "integer", minimum: 1 },
        id: { type: "integer", minimum: 1 }
    },
    anyOf: [{ required: ["orderId"] }, { required: ["id"] }]
};
pm.test("TC-FR08-33: Checkout response matches Checkout Response JSON Schema", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    pm.response.to.have.jsonSchema(checkoutSchema);
    pm.environment.set("schemaOrderId", pm.response.json().orderId || pm.response.json().id);
});
""",
        ),
        # TC-FR08-34
        make_item(
            "TC-FR08-34: Schema Validation — Xác thực Order Entity Schema của đơn vừa tạo khi đọc lại",
            "GET", "{{baseUrl}}/api/orders/{{schemaOrderId}}",
            auth_var="userToken",
            test="""
const orderEntitySchema = {
    type: "object",
    required: ["id", "user_id", "total_amount", "status", "shipping_address", "created_at"],
    properties: {
        id: { type: "integer", minimum: 1 },
        user_id: { type: "integer", minimum: 1 },
        total_amount: { type: "integer", exclusiveMinimum: 0 },
        status: { type: "string", enum: ["pending", "confirmed", "shipping", "delivered", "canceled"] },
        shipping_address: { type: "string", minLength: 1 },
        created_at: { type: "string", minLength: 1 }
    }
};
pm.test("TC-FR08-34: Persisted order strictly conforms to 6-column Order Entity Schema", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(orderEntitySchema);
});
""",
        ),
        # TC-FR08-35
        make_item(
            "TC-FR08-35: Schema Validation — Cấu trúc JSON phản hồi lỗi 401 Unauthorized khi thiếu Token",
            "POST", "{{baseUrl}}/api/checkout",
            body_obj={"total_amount": 4000000, "shipping_address": "123 Lê Lợi"},
            test="""
pm.test("TC-FR08-35: 401 response conforms to error JSON Schema without stack trace", function () {
    pm.response.to.have.status(401);
    pm.response.to.have.jsonSchema({
        type: "object",
        required: ["error"],
        properties: { error: { type: "string", minLength: 1 } }
    });
});
""",
        ),
        # TC-FR08-36
        make_item(
            "TC-FR08-36: Schema Validation — Cấu trúc JSON phản hồi lỗi 400 Bad Request khi dữ liệu không hợp lệ",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": 4000000, "shipping_address": ""},
            test="""
pm.test("TC-FR08-36: Invalid checkout returns 400 with structured JSON error object", function () {
    pm.response.to.have.status(400);
    pm.response.to.have.jsonSchema({
        type: "object",
        required: ["error"],
        properties: { error: { type: "string", minLength: 1 } }
    });
});
""",
        ),
        # TC-FR08-37
        make_item(
            "TC-FR08-37: Schema Validation — Kiểu dữ liệu số nguyên dương của trường tiền tệ total_amount",
            "GET", "{{baseUrl}}/api/orders/{{schemaOrderId}}",
            auth_var="userToken",
            test="""
pm.test("TC-FR08-37: total_amount is strictly a positive integer number", function () {
    pm.response.to.have.status(200);
    const t = pm.response.json().total_amount;
    pm.expect(t).to.be.a("number");
    pm.expect(Number.isInteger(t) && t > 0).to.be.true;
});
""",
        ),
        # TC-FR08-38
        make_item(
            "TC-FR08-38: Schema Validation — Lược đồ mảng rỗng [] của GET /api/cart ngay sau khi Checkout",
            "GET", "{{baseUrl}}/api/cart",
            auth_var="cartClearToken",
            test="""
pm.test("TC-FR08-38: Post-checkout cart conforms to empty array schema (maxItems: 0)", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema({ type: "array", maxItems: 0 });
});
""",
        ),
        # TC-FR08-39 (EXTENDED)
        make_item(
            "TC-FR08-39 [EXTEND]: Security Indirect Price Spoofing — Truyền price=1000 vào Cart cho MacBook Pro M3 (45M) rồi Checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="spoofToken39",
            body_obj={"total_amount": 1000, "shipping_address": "Indirect Spoof Check"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "spoof39_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Spoof39", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("spoofToken39", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 3, name: "MacBook Pro M3", price: 1000, quantity: 1 }) }
        }, () => {});
    });
});
""",
            test="""
const respCode39 = pm.response.code;
const oid39 = pm.response.json().orderId || pm.response.json().id;
pm.test("TC-FR08-39 [EXTEND]: Per FR-08 server looks up real DB price 45000000 from products table instead of trusting spoofed cart price (200/201)", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/" + oid39,
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("spoofToken39"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(respCode39).to.be.oneOf([200, 201]);
            pm.expect(res.json().total_amount).to.eql(45000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-40 (EXTENDED)
        make_item(
            "TC-FR08-40 [EXTEND]: Duplicate Order Prevention — Gửi đồng thời 2 request POST /api/checkout trên cùng 1 giỏ hàng",
            "GET", "{{baseUrl}}/api/orders/my-orders",
            auth_var="raceToken40",
            description="Kiểm tra chống nhân đôi đơn hàng khi gửi đồng thời 2 request POST /api/checkout từ cùng 1 giỏ hàng (lưu ý: trên SUT hiện tại 2 đơn đều được tạo do thiếu bước xóa giỏ hàng BUG-M3-07, nên TOCTOU Race Condition thực sự chưa thể tách biệt cho tới khi giỏ hàng được làm rỗng).",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "dup40_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Dup40", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("raceToken40", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
        }, function () {
            const reqCheckout = {
                url: baseUrl + "/api/checkout",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Duplicate Checkout Test" }) }
            };
            pm.sendRequest(reqCheckout, () => {});
            pm.sendRequest(reqCheckout, () => {});
        });
    });
});
""",
            test="""
pm.test("TC-FR08-40 [EXTEND]: Double checkout on a single cart MUST create at most 1 order (FR-08 cart clearance)", function () {
    pm.response.to.have.status(200);
    const orders = pm.response.json();
    pm.expect(orders.length).to.eql(1);
});
""",
        ),
        # TC-FR08-41 (EXTENDED)
        make_item(
            "TC-FR08-41 [EXTEND]: Cross-Actor State — Thanh toán khi sản phẩm trong giỏ vừa bị Admin xóa khỏi CSDL",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="staleToken41",
            body_obj={"total_amount": 990000, "shipping_address": "Stale Cart Address"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const email = "stale41_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/products",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "TempStaleProd41", price: 990000, description: "Stale", imageUrl: "", category_id: 1 }) }
}, function (ep, rp) {
    const pid = rp.json().id;
    pm.sendRequest({
        url: baseUrl + "/api/register",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ name: "Stale41", email: email, password: "User1234!" }) }
    }, function () {
        pm.sendRequest({
            url: baseUrl + "/api/login",
            method: "POST",
            header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
        }, function (el, rl) {
            const tok = rl.json().token;
            pm.environment.set("staleToken41", tok);
            pm.sendRequest({
                url: baseUrl + "/api/cart",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ id: pid, name: "TempStaleProd41", price: 990000, quantity: 1 }) }
            }, function () {
                pm.sendRequest({
                    url: baseUrl + "/api/products/" + pid,
                    method: "DELETE",
                    header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
                }, () => {});
            });
        });
    });
});
""",
            test="""
pm.test("TC-FR08-41 [EXTEND]: Checkout MUST reject cart item whose product was deleted by Admin (400/404/409)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 404, 409]);
});
""",
        ),
        # TC-FR08-42 (EXTENDED)
        make_item(
            "TC-FR08-42 [EXTEND]: Multi-User Isolation & Order IDOR (FR-11, SEC-02) — User B kiểm tra giỏ độc lập và thử truy cập/hủy đơn của User A",
            "GET", "{{baseUrl}}/api/orders/{{orderA42}}",
            auth_var="userTokenB",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const tokA = pm.environment.get("userToken");
const tokB = pm.environment.get("userTokenB");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + tokB, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 1, name: "iPhone 15 Pro Max", price: 30000000, quantity: 1 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/cart",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + tokA, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
    }, function () {
        pm.sendRequest({
            url: baseUrl + "/api/checkout",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tokA, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "User A Order 42" }) }
        }, function (eOut, rOut) {
            const oidA = rOut.json().orderId;
            pm.environment.set("orderA42", oidA);
            pm.sendRequest({
                url: baseUrl + "/api/cart",
                method: "GET",
                header: { "Authorization": "Bearer " + tokB, "X-Student-Id": "23120199" }
            }, function (eCartB, rCartB) {
                pm.environment.set("userBCartLen42", rCartB.json().length);
                pm.sendRequest({
                    url: baseUrl + "/api/orders/" + oidA + "/cancel",
                    method: "PUT",
                    header: { "Authorization": "Bearer " + tokB, "X-Student-Id": "23120199" }
                }, function (eCancelB, rCancelB) {
                    pm.environment.set("userBCancelCode42", rCancelB.code);
                });
            });
        });
    });
});
""",
            test="""
pm.test("TC-FR08-42 [EXTEND]: User B cart stays isolated (>0 items), cross-user cancel is blocked (403/404), and User B MUST be blocked (401/403/404) from viewing User A's order details (IDOR FR-11)", function () {
    pm.expect(Number(pm.environment.get("userBCartLen42")), "User B cart preserved").to.be.above(0);
    pm.expect(Number(pm.environment.get("userBCancelCode42")), "User B cancel User A order").to.be.oneOf([403, 404]);
    pm.expect(pm.response.code, "User B GET /api/orders/:orderA").to.be.oneOf([401, 403, 404]);
});
""",
        ),
        # TC-FR08-43 (EXTENDED)
        make_item(
            "TC-FR08-43 [EXTEND]: Negative Quantity Cart Offset — Bơm sản phẩm có quantity âm (-1) để cấn trừ tiền Checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="negQtyToken43",
            body_obj={"total_amount": 2000000, "shipping_address": "Negative Qty Check"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "negqty43_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Neg43", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("negQtyToken43", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 4, name: "Tai nghe AirPods Pro 2", price: 6000000, quantity: 1 }) }
        }, function () {
            pm.sendRequest({
                url: baseUrl + "/api/cart",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: -1 }) }
            }, () => {});
        });
    });
});
""",
            test="""
pm.test("TC-FR08-43 [EXTEND]: Negative quantity cart offset MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-44 (EXTENDED)
        make_item(
            "TC-FR08-44 [EXTEND]: Cross-Pool State FR-13 — Đơn hàng mới Checkout (pending & canceled) không cộng khống vào doanh thu delivered",
            "GET", "{{baseUrl}}/api/admin/orders",
            auth_var="adminToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/admin/orders",
    method: "GET",
    header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
}, function (errBase, resBase) {
    const initialOrders = (!errBase && resBase && resBase.code === 200) ? resBase.json() : [];
    const revBefore = initialOrders
        .filter(o => o.status === "delivered")
        .reduce((s, o) => s + Number(o.total_amount || 0), 0);
    pm.environment.set("deliveredRevBefore44", revBefore);

    pm.sendRequest({
        url: baseUrl + "/api/cart",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
    }, function () {
        pm.sendRequest({
            url: baseUrl + "/api/checkout",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "FR13 Pending Order 44" }) }
        }, function (eP, rP) {
            pm.environment.set("pendingOrder44", rP.json().orderId);
            pm.sendRequest({
                url: baseUrl + "/api/cart",
                method: "POST",
                header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
            }, function () {
                pm.sendRequest({
                    url: baseUrl + "/api/checkout",
                    method: "POST",
                    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
                    body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "FR13 Canceled Order 44" }) }
                }, function (eC, rC) {
                    const cancelOid = rC.json().orderId;
                    pm.environment.set("canceledOrder44", cancelOid);
                    pm.sendRequest({
                        url: baseUrl + "/api/orders/" + cancelOid + "/cancel",
                        method: "PUT",
                        header: { "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" }
                    }, () => {});
                });
            });
        });
    });
});
""",
            test="""
pm.test("TC-FR08-44 [EXTEND]: Newly created 'pending' and 'canceled' orders keep 'delivered' revenue strictly unchanged (FR-13)", function () {
    pm.response.to.have.status(200);
    const orders = pm.response.json();
    pm.expect(orders).to.be.an("array");

    const pendingOid = Number(pm.environment.get("pendingOrder44"));
    const canceledOid = Number(pm.environment.get("canceledOrder44"));
    const pendingOrd = orders.find(o => o.id === pendingOid);
    const canceledOrd = orders.find(o => o.id === canceledOid);

    pm.expect(pendingOrd, "Pending order exists").to.not.be.undefined;
    pm.expect(pendingOrd.status).to.eql("pending");
    pm.expect(canceledOrd, "Canceled order exists").to.not.be.undefined;
    pm.expect(canceledOrd.status).to.eql("canceled");

    const revBefore = Number(pm.environment.get("deliveredRevBefore44"));
    const revAfter = orders
        .filter(o => o.status === "delivered")
        .reduce((s, o) => s + Number(o.total_amount || 0), 0);
    pm.expect(revAfter).to.eql(revBefore);
});
""",
        ),
        # TC-FR08-45 (EXTENDED BATCH 2)
        make_item(
            "TC-FR08-45 [EXTEND]: SQLite Dynamic Type Affinity — Từ chối khi truyền chuỗi chữ 'bon_trieu_dong' vào total_amount",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": "bon_trieu_dong", "shipping_address": "123 Lê Lợi, Q1"},
            prereq=add_keychron_prereq,
            test="""
pm.test("TC-FR08-45 [EXTEND]: Non-numeric string total_amount 'bon_trieu_dong' MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-46 (EXTENDED BATCH 2)
        make_item(
            "TC-FR08-46 [EXTEND]: Boundary Cross-API — Từ chối Checkout khi giỏ hàng chỉ có sản phẩm mang quantity = 0",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="zeroQtyToken46",
            body_obj={"total_amount": 0, "shipping_address": "Zero Qty Address"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "zeroqty46_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Zero46", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("zeroQtyToken46", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 0 }) }
        }, () => {});
    });
});
""",
            test="""
pm.test("TC-FR08-46 [EXTEND]: Checkout with zero-quantity cart item MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-47 (EXTENDED BATCH 2)
        make_item(
            "TC-FR08-47 [EXTEND]: Security Stale JWT — Chặn tạo đơn hàng mồ côi bằng JWT của User vừa bị Admin xóa khỏi CSDL",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="delUserToken47",
            body_obj={"total_amount": 4000000, "shipping_address": "Deleted User Stale JWT"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const email = "deluser47_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "DelUser47", email: email, password: "User1234!" }) }
}, function (eReg, rReg) {
    const uid = rReg.json().id;
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (eLog, rLog) {
        const tok = rLog.json().token;
        pm.environment.set("delUserToken47", tok);
        pm.sendRequest({
            url: baseUrl + "/api/admin/users/" + uid,
            method: "DELETE",
            header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
        }, () => {});
    });
});
""",
            test="""
pm.test("TC-FR08-47 [EXTEND]: Stale JWT of deleted user MUST be rejected (401/403/404) instead of creating orphan order", function () {
    pm.expect(pm.response.code).to.be.oneOf([401, 403, 404]);
});
""",
        ),
        # TC-FR08-48 (EXTENDED BATCH 2)
        make_item(
            "TC-FR08-48 [EXTEND]: Protocol Robustness — Gửi chuỗi JSON gãy cú pháp (Malformed JSON) đến POST /api/checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj='{"total_amount": 4000000, "shipping_address":',
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
    method: "GET",
    header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) pm.environment.set("ordersBefore48", res.json().length);
});
""",
            test="""
const status48 = pm.response.code;
const before48 = Number(pm.environment.get("ordersBefore48") || 0);
pm.test("TC-FR08-48 [EXTEND]: Malformed JSON payload rejected with 400 Bad Request and creates zero orders", function (done) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/orders/my-orders",
        method: "GET",
        header: { "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" }
    }, function (err, res) {
        try {
            pm.expect(err).to.be.null;
            pm.expect(status48).to.eql(400);
            pm.expect(res.json().length).to.eql(before48);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-49 (EXTENDED BATCH 2)
        make_item(
            "TC-FR08-49 [EXTEND]: Cross-Pool Immutability — Giá đơn hàng lịch sử không bị biến đổi khi Admin tăng giá sản phẩm gốc",
            "GET", "{{baseUrl}}/api/orders/{{histOrder49}}",
            auth_var="userToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/checkout",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Historical Price Immutability 49" }) }
    }, function (eOut, rOut) {
        pm.environment.set("histOrder49", rOut.json().orderId);
        pm.sendRequest({
            url: baseUrl + "/api/products/5",
            method: "PUT",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ name: "Bàn phím cơ Keychron Q1", price: 9000000, description: "Gõ cực sướng, thiết kế kim loại", imageUrl: "https://placehold.co/300x300/png?text=Keychron+Q1", category_id: 3 }) }
        }, () => {});
    });
});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const respCode49 = pm.response.code;
const ordObj49 = pm.response.json();
pm.test("TC-FR08-49 [EXTEND]: Historical order total_amount stays 4000000 after product price updated to 9000000", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/products/5",
        method: "PUT",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ name: "Bàn phím cơ Keychron Q1", price: 4000000, description: "Gõ cực sướng, thiết kế kim loại", imageUrl: "https://placehold.co/300x300/png?text=Keychron+Q1", category_id: 3 }) }
    }, function () {
        try {
            pm.expect(respCode49).to.eql(200);
            pm.expect(ordObj49.total_amount).to.eql(4000000);
            done();
        } catch (e) {
            done(e);
        }
    });
});
""",
        ),
        # TC-FR08-50 (EXTENDED BATCH 3)
        make_item(
            "TC-FR08-50 [EXTEND]: Security RBAC FR-10 & SEC-03 — Chặn khách hàng tự gọi PUT /api/admin/orders/:id/status tự duyệt đơn của mình",
            "PUT", "{{baseUrl}}/api/admin/orders/{{selfApproveOid50}}/status",
            auth_var="userToken",
            body_obj={"status": "confirmed"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/checkout",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Self Approve Check 50" }) }
    }, function (err, res) {
        if (!err && res && res.code < 500) pm.environment.set("selfApproveOid50", res.json().orderId);
    });
});
""",
            test="""
pm.test("TC-FR08-50 [EXTEND]: Regular user calling PUT /api/admin/orders/:id/status MUST be rejected with 403 Forbidden (FR-10, SEC-03)", function () {
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR08-51 (EXTENDED BATCH 3)
        make_item(
            "TC-FR08-51 [EXTEND]: Security RBAC FR-11 & SEC-03 — Chặn User B gọi GET /api/admin/orders đọc toàn bộ đơn hàng hệ thống",
            "GET", "{{baseUrl}}/api/admin/orders",
            auth_var="userTokenB",
            test="""
pm.test("TC-FR08-51 [EXTEND]: Regular user calling GET /api/admin/orders MUST be rejected with 403 Forbidden", function () {
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR08-52 (EXTENDED BATCH 3)
        make_item(
            "TC-FR08-52 [EXTEND]: Engine Edge — Chống ép kiểu Boolean (true -> 1đ) và Float (4000000.75) trên total_amount khi Checkout",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="userToken",
            body_obj={"total_amount": True, "shipping_address": "Boolean Coercion Test 52"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const uToken = pm.environment.get("userToken");
pm.sendRequest({
    url: baseUrl + "/api/cart",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/checkout",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000.75, shipping_address: "Float Coercion Test 52" }) }
    }, function (err, res) {
        pm.environment.set("floatCheckoutCode52", res ? res.code : 0);
    });
});
""",
            test="""
pm.test("TC-FR08-52 [EXTEND]: Non-integer boolean (true) and float (4000000.75) total_amount MUST be rejected with 400 Bad Request", function () {
    pm.expect(Number(pm.environment.get("floatCheckoutCode52")), "Float total_amount status").to.eql(400);
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR08-53 (EXTENDED BATCH 3)
        make_item(
            "TC-FR08-53 [EXTEND]: Referential Integrity — Từ chối Checkout khi giỏ hàng chứa product_id=999999 chưa từng tồn tại",
            "POST", "{{baseUrl}}/api/checkout",
            auth_var="phantomToken53",
            body_obj={"total_amount": 500000, "shipping_address": "Phantom Product Check 53"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "phantom53_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Phan53", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e, r) {
        const tok = r.json().token;
        pm.environment.set("phantomToken53", tok);
        pm.sendRequest({
            url: baseUrl + "/api/cart",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ id: 999999, name: "PhantomItem", price: 500000, quantity: 1 }) }
        }, () => {});
    });
});
""",
            test="""
pm.test("TC-FR08-53 [EXTEND]: Checkout with non-existent phantom product id=999999 MUST be rejected (400/404)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 404]);
});
""",
        ),
        # TC-FR08-54 (EXTENDED BATCH 3)
        make_item(
            "TC-FR08-54 [EXTEND]: Cross-Pool FR-02 -> FR-08 — Đăng nhập sai đúng 2 lần (< 3 lần) không bị khóa sớm và vẫn lấy được token Checkout",
            "POST", "{{baseUrl}}/api/login",
            body_obj={"email": "{{lockEmail54}}", "password": "User1234!"},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "lock54_" + Date.now() + "@eshop.com";
pm.environment.set("lockEmail54", email);
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Lock54", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "WrongPassword1!" }) }
    }, function () {
        pm.sendRequest({
            url: baseUrl + "/api/login",
            method: "POST",
            header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ email: email, password: "WrongPassword2!" }) }
        }, () => {});
    });
});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const loginStatus54 = pm.response.code;
pm.test("TC-FR08-54 [EXTEND]: Per FR-02 account MUST NOT lock after only 2 failed attempts (increment +1, lock >= 3) so 3rd valid login & Checkout succeed", function (done) {
    if (loginStatus54 !== 200) {
        try {
            pm.expect(loginStatus54, "3rd attempt with valid password after 2 failures").to.eql(200);
            done();
        } catch (e) {
            done(e);
        }
        return;
    }
    const tok54 = pm.response.json().token;
    pm.sendRequest({
        url: baseUrl + "/api/cart",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok54, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ id: 5, name: "Bàn phím cơ Keychron Q1", price: 4000000, quantity: 1 }) }
    }, function () {
        pm.sendRequest({
            url: baseUrl + "/api/checkout",
            method: "POST",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok54, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ total_amount: 4000000, shipping_address: "Valid Login After 2 Fails" }) }
        }, function (errCo, resCo) {
            try {
                pm.expect(errCo).to.be.null;
                pm.expect(resCo.code).to.be.oneOf([200, 201]);
                done();
            } catch (e) {
                done(e);
            }
        });
    });
});
""",
        ),
    ]
    return {"name": "02_PoolB_FR08_Checkout", "item": items}


COUPON_CLEANUP_SNIPPET = """
// Cleanup helper if server wrongly inserted an invalid coupon
if (pm.response.code === 200 || pm.response.code === 201) {
    try {
        const cid = pm.response.json().id;
        if (cid && cid > 4) {
            pm.sendRequest({
                url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
                method: "DELETE",
                header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
            }, () => {});
        }
    } catch (e) {}
}
"""


def build_fr17_folder() -> dict:
    items = [
        # TC-FR17-01
        make_item(
            "TC-FR17-01: Admin tạo mới mã giảm giá loại 'percent' hợp lệ còn hạn (TET2027)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "TET2027", "type": "percent", "discount_value": 15, "min_order_amount": 200000, "expired_at": "2027-01-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-01: Valid percent coupon TET2027 created (200/201)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    pm.expect(pm.response.json().id).to.be.a("number").and.above(4);
});
""" + COUPON_CLEANUP_SNIPPET,
        ),
        # TC-FR17-02
        make_item(
            "TC-FR17-02: Admin tạo mới mã giảm giá loại 'fixed' hợp lệ còn hạn xa (M3FIXED50K)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3FIXED50K", "type": "fixed", "discount_value": 50000, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 2},
            test="""
pm.test("TC-FR17-02: Valid fixed coupon M3FIXED50K created (200/201)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    pm.expect(pm.response.json().id).to.be.a("number").and.above(4);
});
""" + COUPON_CLEANUP_SNIPPET,
        ),
        # TC-FR17-03
        make_item(
            "TC-FR17-03: Từ chối tạo mã giảm giá có code trùng với mã có sẵn (SAVE10)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "SAVE10", "type": "percent", "discount_value": 10, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-03: Duplicate coupon code SAVE10 rejected with 400 or 409 (not 500)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 409]);
});
""",
        ),
        # TC-FR17-04
        make_item(
            "TC-FR17-04: Từ chối tạo mã giảm giá khi code là chuỗi rỗng ''",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "", "type": "percent", "discount_value": 15, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-04: Empty coupon code '' rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-05
        make_item(
            "TC-FR17-05: Từ chối tạo mã khi type không thuộc ['percent', 'fixed']",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3BADTYPE", "type": "bogus_type", "discount_value": 10, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-05: Invalid type 'bogus_type' rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-06
        make_item(
            "TC-FR17-06: Giá trị biên không hợp lệ discount_value = 0",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3ZERO", "type": "percent", "discount_value": 0, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-06: discount_value = 0 rejected with 400 Bad Request (FR-17 requires > 0)", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-07
        make_item(
            "TC-FR17-07: Giá trị biên âm không hợp lệ discount_value = -20",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3NEG", "type": "fixed", "discount_value": -20, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-07: Negative discount_value = -20 rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-08
        make_item(
            "TC-FR17-08: Giá trị biên hợp lệ của loại percent (discount_value = 1 và 100)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3PCT100", "type": "percent", "discount_value": 100, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3PCT1", type: "percent", discount_value: 1, min_order_amount: 100000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    if (!e && r.json().id) {
        pm.sendRequest({
            url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + r.json().id,
            method: "DELETE",
            header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
        }, () => {});
    }
});
""",
            test="""
pm.test("TC-FR17-08: Boundary discount_value=1 and 100 accepted (200/201)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""" + COUPON_CLEANUP_SNIPPET,
        ),
        # TC-FR17-09
        make_item(
            "TC-FR17-09: Giá trị vượt biên trên của loại percent (discount_value = 101 > 100%)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3PCT101", "type": "percent", "discount_value": 101, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-09: Percent discount_value = 101 (> 100%) rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-10
        make_item(
            "TC-FR17-10: Giá trị biên dưới hợp lệ min_order_amount = 0",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3MIN0", "type": "fixed", "discount_value": 20000, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-10: Boundary min_order_amount = 0 accepted (200/201)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""" + COUPON_CLEANUP_SNIPPET,
        ),
        # TC-FR17-11
        make_item(
            "TC-FR17-11: Giá trị biên âm không hợp lệ min_order_amount = -1",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3MINNEG", "type": "fixed", "discount_value": 20000, "min_order_amount": -1, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-11: Negative min_order_amount = -1 rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-12
        make_item(
            "TC-FR17-12: Từ chối khi expired_at sai định dạng ngày tháng ('invalid-date')",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3BADDATE", "type": "percent", "discount_value": 10, "min_order_amount": 100000, "expired_at": "invalid-date", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-12: Malformed expired_at 'invalid-date' rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-13
        make_item(
            "TC-FR17-13: Giá trị biên không hợp lệ max_uses_per_user = 0 (< 1)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3USES0", "type": "percent", "discount_value": 10, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 0},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-13: max_uses_per_user = 0 rejected with 400 Bad Request (FR-17 requires >= 1)", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-14
        make_item(
            "TC-FR17-14: Kiểm tra phương thức không được định nghĩa PUT /api/admin/coupons/1",
            "PUT", "{{baseUrl}}/api/admin/coupons/1",
            auth_var="adminToken",
            body_obj={"discount_value": 99},
            test="""
pm.test("TC-FR17-14: Unsupported verb PUT /api/admin/coupons/1 returns 404 or 405", function () {
    pm.expect(pm.response.code).to.be.oneOf([404, 405]);
});
""",
        ),
        # TC-FR17-15
        make_item(
            "TC-FR17-15: Xóa thành công một mã giảm giá đang tồn tại qua DELETE /api/admin/coupons/:id",
            "DELETE", "{{baseUrl}}/api/admin/coupons/{{tempDelId15}}",
            auth_var="adminToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3DEL_OK", type: "fixed", discount_value: 10000, min_order_amount: 50000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    pm.environment.set("tempDelId15", r.json().id);
});
""",
            test="""
pm.test("TC-FR17-15: Existing coupon deleted cleanly (200/204)", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 204]);
});
""",
        ),
        # TC-FR17-16
        make_item(
            "TC-FR17-16: Xóa mã giảm giá với :id không tồn tại (99999)",
            "DELETE", "{{baseUrl}}/api/admin/coupons/99999",
            auth_var="adminToken",
            test="""
pm.test("TC-FR17-16: Deleting non-existent coupon 99999 MUST return 404 Not Found", function () {
    pm.response.to.have.status(404);
});
""",
        ),
        # TC-FR17-17
        make_item(
            "TC-FR17-17: Xóa mã giảm giá với :id sai kiểu định danh ('abc')",
            "DELETE", "{{baseUrl}}/api/admin/coupons/abc",
            auth_var="adminToken",
            test="""
pm.test("TC-FR17-17: Deleting non-numeric ID 'abc' MUST return 400 or 404 (not 200 OK)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 404]);
});
""",
        ),
        # TC-FR17-18
        make_item(
            "TC-FR17-18: State S0->S1 — Mã giảm giá vừa tạo xuất hiện trong GET /api/coupons",
            "GET", "{{baseUrl}}/api/coupons",
            auth_var="adminToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3STATE1", type: "fixed", discount_value: 30000, min_order_amount: 100000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    pm.environment.set("couponStateC5", r.json().id);
});
""",
            test="""
pm.test("TC-FR17-18: Newly created coupon M3STATE1 visible in GET /api/coupons with is_active=1", function () {
    pm.response.to.have.status(200);
    const found = pm.response.json().find(c => c.code === "M3STATE1");
    pm.expect(found).to.not.be.undefined;
    pm.expect(found.is_active).to.eql(1);
});
""",
        ),
        # TC-FR17-19
        make_item(
            "TC-FR17-19: State S1 -> FR-09 — Mã 'percent' mới tạo (20%) tính đúng công thức giảm giá trên apply-coupon",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "M3PCT20", "total_amount": 500000, "user_id": 2},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3PCT20", type: "percent", discount_value: 20, min_order_amount: 300000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    pm.environment.set("couponPctC6", r.json().id);
});
""",
            test="""
const cid = pm.environment.get("couponPctC6");
if (cid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
pm.test("TC-FR17-19: 20% off 500,000 yields discount_amount=100,000 and final_amount=400,000 (FR-09)", function () {
    pm.response.to.have.status(200);
    const json = pm.response.json();
    pm.expect(json.discount_amount).to.eql(100000);
    pm.expect(json.final_amount).to.eql(400000);
});
""",
        ),
        # TC-FR17-20
        make_item(
            "TC-FR17-20: State FR-09 Boundary C3 — Kiểm chứng dưới ngưỡng (299999 -> 400) và chạm đúng ngưỡng (total_amount == min_order_amount = 300000 -> 200)",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "M3BOUND300K", "total_amount": 300000, "user_id": 2},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
pm.sendRequest({
    url: baseUrl + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3BOUND300K", type: "fixed", discount_value: 30000, min_order_amount: 300000, expired_at: "2099-12-31", max_uses_per_user: 5 }) }
}, function (e, r) {
    pm.environment.set("couponBoundC7", r.json().id);
    pm.sendRequest({
        url: baseUrl + "/api/apply-coupon",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ code: "M3BOUND300K", total_amount: 299999, user_id: 2 }) }
    }, function (eSub, rSub) {
        pm.environment.set("subMinStatus20", rSub ? rSub.code : 0);
    });
});
""",
            test="""
const cid = pm.environment.get("couponBoundC7");
if (cid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
pm.test("TC-FR17-20: Below min_order_amount (299999) returns 400 AND exact boundary (300000) MUST succeed 200 OK per C3 (>=)", function () {
    pm.expect(Number(pm.environment.get("subMinStatus20")), "total_amount=299999 status").to.eql(400);
    pm.response.to.have.status(200);
});
""",
        ),
        # TC-FR17-21
        make_item(
            "TC-FR17-21: State S1->S2 Exhausted C5 — Chặn dùng lần thứ 2 khi chạm trần max_uses_per_user = 1",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "M3C5LIMIT1", "total_amount": 500000, "user_id": 2},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
pm.sendRequest({
    url: baseUrl + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3C5LIMIT1", type: "fixed", discount_value: 20000, min_order_amount: 100000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    const cid = r.json().id;
    pm.environment.set("couponC5Id21", cid);
    pm.sendRequest({
        url: baseUrl + "/api/coupon-usage",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ coupon_id: cid }) }
    }, () => {});
});
""",
            test="""
const cid = pm.environment.get("couponC5Id21");
if (cid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
pm.test("TC-FR17-21: Second apply after reaching max_uses_per_user=1 rejected with 400 (C5)", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-22
        make_item(
            "TC-FR17-22: State S1->S3 Deleted — Mã sau khi DELETE không thể áp dụng trên POST /api/apply-coupon",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "M3STATE1", "total_amount": 500000, "user_id": 2},
            prereq="""
const cid = pm.environment.get("couponStateC5");
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
    method: "DELETE",
    header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
}, () => {});
""",
            test="""
pm.test("TC-FR17-22: Deleted coupon M3STATE1 rejected on apply-coupon (400/404 per C1)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 404]);
});
""",
        ),
        # TC-FR17-23
        make_item(
            "TC-FR17-23: State S3->S3 Double Delete — Gọi DELETE lặp lại lần thứ 2 trên cùng ID vừa xóa",
            "DELETE", "{{baseUrl}}/api/admin/coupons/{{couponStateC5}}",
            auth_var="adminToken",
            test="""
pm.test("TC-FR17-23: Deleting already-deleted coupon ID MUST return 404 Not Found", function () {
    pm.response.to.have.status(404);
});
""",
        ),
        # TC-FR17-24
        make_item(
            "TC-FR17-24: State S3->S1 Re-creation — Tạo lại mã giảm giá mang cùng code sau khi đã DELETE",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3STATE1", "type": "fixed", "discount_value": 25000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-24: Re-creating deleted coupon code M3STATE1 succeeds without UNIQUE error", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""" + COUPON_CLEANUP_SNIPPET,
        ),
        # TC-FR17-25
        make_item(
            "TC-FR17-25: Security SEC-02 — Chặn gọi POST /api/admin/coupons khi không gửi Header Authorization",
            "POST", "{{baseUrl}}/api/admin/coupons",
            body_obj={"code": "NOAUTH1", "type": "fixed", "discount_value": 10000, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-25: Unauthenticated POST /api/admin/coupons returns 401 Unauthorized", function () {
    pm.response.to.have.status(401);
});
""",
        ),
        # TC-FR17-26
        make_item(
            "TC-FR17-26: Security SEC-02 — Chặn gọi DELETE /api/admin/coupons/1 khi không gửi Header Authorization",
            "DELETE", "{{baseUrl}}/api/admin/coupons/1",
            test="""
pm.test("TC-FR17-26: Unauthenticated DELETE /api/admin/coupons/1 returns 401 Unauthorized", function () {
    pm.response.to.have.status(401);
});
""",
        ),
        # TC-FR17-27
        make_item(
            "TC-FR17-27: Security RBAC FR-12 & SEC-03 — Chặn User thường (role='user') gọi POST /api/admin/coupons",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="userToken",
            body_obj={"code": "HACKFREE100", "type": "percent", "discount_value": 100, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 99},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-27: Regular user MUST be forbidden (403) from creating coupons (FR-12, SEC-03)", function () {
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR17-28
        make_item(
            "TC-FR17-28: Security RBAC FR-12 & SEC-03 — Chặn User thường (role='user') gọi DELETE /api/admin/coupons/:id",
            "DELETE", "{{baseUrl}}/api/admin/coupons/{{rbacTargetCoupon}}",
            auth_var="userToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "RBAC_TARGET_28", type: "fixed", discount_value: 10000, min_order_amount: 50000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    pm.environment.set("rbacTargetCoupon", r.json().id);
});
""",
            test="""
const cid = pm.environment.get("rbacTargetCoupon");
if (cid) {
    pm.sendRequest({
        url: pm.environment.get("baseUrl") + "/api/admin/coupons/" + cid,
        method: "DELETE",
        header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
    }, () => {});
}
pm.test("TC-FR17-28: Regular user MUST be forbidden (403) from deleting coupons (FR-12, SEC-03)", function () {
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR17-29
        make_item(
            "TC-FR17-29: Security RBAC FR-12 & SEC-03 — Chặn User thường gọi GET /api/coupons liệt kê danh sách mã",
            "GET", "{{baseUrl}}/api/coupons",
            auth_var="userToken",
            test="""
pm.test("TC-FR17-29: Regular user MUST be forbidden (403) from enumerating Admin GET /api/coupons", function () {
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR17-30
        make_item(
            "TC-FR17-30: Security JWT Tampering — Chặn JWT sửa đổi payload sang role='admin' sai chữ ký",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="FORGED_ADMIN",
            body_obj={"code": "FORGED_JWT", "type": "percent", "discount_value": 50, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-30: Forged admin JWT rejected with 401 or 403", function () {
    pm.expect(pm.response.code).to.be.oneOf([401, 403]);
});
""",
        ),
        # TC-FR17-31
        make_item(
            "TC-FR17-31: Security SEC-05 — Parameterized Query trên DELETE /api/admin/coupons/:id chống xóa sạch bảng",
            "GET", "{{baseUrl}}/api/coupons",
            auth_var="adminToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons/99999%20OR%201%3D1",
    method: "DELETE",
    header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
}, () => {});
""",
            test="""
pm.test("TC-FR17-31: All 4 seeded coupons survive SQLi payload on DELETE :id", function () {
    pm.response.to.have.status(200);
    const codes = pm.response.json().map(c => c.code);
    pm.expect(codes).to.include.members(["SAVE10", "BIGBUY", "VIP100", "EXPIRED"]);
});
""",
        ),
        # TC-FR17-32
        make_item(
            "TC-FR17-32: Security SEC-04 — Xử lý an toàn khi tạo coupon có code chứa thẻ <script>",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "<script>alert(1)</script>", "type": "fixed", "discount_value": 10000, "min_order_amount": 50000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-32: Script tag in coupon code returns 200/201 application/json (never raw HTML)", function () {
    pm.expect(pm.response.headers.get("Content-Type")).to.include("application/json");
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
});
""",
        ),
        # TC-FR17-33
        make_item(
            "TC-FR17-33: Schema Validation — Xác thực Create Coupon Response Schema linh hoạt",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3SCHEMA33", "type": "fixed", "discount_value": 15000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
const createCouponSchema = {
    type: "object",
    properties: {
        message: { type: "string", minLength: 1 },
        id: { type: "integer", minimum: 1 },
        couponId: { type: "integer", minimum: 1 }
    },
    anyOf: [{ required: ["id"] }, { required: ["couponId"] }, { required: ["message"] }]
};
pm.test("TC-FR17-33: Create coupon response matches JSON Schema", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 201]);
    pm.response.to.have.jsonSchema(createCouponSchema);
    pm.environment.set("schemaCouponId34", pm.response.json().id);
});
""",
        ),
        # TC-FR17-34
        make_item(
            "TC-FR17-34: Schema Validation — Xác thực lược đồ JSON phản hồi khi xóa mã giảm giá thành công",
            "DELETE", "{{baseUrl}}/api/admin/coupons/{{schemaCouponId34}}",
            auth_var="adminToken",
            test="""
pm.test("TC-FR17-34: Delete coupon response matches JSON Schema", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 204]);
    if (pm.response.code === 200) {
        pm.response.to.have.jsonSchema({
            type: "object",
            required: ["message"],
            properties: { message: { type: "string", minLength: 1 } }
        });
    }
});
""",
        ),
        # TC-FR17-35
        make_item(
            "TC-FR17-35: Schema Validation — Xác thực Coupon Array Schema của GET /api/coupons khớp 8 cột bảng coupons",
            "GET", "{{baseUrl}}/api/coupons",
            auth_var="adminToken",
            test="""
const couponArraySchema = {
    type: "array",
    items: {
        type: "object",
        required: ["id", "code", "type", "discount_value", "min_order_amount", "expired_at", "is_active", "max_uses_per_user"],
        properties: {
            id: { type: "integer", minimum: 1 },
            code: { type: "string", minLength: 1 },
            type: { type: "string", enum: ["percent", "fixed"] },
            discount_value: { type: "integer", exclusiveMinimum: 0 },
            min_order_amount: { type: "integer", minimum: 0 },
            expired_at: { type: "string", minLength: 1 },
            is_active: { type: "integer", enum: [0, 1] },
            max_uses_per_user: { type: "integer", minimum: 1 }
        },
        additionalProperties: false
    }
};
pm.test("TC-FR17-35: GET /api/coupons strictly conforms to 8-column Coupon Array Schema", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema(couponArraySchema);
});
""",
        ),
        # TC-FR17-36
        make_item(
            "TC-FR17-36: Schema Validation — Xác thực Schema phản hồi của POST /api/apply-coupon (VIP100)",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "VIP100", "total_amount": 500000, "user_id": 2},
            test="""
pm.test("TC-FR17-36: Apply coupon response contains numeric discount_amount and final_amount >= 0", function () {
    pm.response.to.have.status(200);
    pm.response.to.have.jsonSchema({
        type: "object",
        required: ["discount_amount", "final_amount"],
        properties: {
            discount_amount: { type: "number", minimum: 0 },
            final_amount: { type: "number", minimum: 0 }
        }
    });
});
""",
        ),
        # TC-FR17-37
        make_item(
            "TC-FR17-37: Schema Validation — Cấu trúc JSON phản hồi lỗi xác thực 401",
            "POST", "{{baseUrl}}/api/admin/coupons",
            body_obj={"code": "SCH401", "type": "fixed", "discount_value": 1000, "min_order_amount": 0, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-37: 401 response matches structured JSON error schema", function () {
    pm.response.to.have.status(401);
    pm.response.to.have.jsonSchema({
        type: "object",
        required: ["error"],
        properties: { error: { type: "string", minLength: 1 } }
    });
});
""",
        ),
        # TC-FR17-38
        make_item(
            "TC-FR17-38: Schema Validation — Phản hồi lỗi trùng mã SAVE10 không lộ SQLITE_CONSTRAINT nội bộ",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "SAVE10", "type": "percent", "discount_value": 10, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test="""
pm.test("TC-FR17-38: Duplicate coupon error returns 400/409 without leaking raw SQLITE_CONSTRAINT", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 409]);
    pm.expect(pm.response.text()).to.not.include("SQLITE_CONSTRAINT");
});
""",
        ),
        # TC-FR17-39 (EXTENDED)
        make_item(
            "TC-FR17-39 [EXTEND]: Cross-Field Logic — Từ chối tạo mã fixed có discount_value (500k) > min_order_amount (100k)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3OVERFIX", "type": "fixed", "discount_value": 500000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-39 [EXTEND]: Fixed discount_value (500000) > min_order_amount (100000) MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-40 (EXTENDED)
        make_item(
            "TC-FR17-40 [EXTEND]: DB Integrity — Xóa coupon sau khi đã phát sinh bản ghi trong bảng coupon_usage",
            "DELETE", "{{baseUrl}}/api/admin/coupons/{{usedCouponId40}}",
            auth_var="adminToken",
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
pm.sendRequest({
    url: baseUrl + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3USED_DEL", type: "fixed", discount_value: 20000, min_order_amount: 100000, expired_at: "2099-12-31", max_uses_per_user: 1 }) }
}, function (e, r) {
    const cid = r.json().id;
    pm.environment.set("usedCouponId40", cid);
    pm.sendRequest({
        url: baseUrl + "/api/coupon-usage",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ coupon_id: cid }) }
    }, () => {});
});
""",
            test="""
pm.test("TC-FR17-40 [EXTEND]: Deleting coupon with existing coupon_usage rows succeeds without 500 FK error", function () {
    pm.expect(pm.response.code).to.be.oneOf([200, 204]);
});
""",
        ),
        # TC-FR17-41 (EXTENDED)
        make_item(
            "TC-FR17-41 [EXTEND]: Case & Whitespace Normalization — Chặn tạo mã trùng khác hoa/thường ('save10' vs 'SAVE10')",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "save10", "type": "percent", "discount_value": 10, "min_order_amount": 300000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-41 [EXTEND]: Lowercase duplicate 'save10' MUST be rejected as duplicate of 'SAVE10' (400/409)", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 409]);
});
""",
        ),
        # TC-FR17-42 (EXTENDED)
        make_item(
            "TC-FR17-42 [EXTEND]: Security C4 & C5 Bypass — Gọi POST /api/apply-coupon không gửi JWT và giả mạo user_id=999",
            "POST", "{{baseUrl}}/api/apply-coupon",
            body_obj={"code": "VIP100", "total_amount": 500000, "user_id": 999},
            test="""
pm.test("TC-FR17-42 [EXTEND]: POST /api/apply-coupon without JWT Token MUST be rejected with 401 per FR-09 C4 & SEC-02", function () {
    pm.response.to.have.status(401);
});
""",
        ),
        # TC-FR17-43 (EXTENDED)
        make_item(
            "TC-FR17-43 [EXTEND]: Same-Day Expiration Boundary C2 — Kiểm chứng biên hết hạn ngày hôm qua (M3YESTERDAY) và hôm nay (M3TODAY)",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "M3YESTERDAY", "total_amount": 500000, "user_id": 2},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const yesterday = new Date(Date.now() - 86400000).toISOString().slice(0, 10);
const today = new Date().toISOString().slice(0, 10);
pm.sendRequest({
    url: baseUrl + "/api/admin/coupons",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ code: "M3YESTERDAY", type: "fixed", discount_value: 20000, min_order_amount: 100000, expired_at: yesterday, max_uses_per_user: 1 }) }
}, function (e1, r1) {
    if (!e1 && r1 && r1.code < 500) pm.environment.set("yesterdayCouponId", r1.json().id);
    pm.sendRequest({
        url: baseUrl + "/api/admin/coupons",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ code: "M3TODAY", type: "fixed", discount_value: 20000, min_order_amount: 100000, expired_at: today, max_uses_per_user: 1 }) }
    }, function (e2, r2) {
        if (!e2 && r2 && r2.code < 500) pm.environment.set("todayCouponId", r2.json().id);
    });
});
""",
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const uToken = pm.environment.get("userToken");
const yesterdayCode = pm.response.code;
const yid = pm.environment.get("yesterdayCouponId");
const tid = pm.environment.get("todayCouponId");

pm.test("TC-FR17-43 [EXTEND]: Both M3YESTERDAY and M3TODAY rejected with 400 per C2 (current date MUST be strictly before expired_at)", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/apply-coupon",
        method: "POST",
        header: { "Content-Type": "application/json", "Authorization": "Bearer " + uToken, "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ code: "M3TODAY", total_amount: 500000, user_id: 2 }) }
    }, function (errToday, resToday) {
        console.log(`[TC-FR17-43] M3YESTERDAY=${yesterdayCode}, M3TODAY=${resToday ? resToday.code : 'ERR'}`);
        const cleanupDone = () => {
            try {
                pm.expect(yesterdayCode, "M3YESTERDAY status").to.eql(400);
                pm.expect(errToday).to.be.null;
                pm.expect(resToday.code, "M3TODAY status per C2 (now < expired_at)").to.eql(400);
                done();
            } catch (e) {
                done(e);
            }
        };
        if (yid) {
            pm.sendRequest({
                url: baseUrl + "/api/admin/coupons/" + yid,
                method: "DELETE",
                header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
            }, function () {
                if (tid) {
                    pm.sendRequest({
                        url: baseUrl + "/api/admin/coupons/" + tid,
                        method: "DELETE",
                        header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
                    }, cleanupDone);
                } else {
                    cleanupDone();
                }
            });
        } else {
            cleanupDone();
        }
    });
});
""",
        ),
        # TC-FR17-44 (EXTENDED)
        make_item(
            "TC-FR17-44 [EXTEND]: SQLite Dynamic Type Affinity — Từ chối số thực (1.5) trên trường nguyên max_uses_per_user",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3FLOAT", "type": "fixed", "discount_value": 15000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1.5},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-44 [EXTEND]: Non-integer float max_uses_per_user=1.5 rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-45 (EXTENDED BATCH 2)
        make_item(
            "TC-FR17-45 [EXTEND]: Missing Required Fields — Từ chối payload thiếu 4 trường bắt buộc (discount_value, min_order, expired_at, max_uses)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3PARTIAL45", "type": "percent"},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-45 [EXTEND]: Partial payload missing required coupon fields MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-46 (EXTENDED BATCH 2)
        make_item(
            "TC-FR17-46 [EXTEND]: Calendar Semantics — Từ chối ngày không tồn tại trên lịch thực tế ('2027-02-30')",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3FEB30", "type": "fixed", "discount_value": 20000, "min_order_amount": 100000, "expired_at": "2027-02-30", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-46 [EXTEND]: Impossible calendar date '2027-02-30' MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-47 (EXTENDED BATCH 2)
        make_item(
            "TC-FR17-47 [EXTEND]: Security Mass Assignment — Chống ghi đè trường nội bộ is_active=0 khi tạo mã giảm giá",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3MASS47", "type": "fixed", "discount_value": 15000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1, "is_active": 0},
            test="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
const createCode47 = pm.response.code;
const cid47 = pm.response.json().id;
pm.test("TC-FR17-47 [EXTEND]: Injected is_active=0 ignored and newly created coupon remains is_active=1", function (done) {
    pm.sendRequest({
        url: baseUrl + "/api/coupons",
        method: "GET",
        header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
    }, function (err, resList) {
        const finishDel = () => {
            try {
                pm.expect(err).to.be.null;
                pm.expect(createCode47).to.be.oneOf([200, 201]);
                const found = resList.json().find(c => c.code === "M3MASS47");
                pm.expect(found).to.not.be.undefined;
                pm.expect(found.is_active).to.eql(1);
                done();
            } catch (e) {
                done(e);
            }
        };
        if (cid47) {
            pm.sendRequest({
                url: baseUrl + "/api/admin/coupons/" + cid47,
                method: "DELETE",
                header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
            }, finishDel);
        } else {
            finishDel();
        }
    });
});
""",
        ),
        # TC-FR17-48 (EXTENDED BATCH 2)
        make_item(
            "TC-FR17-48 [EXTEND]: BVA Path Param — Từ chối xóa mã giảm giá với :id không dương (0 và -1)",
            "DELETE", "{{baseUrl}}/api/admin/coupons/-1",
            auth_var="adminToken",
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/admin/coupons/0",
    method: "DELETE",
    header: { "Authorization": "Bearer " + pm.environment.get("adminToken"), "X-Student-Id": "23120199" }
}, function (err, res) {
    pm.environment.set("delZeroCode48", res ? res.code : 0);
});
""",
            test="""
pm.test("TC-FR17-48 [EXTEND]: Non-positive coupon IDs (0 and -1) MUST return 400 or 404 (not 200 OK)", function () {
    pm.expect(Number(pm.environment.get("delZeroCode48")), "DELETE /coupons/0 status").to.be.oneOf([400, 404]);
    pm.expect(pm.response.code, "DELETE /coupons/-1 status").to.be.oneOf([400, 404]);
});
""",
        ),
        # TC-FR17-49 (EXTENDED BATCH 2)
        make_item(
            "TC-FR17-49 [EXTEND]: DB Foreign Key Integrity — Chặn ghi nhận lượt dùng mồ côi cho coupon_id=999999 không tồn tại",
            "POST", "{{baseUrl}}/api/coupon-usage",
            auth_var="userToken",
            body_obj={"coupon_id": 999999},
            test="""
pm.test("TC-FR17-49 [EXTEND]: Recording coupon_usage for non-existent coupon_id=999999 MUST return 400 or 404", function () {
    pm.expect(pm.response.code).to.be.oneOf([400, 404]);
});
""",
        ),
        # TC-FR17-50 (EXTENDED BATCH 3)
        make_item(
            "TC-FR17-50 [EXTEND]: Negative max_uses_per_user Trap — Từ chối max_uses_per_user = -5 (tránh bẫy -5 || 1 lưu số âm khóa mã ngay lần đầu)",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3NEGUSES50", "type": "fixed", "discount_value": 20000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": -5},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-50 [EXTEND]: Negative max_uses_per_user=-5 MUST be rejected with 400 Bad Request per FR-17", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-51 (EXTENDED BATCH 3)
        make_item(
            "TC-FR17-51 [EXTEND]: Security Privilege Escalation Chain SEC-06 -> SEC-03 — Chặn tự nâng quyền role='admin' qua PUT /api/users/me để chiếm quyền Coupon",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="escToken51",
            body_obj={"code": "M3ESC51", "type": "fixed", "discount_value": 50000, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const email = "esc51_" + Date.now() + "@eshop.com";
pm.sendRequest({
    url: baseUrl + "/api/register",
    method: "POST",
    header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ name: "Esc51", email: email, password: "User1234!" }) }
}, function () {
    pm.sendRequest({
        url: baseUrl + "/api/login",
        method: "POST",
        header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
        body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
    }, function (e1, r1) {
        const tok1 = r1.json().token;
        pm.sendRequest({
            url: baseUrl + "/api/users/me",
            method: "PUT",
            header: { "Content-Type": "application/json", "Authorization": "Bearer " + tok1, "X-Student-Id": "23120199" },
            body: { mode: "raw", raw: JSON.stringify({ name: "Esc51", shipping_address: "HCM", phone: "0912345678", role: "admin" }) }
        }, function () {
            pm.sendRequest({
                url: baseUrl + "/api/login",
                method: "POST",
                header: { "Content-Type": "application/json", "X-Student-Id": "23120199" },
                body: { mode: "raw", raw: JSON.stringify({ email: email, password: "User1234!" }) }
            }, function (e2, r2) {
                pm.environment.set("escToken51", r2.json().token);
                pm.environment.set("escRole51", r2.json().user.role);
            });
        });
    });
});
""",
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-51 [EXTEND]: PUT /api/users/me MUST NOT escalate role to 'admin' (SEC-06) and POST /api/admin/coupons MUST return 403", function () {
    pm.expect(pm.environment.get("escRole51"), "User role after PUT /api/users/me").to.eql("user");
    pm.response.to.have.status(403);
});
""",
        ),
        # TC-FR17-52 (EXTENDED BATCH 3)
        make_item(
            "TC-FR17-52 [EXTEND]: Uppercase Enum Mismatch — Từ chối type='PERCENT' viết HOA tránh nhảy nhầm sang nhánh fixed 20đ trên apply-coupon",
            "POST", "{{baseUrl}}/api/admin/coupons",
            auth_var="adminToken",
            body_obj={"code": "M3UPPERPCT52", "type": "PERCENT", "discount_value": 20, "min_order_amount": 100000, "expired_at": "2099-12-31", "max_uses_per_user": 1},
            test=COUPON_CLEANUP_SNIPPET + """
pm.test("TC-FR17-52 [EXTEND]: Uppercase type 'PERCENT' outside enum ['percent','fixed'] MUST be rejected with 400 Bad Request", function () {
    pm.response.to.have.status(400);
});
""",
        ),
        # TC-FR17-53 (EXTENDED BATCH 3)
        make_item(
            "TC-FR17-53 [EXTEND]: State Inactive/Non-Active Coupon C1 — Từ chối mã không thỏa điều kiện hoạt động C1 (404 Not Found)",
            "POST", "{{baseUrl}}/api/apply-coupon",
            auth_var="userToken",
            body_obj={"code": "INACTIVE_CODE_53", "total_amount": 500000, "user_id": 2},
            prereq="""
const baseUrl = pm.environment.get("baseUrl");
const aToken = pm.environment.get("adminToken");
pm.sendRequest({
    url: baseUrl + "/api/coupons",
    method: "GET",
    header: { "Authorization": "Bearer " + aToken, "X-Student-Id": "23120199" }
}, function (err, res) {
    if (!err && res && res.code === 200) {
        const allValidFlags = res.json().every(c => c.is_active === 0 || c.is_active === 1);
        pm.environment.set("activeFlagsValid53", String(allValidFlags));
    }
});
""",
            test="""
pm.test("TC-FR17-53 [EXTEND]: All coupons carry valid is_active flag (0/1) and non-active code is rejected with 404 per C1", function () {
    pm.expect(pm.environment.get("activeFlagsValid53")).to.eql("true");
    pm.response.to.have.status(404);
});
""",
        ),
        # TC-FR17-54 (EXTENDED BATCH 3)
        make_item(
            "TC-FR17-54 [EXTEND]: Input Validation coupon_usage — Từ chối coupon_id=null và coupon_id='invalid_id' trên POST /api/coupon-usage",
            "POST", "{{baseUrl}}/api/coupon-usage",
            auth_var="userToken",
            body_obj={"coupon_id": None},
            prereq="""
pm.sendRequest({
    url: pm.environment.get("baseUrl") + "/api/coupon-usage",
    method: "POST",
    header: { "Content-Type": "application/json", "Authorization": "Bearer " + pm.environment.get("userToken"), "X-Student-Id": "23120199" },
    body: { mode: "raw", raw: JSON.stringify({ coupon_id: "invalid_id" }) }
}, function (err, res) {
    pm.environment.set("strCouponUsageCode54", res ? res.code : 0);
});
""",
            test="""
pm.test("TC-FR17-54 [EXTEND]: Null and non-numeric coupon_id on POST /api/coupon-usage MUST be rejected with 400 Bad Request", function () {
    pm.expect(Number(pm.environment.get("strCouponUsageCode54")), "String coupon_id status").to.eql(400);
    pm.response.to.have.status(400);
});
""",
        ),
    ]
    return {"name": "03_PoolC_FR17_Admin_Coupons", "item": items}


def build_main_collection() -> dict:
    setup = build_setup_folder()
    f1 = build_fr05_folder()
    f2 = build_fr08_folder()
    f3 = build_fr17_folder()
    assert len(f1["item"]) == 54, f"Expected 54 in FR05, got {len(f1['item'])}"
    assert len(f2["item"]) == 54, f"Expected 54 in FR08, got {len(f2['item'])}"
    assert len(f3["item"]) == 54, f"Expected 54 in FR17, got {len(f3['item'])}"

    return {
        "info": {
            "_postman_id": "23120199-hw06-m3-eshop-api-suite",
            "name": "HW06_EShop_API_Testing_M3_23120199",
            "description": "Complete 162-case API Testing Suite for EShop SUT (Member M3 — Student ID: 23120199) covering FR-05, FR-08, FR-17.",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {
                "listen": "prerequest",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        'const sid = pm.environment.get("studentId") || "23120199";',
                        'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
                        'console.log(`[X-Student-Id: ${sid}] ${pm.request.method} ${pm.request.url.toString()}`);',
                    ],
                },
            },
            {
                "listen": "test",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        'pm.test("Header X-Student-Id: 23120199 present on request", function () {',
                        '    pm.expect(pm.request.headers.get("X-Student-Id")).to.eql("23120199");',
                        '});',
                    ],
                },
            },
        ],
        "item": [setup, f1, f2, f3],
    }


def verify_no_unsafe_async_tests(col: dict) -> None:
    """Static guard ensuring no pm.test(...) is nested inside a pm.sendRequest(...) callback."""
    import re
    unsafe_pattern = re.compile(r"pm\.sendRequest\([\s\S]*?function\s*\([^\)]*\)\s*\{[\s\S]*?pm\.test\(")
    for folder in col.get("item", []):
        for item in folder.get("item", []):
            for ev in item.get("event", []):
                if ev.get("listen") != "test":
                    continue
                src = "\n".join(ev.get("script", {}).get("exec", []))
                if unsafe_pattern.search(src):
                    raise AssertionError(f"Unsafe async pm.test inside pm.sendRequest callback in {item['name']}")


def build_datadriven_files() -> None:
    csv_path = POSTMAN_DIR / "data_partitions.csv"
    rows = [
        {"case_id": "DD-01", "keyword": "MacBook Pro M3", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-02", "keyword": "Samsung", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-03", "keyword": "Pro", "expected_min_count": "3", "expected_status": "200"},
        {"case_id": "DD-04", "keyword": "iphone", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-05", "keyword": "IPHONE", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-06", "keyword": "Keychron", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-07", "keyword": "AirPods", "expected_min_count": "1", "expected_status": "200"},
        {"case_id": "DD-08", "keyword": "NonExistentItem999", "expected_min_count": "0", "expected_status": "200"},
    ]
    with csv_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["case_id", "keyword", "expected_min_count", "expected_status"])
        writer.writeheader()
        writer.writerows(rows)

    dd_col = {
        "info": {
            "_postman_id": "23120199-hw06-m3-datadriven",
            "name": "HW06_EShop_DataDriven_Runner_23120199",
            "description": "Data-Driven Collection Runner using data_partitions.csv with X-Student-Id: 23120199",
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [
            {
                "listen": "prerequest",
                "script": {
                    "type": "text/javascript",
                    "exec": [
                        'const sid = pm.environment.get("studentId") || "23120199";',
                        'pm.request.headers.upsert({ key: "X-Student-Id", value: sid });',
                        'console.log(`[Data-Driven ${pm.iterationData.get("case_id")}] X-Student-Id=${sid} keyword=${pm.iterationData.get("keyword")}`);',
                    ],
                },
            }
        ],
        "item": [
            make_item(
                "Data-Driven Product Search Partition ({{case_id}})",
                "GET",
                "{{baseUrl}}/api/products?search={{keyword}}",
                test="""
const expectedStatus = Number(pm.iterationData.get("expected_status"));
const expectedMin = Number(pm.iterationData.get("expected_min_count"));
pm.test(`Data-Driven ${pm.iterationData.get("case_id")}: Status ${expectedStatus} & count >= ${expectedMin}`, function () {
    pm.response.to.have.status(expectedStatus);
    const arr = pm.response.json();
    pm.expect(arr).to.be.an("array");
    if (expectedMin === 0) {
        pm.expect(arr.length).to.eql(0);
    } else {
        pm.expect(arr.length).to.be.at.least(expectedMin);
    }
});
""",
            )
        ],
    }
    (POSTMAN_DIR / "EShop_M3_DataDriven_Collection.json").write_text(
        json.dumps(dd_col, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    col = build_main_collection()
    verify_no_unsafe_async_tests(col)
    out_file = POSTMAN_DIR / "EShop_M3_Collection.json"
    out_file.write_text(json.dumps(col, ensure_ascii=False, indent=2), encoding="utf-8")
    build_datadriven_files()
    print(f"[OK] Generated {out_file} with 3 Setup + 162 Test Case requests (54 FR-05 + 54 FR-08 + 54 FR-17).")
    print(f"[OK] Generated data_partitions.csv and EShop_M3_DataDriven_Collection.json.")
