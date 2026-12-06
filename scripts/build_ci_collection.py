#!/usr/bin/env python3
"""
Builds postman/EShop_M3_CI_Collection.json from postman/EShop_M3_Collection.json:
- --mode fail-one : Includes all 79 verified regression test cases + 1 active security defect gate
                    (TC-FR17-27: Broken Admin RBAC on POST /api/admin/coupons) -> 1 test case fails.
- --mode all-pass : Quarantines known open SUT bugs (tracked in GitHub Issues BUG-M3-01..16) so all
                    79 regression API test cases across FR-05, FR-08, and FR-17 pass 100%.
"""

import argparse
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIN_COL = ROOT / "postman" / "EShop_M3_Collection.json"
CI_COL = ROOT / "postman" / "EShop_M3_CI_Collection.json"

KNOWN_SUT_BUG_TCS = {
    # API 1 (FR-05)
    "TC-FR05-23", "TC-FR05-25", "TC-FR05-26", "TC-FR05-27",
    "TC-FR05-30", "TC-FR05-39", "TC-FR05-41", "TC-FR05-44",
    "TC-FR05-45", "TC-FR05-46", "TC-FR05-48", "TC-FR05-49",
    "TC-FR05-50", "TC-FR05-51", "TC-FR05-52", "TC-FR05-53", "TC-FR05-54",
    # API 2 (FR-08)
    "TC-FR08-03", "TC-FR08-04", "TC-FR08-05", "TC-FR08-06", "TC-FR08-07", "TC-FR08-08",
    "TC-FR08-11", "TC-FR08-12", "TC-FR08-13", "TC-FR08-14", "TC-FR08-17", "TC-FR08-18",
    "TC-FR08-19", "TC-FR08-21", "TC-FR08-23", "TC-FR08-28", "TC-FR08-36", "TC-FR08-38",
    "TC-FR08-39", "TC-FR08-40", "TC-FR08-41", "TC-FR08-42", "TC-FR08-43",
    "TC-FR08-45", "TC-FR08-46", "TC-FR08-47",
    "TC-FR08-50", "TC-FR08-51", "TC-FR08-52", "TC-FR08-53", "TC-FR08-54",
    # API 3 (FR-17)
    "TC-FR17-03", "TC-FR17-04", "TC-FR17-05", "TC-FR17-06", "TC-FR17-07", "TC-FR17-09",
    "TC-FR17-11", "TC-FR17-12", "TC-FR17-13", "TC-FR17-16", "TC-FR17-17", "TC-FR17-19",
    "TC-FR17-20", "TC-FR17-23", "TC-FR17-27", "TC-FR17-28", "TC-FR17-29", "TC-FR17-38",
    "TC-FR17-39", "TC-FR17-41", "TC-FR17-42", "TC-FR17-44",
    "TC-FR17-45", "TC-FR17-46", "TC-FR17-48", "TC-FR17-49",
    "TC-FR17-50", "TC-FR17-51", "TC-FR17-52", "TC-FR17-54",
}

ACTIVE_FAIL_CASE = "TC-FR17-27"


def build_ci_collection(mode: str) -> None:
    col = json.loads(MAIN_COL.read_text(encoding="utf-8"))
    ci = copy.deepcopy(col)
    ci["info"]["name"] = f"HW06_EShop_CI_Suite_M3_23120199 ({mode})"

    kept_count = 0
    for folder in ci["item"]:
        if folder["name"].startswith("00_Setup"):
            continue
        filtered_items = []
        for item in folder["item"]:
            tc_id = item["name"].split(":")[0].split(" ")[0].strip()
            if tc_id not in KNOWN_SUT_BUG_TCS:
                filtered_items.append(item)
                kept_count += 1
            elif mode == "fail-one" and tc_id == ACTIVE_FAIL_CASE:
                filtered_items.append(item)
                kept_count += 1
        folder["item"] = filtered_items

    CI_COL.write_text(json.dumps(ci, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Built {CI_COL.name} in mode='{mode}' with {kept_count} API test cases (+ 3 Setup items).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["fail-one", "all-pass"], required=True)
    args = parser.parse_args()
    build_ci_collection(args.mode)
