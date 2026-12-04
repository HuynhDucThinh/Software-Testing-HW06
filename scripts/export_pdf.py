#!/usr/bin/env python3
"""
Converts Markdown deliverables (Main_Report.md & AI_Critique_and_Audit_Report.md)
into clean, print-ready A4 PDF files with full Vietnamese UTF-8 typography using
Python's markdown/HTML renderer and Microsoft Edge / Google Chrome headless on Windows.
"""

from __future__ import annotations

import html
import re
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = ROOT / "reports"

BROWSER_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser() -> str:
    for p in BROWSER_CANDIDATES:
        if Path(p).exists():
            return p
    raise FileNotFoundError("Could not find Microsoft Edge or Google Chrome for headless PDF printing.")


def inline_md(text: str) -> str:
    # Escape HTML except explicit <br>
    text = text.replace("<br>", "___BR___").replace("<br/>", "___BR___")
    text = html.escape(text)
    text = text.replace("___BR___", "<br/>")
    # Math symbols cleanup for crisp HTML rendering
    text = text.replace(r"$\rightarrow$", "→").replace(r"$\leftrightarrow$", "↔").replace(r"$\ge$", "≥").replace(r"$\le$", "≤").replace(r"$\times$", "×")
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    text = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<div class="img-box"><img src="\2" alt="\1"/><div class="caption">\1</div></div>', text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)
    return text


def md_to_html_body(md_text: str) -> str:
    lines = md_text.splitlines()
    out: list[str] = []
    in_code = False
    code_buf: list[str] = []
    in_table = False
    table_rows: list[list[str]] = []
    in_ul = False
    in_ol = False
    in_quote = False
    quote_buf: list[str] = []

    def close_lists() -> None:
        nonlocal in_ul, in_ol
        if in_ul:
            out.append("</ul>")
            in_ul = False
        if in_ol:
            out.append("</ol>")
            in_ol = False

    def close_quote() -> None:
        nonlocal in_quote, quote_buf
        if in_quote:
            out.append("<blockquote>" + "<br/>".join(inline_md(q) for q in quote_buf) + "</blockquote>")
            in_quote = False
            quote_buf = []

    def close_table() -> None:
        nonlocal in_table, table_rows
        if not in_table:
            return
        out.append("<table>")
        for r_idx, row in enumerate(table_rows):
            if r_idx == 0:
                out.append("<thead><tr>" + "".join(f"<th>{inline_md(c)}</th>" for c in row) + "</tr></thead><tbody>")
            else:
                out.append("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in row) + "</tr>")
        out.append("</tbody></table>")
        in_table = False
        table_rows = []

    for raw in lines:
        s = raw.rstrip()
        if s.strip().startswith("```"):
            close_lists()
            close_quote()
            close_table()
            if not in_code:
                in_code = True
                code_buf = []
            else:
                out.append("<pre><code>" + html.escape("\n".join(code_buf)) + "</code></pre>")
                in_code = False
            continue

        if in_code:
            code_buf.append(raw)
            continue

        # Table row
        if s.strip().startswith("|") and s.strip().endswith("|"):
            close_lists()
            close_quote()
            # Unescape \| temporarily so split works cleanly
            placeholder = s.strip()[1:-1].replace(r"\|", "___PIPE___")
            cols = [c.strip().replace("___PIPE___", "|") for c in placeholder.split("|")]
            if all(re.match(r"^:?-{2,}:?$", c) or c == "" for c in cols):
                continue
            in_table = True
            table_rows.append(cols)
            continue
        else:
            close_table()

        if s.strip().startswith(">"):
            close_lists()
            in_quote = True
            quote_buf.append(s.strip().lstrip(">").strip())
            continue
        else:
            close_quote()

        if not s.strip():
            close_lists()
            continue

        if re.match(r"^-{3,}$", s.strip()):
            close_lists()
            out.append("<hr/>")
            continue

        m_h = re.match(r"^(#{1,4})\s+(.*)$", s.strip())
        if m_h:
            close_lists()
            lvl = len(m_h.group(1))
            out.append(f"<h{lvl}>{inline_md(m_h.group(2))}</h{lvl}>")
            continue

        m_ul = re.match(r"^\s*[-*]\s+(.*)$", s)
        if m_ul:
            if in_ol:
                out.append("</ol>")
                in_ol = False
            if not in_ul:
                out.append("<ul>")
                in_ul = True
            out.append(f"<li>{inline_md(m_ul.group(1))}</li>")
            continue

        m_ol = re.match(r"^\s*\d+\.\s+(.*)$", s)
        if m_ol:
            if in_ul:
                out.append("</ul>")
                in_ul = False
            if not in_ol:
                out.append("<ol>")
                in_ol = True
            out.append(f"<li>{inline_md(m_ol.group(1))}</li>")
            continue

        close_lists()
        out.append(f"<p>{inline_md(s.strip())}</p>")

    close_lists()
    close_quote()
    close_table()
    return "\n".join(out)


CSS = """
@page { size: A4; margin: 16mm 14mm 16mm 14mm; }
body {
    font-family: "Segoe UI", Roboto, Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.5;
    color: #1f2328;
    margin: 0;
}
h1 { font-size: 16.5pt; color: #0f3d68; border-bottom: 2px solid #0f3d68; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 13pt; color: #164b7d; border-bottom: 1px solid #d0d7de; padding-bottom: 4px; margin-top: 18px; }
h3 { font-size: 11.2pt; color: #1f2328; margin-top: 14px; }
p, li { text-align: justify; }
code {
    font-family: Consolas, "Courier New", monospace;
    font-size: 9pt;
    background: #f3f5f8;
    padding: 1px 4px;
    border-radius: 3px;
}
pre {
    background: #f6f8fa;
    border: 1px solid #d0d7de;
    border-radius: 5px;
    padding: 8px 10px;
    overflow-x: auto;
    white-space: pre-wrap;
    word-break: break-word;
    font-size: 8.6pt;
}
pre code { background: none; padding: 0; }
blockquote {
    margin: 10px 0;
    padding: 8px 12px;
    border-left: 4px solid #1f6feb;
    background: #f0f6ff;
    color: #1f2328;
}
table {
    width: 100%;
    border-collapse: collapse;
    margin: 10px 0 14px 0;
    font-size: 8.8pt;
    table-layout: auto;
}
th, td {
    border: 1px solid #c8d1d9;
    padding: 5px 7px;
    vertical-align: top;
    word-break: break-word;
}
th { background: #164b7d; color: #ffffff; font-weight: 600; text-align: left; }
tr:nth-child(even) td { background: #f8fafc; }
hr { border: none; border-top: 1px solid #d8dee4; margin: 14px 0; }
.img-box { text-align: center; margin: 10px 0; page-break-inside: avoid; }
.img-box img { max-width: 95%; max-height: 420px; border: 1px solid #d0d7de; border-radius: 4px; }
.caption { font-size: 8.5pt; color: #57606a; margin-top: 4px; }
a { color: #0969da; text-decoration: none; }
"""


def render_pdf(md_path: Path, pdf_path: Path, browser_exe: str) -> None:
    md_text = md_path.read_text(encoding="utf-8")
    body = md_to_html_body(md_text)
    base_uri = md_path.parent.resolve().as_uri() + "/"
    full_html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8"/>
<base href="{base_uri}"/>
<title>{html.escape(md_path.stem)}</title>
<style>{CSS}</style>
</head>
<body>
{body}
</body>
</html>"""

    with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
        tf.write(full_html)
        temp_html = Path(tf.name)

    try:
        cmd = [
            browser_exe,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path.resolve()}",
            temp_html.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
        assert pdf_path.exists() and pdf_path.stat().st_size > 5000, f"PDF {pdf_path} missing or empty!"
        print(f"[OK] Exported PDF: {pdf_path} ({pdf_path.stat().st_size:,} bytes)")
    finally:
        temp_html.unlink(missing_ok=True)


def main() -> None:
    browser = find_browser()
    targets = [
        (REPORTS_DIR / "Main_Report.md", REPORTS_DIR / "Main_Report.pdf"),
        (REPORTS_DIR / "AI_Critique_and_Audit_Report.md", REPORTS_DIR / "AI_Critique_and_Audit_Report.pdf"),
    ]
    for md_p, pdf_p in targets:
        render_pdf(md_p, pdf_p, browser)


if __name__ == "__main__":
    main()
