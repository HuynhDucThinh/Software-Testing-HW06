---
name: eshop-api-test-generator
description: Automatically generates a verified >=35-case API test suite (Markdown specification + executable Postman Collection v2.1 with X-Student-Id) for any EShop SUT endpoint by combining Spec/SRS/DB ground-truth parsing, 4-pillar test synthesis (EP/BVA, State Transitions, Security SEC-01..07, JSON Schema), and an Anti-Hallucination Self-Audit Gate.
---

# EShop AI-Driven API Test Generator Skill (`G9.5 — Create`)

## When to Use This Skill
Activate this skill whenever you need to generate a complete, audited API test suite ($\ge 35$ test cases) and an executable Postman Collection for any backend endpoint in the **EShop System Under Test (`eshop-sut`)**.

---

## Disciplined 4-Step Execution Workflow

### Step 1 — Run the Ground-Truth Spec Parser & Baseline Generator
Execute `agent-skill/generator.py` against the target endpoint to extract exact parameters from `api_specification.md`, business/security rules (`FR-01..20`, `SEC-01..07`) from `README.md`, and real SQLite column/seed data from `backend/database.js`:

```bash
python agent-skill/generator.py \
  --spec eshop-sut/api_specification.md \
  --srs eshop-sut/README.md \
  --db eshop-sut/backend/database.js \
  --endpoint "<METHOD> <PATH>" \
  --student-id <STUDENT_ID> \
  --out-dir agent-skill/sample_output
```

### Step 2 — Guiding the LLM for Endpoint-Specific Adversarial Extensions
After `generator.py` produces the verified baseline ($\ge 36$ cases covering Single-Fault EP/BVA, State Lifecycle, RBAC/SQLi/XSS Security, and Draft-07 JSON Schema), guide the AI Assistant to synthesize **$\ge 5$ Cross-Endpoint Adversarial Extensions** focusing on:
1. **Indirect Multi-Step Trust Boundaries** (e.g., poisoning upstream cart/usage state before calling the target endpoint).
2. **Concurrency / TOCTOU Race Conditions** (firing parallel state-mutating requests).
3. **SQLite Engine Specifics** (`Dynamic Type Affinity` floats on `INTEGER` columns, `ASCII-only LIKE` on UTF-8 Vietnamese uppercase, unescaped `%` / `_` wildcards).
4. **Multi-Tenant / Cross-User IDOR Isolation** (User B accessing or mutating resources created by User A).

### Step 3 — Human-in-the-Loop Audit Checklist
Before finalizing the generated Markdown and Postman Collection, verify:
- [ ] Zero parameters outside `api_specification.md` are asserted as supported filters/inputs.
- [ ] All date literals in positive test cases are anchored after `CURRENT_DATE`.
- [ ] Every mutation on `UNIQUE` tables (`coupons.code`, etc.) includes an automatic `DELETE` teardown request.
- [ ] Collection-level Pre-request Script injects `X-Student-Id: <STUDENT_ID>` on every request.

### Step 4 — Execute Live Verification via Newman
Run the generated Postman Collection against `http://localhost:3000`:
```bash
newman run agent-skill/sample_output/Generated_<ENDPOINT>_Collection.json \
  -e postman/local.postman_environment.json \
  -r cli,htmlextra
```
Confirm `testScripts.failed === 0` so every reported failure corresponds strictly to a genuine SUT defect.
