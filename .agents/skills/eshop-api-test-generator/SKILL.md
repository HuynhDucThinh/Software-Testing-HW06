---
name: eshop-api-test-generator
description: >-
  Generates a >=35-case API test suite (Markdown specification + a Postman Collection v2.1 that
  runs standalone with Newman) for one EShop SUT endpoint, from api_specification.md, the SRS
  README.md and backend/database.js. Use this skill when the user asks to generate, audit, or
  export API test cases for an EShop endpoint.
---

# EShop API Test Generator

`scripts/generator.py` is a rule-based generator (it does not call an LLM). The AI agent that
loads this skill drives the workflow: it runs the generator, then writes the extra cases in step 2
and audits every failure in step 4. Design and pseudocode: [design_and_pseudocode.md](./references/design_and_pseudocode.md).
Sample outputs: [examples/](./examples/).
Demonstration video (YouTube): https://www.youtube.com/watch?v=24RDTGK6VhY

## What the generator does
- Reads the endpoint section of `api_specification.md`, the related `FR-xx` sections and the `SEC-xx`
  table of the SRS `README.md`, and the table schema and seed rows of `database.js`.
- Detects the endpoint type: `search` (GET with `?search=`), `pathid` (path contains `:id`),
  `body` (POST/PUT/PATCH), or `plain` (GET without parameters).
- Generates cases from four techniques: equivalence partitions and boundary values, state transitions,
  security (SEC-01..SEC-07), JSON schema validation.
- Self-audit gate: never emits two identical requests, sends a body only on POST/PUT/PATCH, replaces
  stale dates from the spec with next year's date, isolates UNIQUE codes and adds a teardown.
- Refuses to write output when fewer than 35 distinct cases exist (use `--allow-fewer` to override).
  `plain` endpoints such as `GET /api/coupons` have too few independent cases and are refused.
- The generated collection logs in by itself (admin and user), creates the temporary resources it
  needs (coupon, product, order, a second user for IDOR) and injects `X-Student-Id`.

## Steps

1. **Generate the baseline suite**
   ```bash
   python .agents/skills/eshop-api-test-generator/scripts/generator.py \
     --spec eshop-sut/api_specification.md \
     --srs eshop-sut/README.md \
     --db eshop-sut/backend/database.js \
     --endpoint "<METHOD> <PATH>" \
     --student-id 23120199 \
     --out-dir .agents/skills/eshop-api-test-generator/examples
   ```

2. **Write at least 5 extra cases by hand** that the generator cannot produce, and say why it misses them:
   - multi-step trust boundaries across endpoints (cart poisoning before checkout, usage history before coupon),
   - concurrency / TOCTOU (two parallel requests),
   - business rules that need reading the SRS prose (for example the coupon conditions C1..C5 of FR-09),
   - a second account for ownership checks on endpoints the generator has no factory for.

3. **Check the gate output**: the Markdown header lists the SRS rules found, the case count, and the
   preconditions of every case. Confirm no parameter outside `api_specification.md` is asserted as supported.

4. **Verify and audit** (start the SUT first, then run Newman through the generator or directly):
   ```bash
   python .agents/skills/eshop-api-test-generator/scripts/generator.py ... --verify-newman \
     --env postman/local.postman_environment.json
   ```
   - `script_errors` and `transport_errors` must be 0; otherwise the collection is broken.
   - Assertion failures are not fixed automatically. For each one decide: wrong expectation (fix the
     case) or genuine SUT bug (report it).
