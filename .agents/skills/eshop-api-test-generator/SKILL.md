---
name: eshop-api-test-generator
description: >-
  Automatically generates a verified >=35-case API test suite (Markdown
  specification + executable Postman Collection v2.1 pre-wired with X-Student-Id)
  for any EShop SUT endpoint. Use this skill when the user asks to generate,
  audit, or export API test cases from EShop's api_specification.md and SRS.
---

# EShop AI-Driven API Test Generator

Follow this 4-step workflow to generate and verify a complete API test suite ($\ge 35$ test cases) for an EShop SUT endpoint. For architectural details, self-drawn diagram reference, and formal pseudocode, see [design_and_pseudocode.md](./references/design_and_pseudocode.md). Sample generated suites are located in [examples/](./examples/).

## Steps

1. **Generate the Verified Baseline Suite ($\ge 36$ Cases):**
   Run [generator.py](./scripts/generator.py) against the target endpoint to parse `api_specification.md`, `README.md` (`FR-01..20`, `SEC-01..07`), and `backend/database.js` seed data, apply the 4 testing pillars (`EP/BVA`, `State Transitions`, `Security`, `JSON Schema`), and pass the `Self-Audit Gate`:
   ```bash
   python .agents/skills/eshop-api-test-generator/scripts/generator.py \
     --spec eshop-sut/api_specification.md \
     --srs eshop-sut/README.md \
     --db eshop-sut/backend/database.js \
     --endpoint "<METHOD> <PATH>" \
     --student-id 23120199 \
     --out-dir .agents/skills/eshop-api-test-generator/examples
   ```

2. **Synthesize $\ge 5$ Cross-Endpoint Adversarial Extensions:**
   Extend the generated baseline with at least 5 multi-step or engine-specific cases covering:
   - Indirect multi-step trust boundaries (e.g., upstream cart/usage poisoning).
   - Concurrency / `TOCTOU` parallel requests.
   - `SQLite` specifics (`Dynamic Type Affinity` floats on `INTEGER`, `ASCII-only LIKE` on Vietnamese uppercase, unescaped `%` / `_` wildcards).
   - Multi-user `IDOR` isolation across two distinct accounts.

3. **Verify Self-Audit Gate Invariants:**
   - Confirm no unlisted parameters from outside `api_specification.md` are asserted as supported filters.
   - Confirm all positive-case date literals are strictly after the current system date.
   - Confirm every mutation on `UNIQUE` tables (`coupons.code`) includes a `DELETE` teardown request.
   - Confirm the Collection Pre-request Script injects `X-Student-Id`.

4. **Validate Execution with Newman:**
   Run the generated Postman Collection against `http://localhost:3000` and verify `testScripts.failed === 0`:
   ```bash
   newman run .agents/skills/eshop-api-test-generator/examples/Generated_<ENDPOINT_SLUG>_Collection.json \
     -e postman/local.postman_environment.json \
     -r "cli,htmlextra"
   ```
