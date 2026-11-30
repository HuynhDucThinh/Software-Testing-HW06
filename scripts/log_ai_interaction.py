#!/usr/bin/env python3
"""
Helper utility to append a new AI interaction entry to reports/AI_Critique_and_Audit_Report.md
as encouraged by Section 9 of HW06 ("create a skill or rule that extracts/records AI interactions").
"""

import argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path

AUDIT_FILE = Path(__file__).resolve().parent.parent / "reports" / "AI_Critique_and_Audit_Report.md"


def append_interaction(number: int, title: str, tool: str, prompt: str, output_summary: str) -> None:
    tz_vn = timezone(timedelta(hours=7))
    now_str = datetime.now(tz_vn).strftime("%Y-%m-%d %H:%M:%S +07:00")
    entry = (
        f"\n---\n\n"
        f"### Interaction #{number:02d} — {title}\n"
        f"- **AI Tool:** {tool}\n"
        f"- **Date & Time:** `{now_str}`\n"
        f"- **Prompt:**\n"
        f"  ```text\n  {prompt.strip()}\n  ```\n"
        f"- **AI Output:**\n"
        f"  {output_summary.strip()}\n"
    )
    with AUDIT_FILE.open("a", encoding="utf-8") as f:
        f.write(entry)
    print(f"[OK] Appended Interaction #{number:02d} to {AUDIT_FILE}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Append an AI Audit entry.")
    parser.add_argument("--num", type=int, required=True, help="Interaction number")
    parser.add_argument("--title", type=str, required=True, help="Short interaction title")
    parser.add_argument("--tool", type=str, default="Google Antigravity (Gemini)", help="AI tool name")
    parser.add_argument("--prompt", type=str, required=True, help="User prompt text")
    parser.add_argument("--output", type=str, required=True, help="AI output or summary")
    args = parser.parse_args()
    append_interaction(args.num, args.title, args.tool, args.prompt, args.output)
