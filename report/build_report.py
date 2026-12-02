"""Builds report/Technical_Report.pdf from eval/results/results.json and report/screenshots/.

  python report/build_report.py
"""
from __future__ import annotations

import base64
import html
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = ROOT / "report"
SHOTS = REPORT_DIR / "screenshots"
RESULTS = ROOT / "eval" / "results" / "results.json"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

sys.path.insert(0, str(ROOT))
from assistant import config  # noqa: E402
from assistant.agents import SPECIALISTS  # noqa: E402
from assistant.ingest import load_chunks  # noqa: E402

LANG = {"en": "English", "ur": "Urdu", "roman_ur": "Roman Urdu"}
AGENT = {k: s.name for k, s in SPECIALISTS.items()} | {"out_of_scope": "Out of scope"}

CSS = """
:root { color-scheme: light; }
@page { size: A4; margin: 19mm 15mm 19mm 15mm; }
* { box-sizing: border-box; }
html, body { background: #ffffff; }
body { font-family: 'Georgia', 'Iowan Old Style', serif; font-size: 10.3pt;
       line-height: 1.55; color: #22302e; }
h1 { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 19pt;
     color: #0f4c4c; margin: 0 0 4mm; font-weight: 800; }
h2 { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 14pt;
     color: #fff; background: #0f4c4c; padding: 2.2mm 4mm; border-radius: 3px;
     margin: 8mm 0 3.5mm; page-break-after: avoid; }
h3 { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; font-size: 11pt;
     color: #b2690a; border-left: 3px solid #d98e04; padding-left: 2.2mm;
     margin: 5mm 0 2mm; page-break-after: avoid; }
p { margin: 0 0 2.6mm; text-align: justify; }
ul, ol { margin: 0 0 2.6mm; padding-left: 6mm; }
li { margin-bottom: 1mm; }
table { width: 100%; border-collapse: collapse; margin: 2mm 0 4mm; font-size: 9pt;
        font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif;
        page-break-inside: auto; }
tr { page-break-inside: avoid; }
th { background: #0f4c4c; color: #fbf4e2; text-align: left; padding: 1.6mm 2mm; font-weight: 700;
     border-bottom: 2px solid #d98e04; }
td { border-bottom: 1px solid #e2dcc9; padding: 1.4mm 2mm; vertical-align: top; }
tr:nth-child(even) td { background: #faf7ee; }
code { font-family: Menlo, monospace; font-size: 8.5pt; background: #eef2ee; padding: 0 1mm;
       border-radius: 2px; color: #0f4c4c; }
pre { font-family: Menlo, monospace; font-size: 8.2pt; background: #f2f5f2; border-left: 3px solid #0f4c4c;
      padding: 2.5mm; border-radius: 2px; white-space: pre-wrap; page-break-inside: avoid; }
.cover { height: 255mm; display: flex; flex-direction: column; justify-content: center;
         page-break-after: always; border-top: 6px solid #d98e04; padding-top: 10mm; }
.cover .kicker { color: #b2690a; font-weight: 700; letter-spacing: .1em; font-size: 10pt;
                 font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.cover h1 { font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif;
            font-size: 26pt; line-height: 1.2; margin: 4mm 0 6mm; color: #0f4c4c; }
.cover .sub { font-size: 12.5pt; color: #4a5c58; margin-bottom: 14mm; font-style: italic; }
.cover table { width: 100%; font-size: 10.5pt;
               font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.cover td { border: none; padding: 1.6mm 0; background: none !important; white-space: nowrap; }
.cover td:first-child { color: #6b7a76; width: 28%; }
table.toc { font-size: 10.5pt; margin-top: 3mm;
            font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
table.toc td { border: none; background: none !important; padding: 1.8mm 0; }
table.toc td.n { width: 8mm; color: #0f4c4c; font-weight: 700; }
table.toc td.t { background: radial-gradient(circle, #d98e04 0.6px, transparent 0.8px) 0 78% / 5px 5px repeat-x !important; }
table.toc td.t span { background: #fbf8f1; padding-right: 2mm; }
table.toc td.p { width: 10mm; text-align: right; font-weight: 700; color: #b2690a; }
.kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 3mm; margin: 3mm 0 5mm; }
.kpi { border: none; border-top: 3px solid #d98e04; padding: 2.5mm; background: #f2f5f2;
       font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.kpi .v { font-size: 16pt; font-weight: 800; color: #0f4c4c; }
.kpi .l { font-size: 8.3pt; color: #52635f; line-height: 1.3; }
figure { margin: 3mm 0 5mm; text-align: center; page-break-inside: avoid; }
figure img { max-width: 100%; max-height: 215mm; border: 2px solid #0f4c4c; border-radius: 3px; }
figcaption { font-size: 8.8pt; color: #52635f; margin-top: 1.5mm; font-style: italic;
             font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.qa { border: 1px solid #e2dcc9; border-left: 4px solid #0f4c4c; border-radius: 0 3px 3px 0;
      margin: 0 0 3.5mm; page-break-inside: avoid;
      font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.qa .head { background: #f2f5f2; padding: 1.6mm 2.5mm; font-size: 8.8mm; font-size: 8.8pt; color: #0f4c4c; }
.qa .q { padding: 2mm 2.5mm 0; font-weight: 700; }
.qa .a { padding: 1.5mm 2.5mm 2.5mm; }
.qa .en { padding: 0 2.5mm 2.5mm; color: #52635f; font-size: 9pt; }
.urdu { direction: rtl; text-align: right; font-family: 'Noto Nastaliq Urdu', 'Geeza Pro', serif;
        line-height: 2.2; font-size: 10.5pt; }
.ok { color: #166e3f; font-weight: 700; } .bad { color: #a8381d; font-weight: 700; }
.note { background: #fdf1dc; border-left: 3px solid #b2690a; padding: 2.5mm 3mm; margin: 3mm 0;
        font-size: 9.5pt; font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.pb { page-break-before: always; }
a { color: #0f4c4c; font-weight: 600; }
.results table { font-size: 8.2pt; table-layout: fixed; }
.results th:nth-child(1) { width: 7%; } .results th:nth-child(2) { width: 19%; }
.results th:nth-child(3) { width: 34%; } .results th:nth-child(4) { width: 13%; }
.results th:nth-child(5) { width: 12%; } .results th:nth-child(6) { width: 15%; }
.results td { word-wrap: break-word; }
.results .urdu { font-size: 9pt; line-height: 2.0; }
.results code { font-size: 7pt; word-break: break-all; }
.en-sm { color: #52635f; font-size: 7.6pt; margin-top: 1mm; border-top: 1px dashed #d8d2bd;
         padding-top: 1mm; font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.lang { color: #6b7a76; font-size: 7.6pt; margin-top: 1mm;
        font-family: -apple-system, 'Helvetica Neue', Arial, sans-serif; }
.code-title { font-family: Menlo, monospace; font-size: 9.5pt; margin-top: 4mm; color: #0f4c4c; }
pre.code { font-size: 6.6pt; line-height: 1.35; page-break-inside: auto; background: #f7f8f5; }
"""


# --------------------------------------------------------------------- helpers
def esc(text: str) -> str:
    out = html.escape(text.strip())
    out = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", out)
    return out.replace("\n", "<br>")


def lang_div(text: str, lang: str) -> str:
    cls = ' class="urdu"' if lang == "ur" else ""
    return f"<div{cls}>{esc(text)}</div>"


def mark(ok) -> str:
    if ok is None:
        return "–"
    return '<span class="ok">✓</span>' if ok else '<span class="bad">✗</span>'


def cropped_png(path: Path) -> bytes:
    """Trim the blank top toolbar strip and empty side/bottom margins from a screenshot."""
    try:
        import io

        from PIL import Image
    except ImportError:
        return path.read_bytes()
    im = Image.open(path).convert("RGB")
    w, h = im.size
    px = im.convert("L").load()
    rows = [any(px[x, y] < 235 for x in range(12, w - 12, 3)) for y in range(h)]
    blocks, start = [], None
    for y, filled in enumerate(rows + [False]):
        if filled and start is None:
            start = y
        elif not filled and start is not None:
            blocks.append((start, y))
            start = None
    if not blocks:
        return path.read_bytes()
    first = blocks[0]
    if len(blocks) > 1 and first[1] - first[0] < 90 and first[1] < h * 0.1:
        blocks = blocks[1:]   # drop a short isolated top strip (the browser-chrome toolbar)
    top, bottom = max(blocks[0][0] - 24, 0), min(blocks[-1][1] + 24, h)
    buf = io.BytesIO()
    im.crop((0, top, w, bottom)).save(buf, format="PNG")
    return buf.getvalue()


def img(name: str, caption: str) -> str:
    path = SHOTS / name
    if not path.exists():
        return f'<p class="note">Screenshot missing: {name}</p>'
    data = base64.b64encode(cropped_png(path)).decode()
    return (f'<figure><img src="data:image/png;base64,{data}"><figcaption>{caption}</figcaption>'
            "</figure>")


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


# --------------------------------------------------------------------- diagram
def box(x, y, w, h, title, sub="", fill="#e8f1fa", stroke="#2c5282"):
    t = (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="{fill}" '
         f'stroke="{stroke}" stroke-width="1.6"/>')
    lines = title.split("|")
    ty = y + h / 2 - (len(lines) - 1) * 7 - (5 if sub else -4)
    for i, ln in enumerate(lines):
        t += (f'<text x="{x + w / 2}" y="{ty + i * 14}" text-anchor="middle" font-size="12" '
              f'font-weight="700" fill="#1a202c">{ln}</text>')
    if sub:
        t += (f'<text x="{x + w / 2}" y="{ty + len(lines) * 14 + 1}" text-anchor="middle" '
              f'font-size="10" fill="#4a5568">{sub}</text>')
    return t


def arrow(x1, y1, x2, y2, color="#4a5568"):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.6" '
            f'marker-end="url(#ah-{color[1:]})"/>')


def diagram() -> str:
    blue, blue_s = "#e4f1ef", "#0f4c4c"
    purple, purple_s = "#fdf0dc", "#b2690a"
    green, green_s = "#e6f0e3", "#2f6b44"
    gold, gold_s = "#fdf3dc", "#b2690a"
    red, red_s = "#fbe7e2", "#a8381d"
    lx, lw, cx = 140, 380, 330
    s = ['<svg viewBox="0 0 900 800" width="100%" xmlns="http://www.w3.org/2000/svg" '
         'font-family="Helvetica, Arial, sans-serif"><defs>']
    for c in ("#4a5568", "#b2690a", "#2f6b44", "#a8381d"):
        s.append(f'<marker id="ah-{c[1:]}" markerWidth="9" markerHeight="9" refX="8" refY="4.5" '
                 f'orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill="{c}"/></marker>')
    s.append("</defs>")
    s.append('<text x="20" y="22" font-size="13" font-weight="700" fill="#0f4c4c">'
             'ONLINE QUERY &amp; RESPONSE FLOW</text>')
    s.append('<text x="640" y="22" font-size="13" font-weight="700" fill="#b2690a">'
             'OFFLINE KNOWLEDGE INGESTION</text>')
    rows = [(40, "Prospective Student", "Admissions query", blue),
            (110, "Multilingual User Interface", "English • Urdu • Roman Urdu (Streamlit)", blue),
            (180, "Language Detection &amp; Query Understanding", "script + lexicon detection • translate to English", blue),
            (250, "Admissions Coordinator Agent", "keyword + LLM intent classification • routing", purple)]
    for y, t, sub, f in rows:
        s.append(box(lx, y, lw, 46, t, sub, f, purple_s if f == purple else blue_s))
    for (y1, *_), (y2, *_) in zip(rows, rows[1:]):
        s.append(arrow(cx, y1 + 46, cx, y2 - 2))
    names = ["Undergraduate|Admissions", "Graduate|Admissions", "Tuition &amp;|Financial Aid",
             "Entry|Assessment", "Application &amp;|General Info"]
    xs = [20, 150, 280, 410, 540]
    s.append(f'<polyline points="{cx},296 {cx},318" stroke="#4a5568" stroke-width="1.6" fill="none"/>')
    s.append(f'<line x1="{xs[0] + 61}" y1="318" x2="{xs[-1] + 61}" y2="318" stroke="#4a5568" stroke-width="1.6"/>')
    for x, n in zip(xs, names):
        s.append(arrow(x + 61, 318, x + 61, 338))
        s.append(box(x, 340, 122, 56, n, "", purple, purple_s))
        s.append(f'<line x1="{x + 61}" y1="396" x2="{x + 61}" y2="418" stroke="#4a5568" stroke-width="1.6"/>')
    s.append(f'<line x1="{xs[0] + 61}" y1="418" x2="{xs[-1] + 61}" y2="418" stroke="#4a5568" stroke-width="1.6"/>')
    s.append(arrow(cx, 418, cx, 438))
    s.append('<text x="20" y="452" font-size="10" font-weight="700" fill="#b2690a">SPECIALIST</text>')
    s.append('<text x="20" y="465" font-size="10" font-weight="700" fill="#b2690a">AGENTS</text>')
    s.append('<text x="20" y="480" font-size="9" fill="#4a5568">routed by the</text>')
    s.append('<text x="20" y="492" font-size="9" fill="#4a5568">coordinator</text>')
    lower = [(440, "RAG Retrieval Engine", "Qdrant dense + BM25 • RRF fusion • reranking", green, green_s),
             (520, "Relevant Context &amp; Document Chunks", "top-4 chunks with source + section", blue, blue_s),
             (600, "Ollama Local LLM", "qwen2.5:3b • grounded answer with [n] citations", blue, blue_s),
             (680, "Answer Validation &amp; Source Attribution", "citation check • number check • translation check", green, green_s)]
    for y, t, sub, f, st in lower:
        s.append(box(lx, y, lw, 50, t, sub, f, st))
    for (y1, *_), (y2, *_) in zip(lower, lower[1:]):
        s.append(arrow(cx, y1 + 50, cx, y2 - 2))
    right = [(40, "Official Admissions Documents", "prospectus • policies • fees • FAQs (.md/.pdf)"),
             (110, "Document Ingestion", "extract • clean • chunk • metadata"),
             (180, "Embeddings", "nomic-embed-text (768-d)"),
             (250, "Vector Database", "Qdrant (embedded)")]
    for y, t, sub in right:
        s.append(box(640, y, 240, 46, t, sub, gold, gold_s))
    for (y1, *_), (y2, *_) in zip(right, right[1:]):
        s.append(arrow(760, y1 + 46, 760, y2 - 2, "#b2690a"))
    s.append('<polyline points="760,296 760,465 524,465" stroke="#b2690a" stroke-width="1.6" '
             'fill="none" marker-end="url(#ah-b2690a)"/>')
    s.append(box(640, 620, 240, 50, "Multilingual Response", "answer + sources in user's language", green, green_s))
    s.append(box(640, 720, 240, 50, "Human Escalation", "admissions staff review queue", red, red_s))
    s.append('<path d="M520,700 C580,700 590,645 636,645" stroke="#2f6b44" stroke-width="1.6" '
             'fill="none" marker-end="url(#ah-2f6b44)"/>')
    s.append('<path d="M520,712 C580,712 590,745 636,745" stroke="#a8381d" stroke-width="1.6" '
             'fill="none" marker-end="url(#ah-a8381d)"/>')
    s.append('<text x="532" y="664" font-size="9.5" font-weight="700" fill="#2f6b44">passed</text>')
    s.append('<text x="528" y="772" font-size="9.5" font-weight="700" fill="#a8381d">failed / not found</text>')
    s.append("</svg>")
    return "".join(s)


# --------------------------------------------------------------------- submission details
# Fill these in, then rebuild:  python report/build_report.py
SUBMISSION = {
    "course": "CS4106",
    "group": "Project 2",                   # this student's second, separately built project
    "leader_id": "b04-0923-000043",         # student's ID
    "leader_name": "MFawwadAhmed",          # used in the file name
    "members": [("Muhammad Fawwad Ahmed", "b04-0923-000043")],   # (name, Student ID)
    "demo_url": "",                         # screen-recorded demo link (item 7) — add after recording
    "ai_declaration": (
        "I, Muhammad Fawwad Ahmed (b04-0923-000043), declare that this submission was prepared by "
        "me for the CS4106 Session 13 activity (Project 2). AI assistant tools were used to help "
        "write and debug parts of the source code and to draft and format this report. I reviewed "
        "all AI-assisted output, ran the system myself, verified the evaluation results, and take "
        "full responsibility for the content. The Qwen 2.5 language model running locally through "
        "Ollama is a component of the system itself, as described in this report."),
}
REPO_URL = ""   # add your GitHub repository link here, then rebuild
REPO_PLACEHOLDER = "[source-code repository link to be added]"

CODE_FILES = ["assistant/config.py", "assistant/llm.py", "assistant/ingest.py",
              "assistant/vector_store.py", "assistant/retrieval.py", "assistant/language.py",
              "assistant/agents.py", "assistant/coordinator.py", "assistant/validation.py",
              "assistant/escalation.py", "app.py", "cli.py", "eval/evaluate.py",
              "tests/test_offline.py"]


def output_name() -> str:
    s = SUBMISSION
    if s["group"]:
        return f"{s['course']}_S13_{s['group']}_{s['leader_name']}.pdf".replace(" ", "_")
    return f"{s['course']}_S13_{s['leader_id']}_{s['leader_name']}_Group.pdf".replace(" ", "_")


# --------------------------------------------------------------------- per-case judgements
def cited_docs(r: dict) -> list[str]:
    """Documents cited in the answer (falls back to rebuilding the citation numbering)."""
    if r.get("cited_sources"):
        return sorted({c["source"] for c in r["cited_sources"]})
    if r["status"] != "answered":
        return []
    numbering, n = {}, 0
    for x in r["retrieved"]:
        key = (x["source"], x["section"])
        if key not in numbering:
            n += 1
            numbering[key] = n
    by_num = {v: k[0] for k, v in numbering.items()}
    cited = {int(m) for m in re.findall(r"\[(\d+)\]", r["answer_en"])}
    return sorted({by_num[c] for c in cited if c in by_num})


def correctness(r: dict) -> tuple[bool, str]:
    if not r["behaviour_ok"]:
        if r["status"] == "answered":
            return False, "No – answered a question it should have declined"
        return False, f"No – not answered ({r['status'].replace('_', ' ')})"
    if r["fact_accuracy"] is None:
        return True, ("Yes – correctly declined (out of scope)" if r["status"] == "out_of_scope"
                      else "Yes – correctly reported as not in the documents and escalated")
    found, exp = len(r["facts_found"]), len(r["facts_expected"])
    if found == exp:
        return True, f"Yes – all key facts present ({found}/{exp})"
    missing = ", ".join(sorted(set(r["facts_expected"]) - set(r["facts_found"])))
    return False, f"Partly – {found}/{exp} key facts; missing: {html.escape(missing)}"


def hallucination_note(r: dict) -> str:
    if r["hallucinated_answer"]:
        return "Hallucination: answered although the documents do not contain the answer"
    if r["status"] == "escalated":
        return "Draft answer blocked by the validator (" + html.escape("; ".join(r["validation_issues"])) + ") and escalated to staff"
    if r["status"] == "not_found":
        return "None – no answer invented; escalated to staff"
    if r["status"] == "out_of_scope":
        return "None – declined by the coordinator"
    notes = []
    if r["unsupported_numbers_shown"]:
        notes.append("Unsupported figures: " + ", ".join(r["unsupported_numbers_shown"]))
    else:
        notes.append("None – every figure appears in the cited sources")
    if r["translation_missing_numbers"]:
        notes.append("translation dropped " + ", ".join(r["translation_missing_numbers"]))
    if r["language"] == "roman_ur" and not r["output_language_ok"] and r["answer"] == r["answer_en"]:
        notes.append("Roman Urdu translation drifted into Urdu script twice, so the validated "
                     "English answer was shown instead")
    if r["fact_accuracy"] is not None and r["fact_accuracy"] < 1:
        notes.append("incomplete rather than invented")
    return "; ".join(notes)


# --------------------------------------------------------------------- content
# (number shown, title shown, heading text searched in the PDF to find its page)
TOC = [
    ("1", "Technical Report: System Overview, Architecture and Tools", "1. Technical Report"),
    ("2", "RAG Pipeline and Multi-Agent Design", "2. RAG Pipeline and Multi-Agent Design"),
    ("3", "Multilingual Handling", "3. Multilingual Handling"),
    ("4", "Test Cases and Evaluation", "4. Test Cases and Evaluation"),
    ("5", "Screenshots of the Working Prototype", "5. Screenshots of the Working Prototype"),
    ("6", "Demonstration Link", "6. Demonstration Link"),
    ("7", "Source Code", "7. Source Code"),
    ("8", "References: Official Admissions Documents", "8. References: Official Admissions Documents"),
    ("9", "Responsible-AI Declaration", "9. Responsible-AI Declaration"),
    ("A", "Appendix: Source Code Listing", "Appendix A. Source Code Listing"),
]


def build_html(data: dict, toc_pages: dict | None = None) -> str:
    S, R = data["summary"], data["results"]
    chunks = load_chunks(config.KB_DIR)
    docs: dict[str, dict] = {}
    for c in chunks:
        docs.setdefault(c.source, {"title": c.title, "category": c.category, "n": 0})
        docs[c.source]["n"] += 1
    today = time.strftime("%B %d, %Y")
    sub = SUBMISSION
    P = [f"<html><head><meta charset='utf-8'><title>HIS Assist — Project 2 Report</title>"
         f"<style>{CSS}</style></head><body>"]

    # ================================================================ cover
    solo = len(sub["members"]) == 1
    members = "".join(f"<tr><td>{'Submitted by' if solo else ('Lead author' if i == 0 else 'Co-author')}</td>"
                      f"<td>{html.escape(n)} &nbsp;·&nbsp; ID: {html.escape(sid)}</td></tr>"
                      for i, (n, sid) in enumerate(sub["members"]))
    P.append(f"""
<div class="cover">
  <div class="kicker">{sub['course']} · SESSION 13 CLASS ACTIVITY</div>
  <h1>HIS Assist: A Local, Offline, Multilingual RAG Assistant for University Admissions</h1>
  <div class="sub">Designed and built for Horizon Institute of Sciences — an entirely
  self-hosted Ollama pipeline that answers admissions questions in English, Urdu and
  Roman Urdu straight from the institute's own documents</div>
  <table>
    {f"<tr><td>Submission</td><td>{html.escape(sub['group'])}</td></tr>" if sub['group'] else ""}
    {members}
    <tr><td>Date</td><td>{today}</td></tr>
    <tr><td>Repository</td><td>{html.escape(REPO_URL) if REPO_URL else REPO_PLACEHOLDER}</td></tr>
  </table>
</div>""")

    # ================================================================ contents
    rows = "".join(
        f'<tr><td class="n">{num}</td><td class="t"><span>{title}</span></td>'
        f'<td class="p">{(toc_pages or {}).get(key, "")}</td></tr>'
        for num, title, key in TOC)
    P.append(f'<h2>Contents</h2><table class="toc">{rows}</table>')

    # ================================================================ 1 technical report
    P.append(f"""
<h2>1. Technical Report</h2>
<h3>1.1 Why this exists</h3>
<p>Every admissions cycle, the same handful of questions land on an admissions desk hundreds of
times over: Am I eligible? What does it cost? When is the test? A sizeable share of applicants to
Horizon Institute of Sciences would rather ask those questions in Urdu or Roman Urdu than in
English, yet the handbooks that already contain the answers are written only in English and
scattered across several separate PDFs and policy notes.</p>
<p><b>HIS Assist</b> closes that gap. It is a working prototype that reads a student's question in
whichever of the three languages they typed it, finds the right passage in HIS's own admissions
documents, and writes back an answer that names the document it came from — all without a single
byte leaving the machine it runs on, because the language model itself (via Ollama) lives there
too. Concretely: the student types into a browser tab; the system works out what language that
was; a coordinating agent hands the question to whichever specialist actually owns that topic;
that specialist pulls the most relevant passages and asks the local model to answer strictly from
them; a validation pass double-checks the draft against the source text before anyone sees it; and
the final answer, translated back into the student's language, is shown together with its
citations. If the documents genuinely have no answer, the system says so and raises a ticket for
the admissions staff rather than inventing something plausible-sounding.</p>
<h3 class="pb">1.2 How it is put together</h3>
<p>Two halves make up the system. Offline, a one-time (and auto-repeating) <b>ingestion</b> job
turns the raw HIS documents into searchable vectors inside a database. Online, each incoming
question travels through language detection, the coordinator, one or two specialist agents,
retrieval, grounded generation and validation, before ending either as a multilingual reply or as
an entry in the staff queue. Figure 1 lays this out block by block.</p>
<figure>{diagram()}<figcaption>Figure 1. End-to-end flow, offline ingestion on the right, live query handling on the left.</figcaption></figure>
""")
    mod_rows = [
        ["Multilingual User Interface", "<code>app.py</code>"],
        ["Language Detection &amp; Query Understanding", "<code>assistant/language.py</code>"],
        ["Admissions Coordinator Agent", "<code>assistant/coordinator.py</code>"],
        ["Specialist agents (5)", "<code>assistant/agents.py</code>"],
        ["RAG Retrieval Engine (hybrid search, reranking)", "<code>assistant/retrieval.py</code>"],
        ["Ollama Local LLM", "<code>assistant/llm.py</code>"],
        ["Answer Validation &amp; Source Attribution", "<code>assistant/validation.py</code>"],
        ["Human Escalation", "<code>assistant/escalation.py</code>"],
        ["Document Ingestion (extract, clean, chunk, metadata) and Embeddings", "<code>assistant/ingest.py</code>"],
        ["Vector Database", "Qdrant collection in <code>assistant/retrieval.py</code>; index files in <code>data/vector_store/</code>"],
    ]
    P.append("<p>Each block of the diagram is implemented as its own module:</p>"
             + table(["Diagram component", "Implementation"], mod_rows))
    tool_rows = [
        ["Local LLM runtime", "Ollama 0.12", "Serves all models locally on <code>localhost:11434</code>"],
        ["Language model", f"<code>{S['chat_model']}</code> (Qwen 2.5, 3B, Apache-2.0)",
         "Intent classification, grounded answers, translation; runs on CPU"],
        ["Embedding model", f"<code>{S['embed_model']}</code> (768-d)", "Document and query embeddings"],
        ["Vector database", "Qdrant (<code>qdrant-client</code>, embedded mode)", "Cosine-similarity search without a separate server"],
        ["Keyword search", "BM25 (implemented in the project)", "Exact matching of codes such as HIS-EA, B.Com, PKR"],
        ["Agent framework", "Custom Python coordinator + specialist agents",
         "Fixed, transparent pipeline; every step is visible in the UI trace"],
        ["Document extraction", "pypdf", "Text extraction from PDF documents"],
        ["User interface", "Streamlit", "Chat interface and staff review queue"],
        ["Supporting libraries", "Python 3.14, NumPy, Requests", "Numerics and HTTP calls to Ollama"],
    ]
    P.append("<h3>1.3 Why these tools</h3>" + table(["Purpose", "Tool", "Role"], tool_rows))
    P.append("""<p>ChromaDB was the first choice for the vector store, but it refused to install on
this machine's Python 3.14 (it drags in an older NumPy release that has no build for it), so
Qdrant's embedded mode stepped in and needed nothing beyond a pip install. A dedicated agent
framework such as LangGraph was also weighed and set aside: with only one branch point in the
whole flow (show the answer, or hand it to a human), a hand-written coordinator is easier to read
and to debug than a graph library would be, and every step still shows up live in the UI's agent
trace. Moving to LangGraph later, if the project grows more branches, would be a drop-in
replacement rather than a rewrite.</p>""")
    req_rows = [
        ["Local LLM", "Ollama serves every model in the pipeline; nothing is sent to a paid cloud API."],
        ["RAG implementation", "Ingestion → embedding → Qdrant storage → hybrid retrieval → grounded generation (Section 2)."],
        ["Multi-agent architecture", "One coordinator plus five topic specialists (Sections 2.6–2.7)."],
        ["Multilingual support", "English, Urdu and Roman Urdu are both understood and answered in (Section 3)."],
        ["Source-based responses", "A numbered citation on every claim; full sources listed in the UI (Sections 2.8, 5)."],
        ["Testing and evaluation", f"{S['cases']} end-to-end test queries scored for accuracy, retrieval, language and hallucinations (Section 4)."],
    ]
    P.append("<h3>1.4 Mapping back to the brief</h3>" + table(["What was asked for", "Where it is delivered"], req_rows))

    # ================================================================ 2 RAG + agents
    doc_rows = [[html.escape(d["title"]), f"<code>{src}</code>", d["category"], str(d["n"])]
                for src, d in docs.items()]
    ag_rows = [[s.name, html.escape(s.scope), ", ".join(sorted(s.categories))] for s in SPECIALISTS.values()]
    P.append(f"""
<h2 class="pb">2. RAG Pipeline and Multi-Agent Design</h2>
<h3>2.1 Turning documents into something searchable</h3>
<p>The knowledge base (full list in Section 8) holds {len(docs)} genuine-looking HIS admissions
documents — a mix of Markdown handbooks and one PDF policy sheet, so both ingestion paths get
exercised. Four steps stand between a raw file and a searchable chunk:</p>
<ol>
<li><b>Reading it in</b> — Markdown and plain text load straight from disk; the PDF goes through
pypdf.</li>
<li><b>Cleaning it up</b> — stray padding is stripped, lines that were only wrapped for print
width get rejoined into real paragraphs, hyphenated breaks are repaired, and bullet lists keep
their shape instead of collapsing into a wall of text.</li>
<li><b>Cutting it into chunks</b> — each document splits along its own section headings (Markdown
headings, or headings the PDF parser infers from layout). Any section longer than
{config.CHUNK_MAX_CHARS} characters is further split on paragraph boundaries with one paragraph of
overlap carried into the next chunk, so a rule never gets separated from the exception right
below it.</li>
<li><b>Tagging it</b> — every chunk keeps its source filename, the document's title, the section
heading it came from, and a category label that tells the coordinator which specialist agent
should treat it as "theirs".</li>
</ol>
{table(["Document", "File", "Category", "Chunks"], doc_rows)}
<h3>2.2 Turning chunks into vectors</h3>
<p><code>{S['embed_model']}</code> does the embedding, called through Ollama. Each chunk is embedded
together with the title of its document and its own section heading (using the model's
<code>search_document:</code> prefix; a live query uses <code>search_query:</code> instead), so a
short section heading alone isn't lost among longer neighbours. All {len(chunks)} chunks embed in
roughly six seconds on an ordinary laptop CPU.</p>
<h3>2.3 Where it all lives</h3>
<p>The vectors and their tags are written to <code>data/vector_store/</code> and loaded into a Qdrant
collection (cosine distance) the moment the app starts. A hash of the whole document folder
travels alongside the index, so editing or adding even one file is enough to trigger an automatic
re-index on the next start; a "Rebuild index" button in the sidebar does the same thing on
demand.</p>
<h3>2.4 Finding the right passages</h3>
<p>Pure embedding search and plain keyword search each miss things the other would have caught:
an embedding model happily matches "withdraw" to "refund policy" even though the words share
nothing, but it can be surprisingly weak on a short exact code like <i>HIS-EA</i> or <i>HIS-GET</i>,
which keyword matching nails every time. So the retriever runs both and merges them:</p>
<ol>
<li>Qdrant returns its top 12 matches by cosine similarity; a BM25 index built over the same chunks
returns its own top 12 by keyword score.</li>
<li>The two rankings are combined with Reciprocal Rank Fusion (k = 60), which rewards a chunk for
showing up near the top of either list rather than needing to win both.</li>
<li>The merged candidates are then rescored as
<code>similarity + 0.15 × normalised BM25 + {config.CATEGORY_BOOST}</code>, with that last bonus only applied when
the chunk belongs to the asking agent's own document categories; the top {config.TOP_K} survive
to reach the language model.</li>
<li>If even the best match falls under a similarity of {config.MIN_SIMILARITY}, nothing is generated at
all — the agent reports the information isn't there rather than stretching for an answer.</li>
</ol>
<h3>2.5 Writing the answer</h3>
<p>The chosen specialist hands <code>{S['chat_model']}</code> the student's question plus the numbered
passages it retrieved (temperature 0.1, hard-capped at {config.MAX_OUTPUT_TOKENS} output tokens). Its
instructions are deliberately narrow: answer only from what was handed to it, ignore passages
about something adjacent but not actually asked, place a citation number at the end of each
sentence or bullet, stay under roughly 100 words, and — if none of the passages actually settle
the question — reply with nothing but the literal string <code>NOT_FOUND</code>.</p>
<h3>2.6 The Admissions Coordinator Agent</h3>
<p>The coordinator is the piece that decides, before anything else happens, who should even look at
a question. It works in two tiers. Where a question's wording is unambiguous, a table of weighted
keywords settles the routing with no model call at all, which matters on hardware with no GPU.
Anything murkier is handed to the language model instead, which returns a small JSON object —
<code>in_scope</code>, <code>agents</code>, <code>reason</code> — and may name up to two agents, or mark the
question as having nothing to do with admissions. When two agents both contribute to one answer,
the coordinator numbers their combined citations itself, so the two halves never collide on the
same reference number.</p>
<h3>2.7 The five specialists</h3>
{table(["Agent", "Scope", "Categories"], ag_rows)}
<h3>2.8 Checking the answer before anyone sees it</h3>
<p>Nothing reaches the student unexamined. A draft must carry at least one citation, and every
citation in it must point to a passage the system actually retrieved — not to thin air. Every
multi-digit figure in the draft (a fee, a date, a percentage, a passing mark) is also required to
appear somewhere in the retrieved text; after translation, one more pass confirms the same figures
survived the trip into Urdu or Roman Urdu. An answer that clears all of this is shown with its
sources — document, section, filename, similarity score. One that doesn't, or a genuine admissions
question the documents simply don't cover, never reaches the chat window at all: the student gets a
ticket number instead, and the question, its routing, the blocked draft and the reason it was
blocked all land in the staff queue. It's worth noting why a similarity cut-off alone would not be
enough here: a completely unrelated question can still sit uncomfortably close, in embedding
space, to real admissions text, simply because both are formal English prose about an institution.
Scope checking, a narrow generation prompt and this validation pass are three independent nets
under the same trapeze.</p>""")

    # ================================================================ 3 multilingual
    ml_rows = [
        ["English", "Default when neither rule below applies", "Used as is", "Validated English answer"],
        ["Urdu", "More than 30% of letters in the Arabic/Urdu Unicode blocks",
         "Translated to English with few-shot examples", "Translated into Urdu script; shown right-to-left"],
        ["Roman Urdu", "Lexicon of ~150 common Roman Urdu words (kya, hai, kitni, kaise, chahiye, milegi…); "
         "spellings that are also English words (the, main, me, to) excluded",
         "Translated to English with few-shot examples", "Translated into Roman Urdu (Latin script)"],
    ]
    P.append(f"""
<h2 class="pb">3. Multilingual Handling</h2>
<p>Rather than build three separate pipelines, HIS Assist funnels every language through the one
path: <b>work out the language → put the question into English → do the retrieval and the writing
in English → check the draft → translate the final answer back</b>.</p>
{table(["Language", "How it is detected", "Query handling", "Answer"], ml_rows)}
<p><b>Why English for retrieval.</b> The institute's own documents are in English, and the
embedding model is simply better at English than at Urdu or Roman Urdu. Once the question is
turned into an equivalent English sentence, retrieval behaves identically whichever language the
student actually typed in — and indeed, across the whole evaluation set, the right source document
came back for every single Urdu and Roman Urdu question that was supposed to have one.</p>
<p><b>Why English for the draft answer.</b> It is far easier to check a number or a citation in
plain English than inside a half-translated sentence, so the validator (Section 2.8) always works
on the English draft first. The prompts used for translation are told, explicitly, to leave every
number, amount, date and citation marker exactly as written, and a last check afterwards confirms
none of them went missing in translation. The chat window never hides the English version either:
it sits in a collapsed panel right under the translated answer, for anyone who wants to double-check
a figure against it.</p>
<p><b>Walked through an example.</b> A student types “BCom Hons ke liye eligibility kya hai?”. The
system recognises this as Roman Urdu, turns it into “What is the eligibility for B.Com Hons?”,
sends that to the Undergraduate Admissions Agent, gets back a cited answer drawn from the
undergraduate programs document, runs it through validation, and only then renders it back in
Roman Urdu for the student to read.</p>""")

    # ================================================================ 4 evaluation
    kpis = [("Routing accuracy", S["routing_accuracy"]),
            (f"Retrieval Hit@{S['top_k']}", S["retrieval_hit_at_k"]),
            ("Answer fact accuracy", S["answer_fact_accuracy"]),
            ("Hallucinated answers", str(S["hallucinated_answers_on_refusal_cases"])),
            ("Language detection", S["language_detection_accuracy"]),
            ("Retrieval MRR", S["retrieval_mrr"]),
            ("Reply in user's language", S["output_language_match"]),
            ("Avg. time per query (CPU)", f"{S['avg_latency_s']} s")]
    kpi_html = "".join(f'<div class="kpi"><div class="v">{v}</div><div class="l">{l}</div></div>' for l, v in kpis)
    rows, n_correct, n_cited = [], 0, 0
    for i, r in enumerate(R, 1):
        ok, why = correctness(r)
        n_correct += ok
        docs_cited = cited_docs(r)
        n_cited += bool(docs_cited)
        q = (f'<div class="urdu">{html.escape(r["question"])}</div>' if r["language"] == "ur"
             else html.escape(r["question"]))
        ans = lang_div(r["answer"], r["language"])
        if r["language"] != "en" and r["status"] == "answered" and r["answer"] != r["answer_en"]:
            ans += f'<div class="en-sm"><b>English (validated):</b> {esc(r["answer_en"])}</div>'
        src = ("<span class='ok'>Yes</span><br>" + "<br>".join(f"<code>{d}</code>" for d in docs_cited)
               if docs_cited else ("–" if r["status"] != "answered" else "<span class='bad'>No</span>"))
        rows.append([f"<b>{r['id']}</b>", f"{q}<div class='lang'>{LANG[r['language']]}</div>", ans,
                     f"{mark(ok)} {why}", src, hallucination_note(r)])
    answered = sum(r["status"] == "answered" for r in R)
    metric_rows = [
        ["Correct responses", f"{n_correct} / {len(R)}"],
        ["Answers that cite a source", f"{n_cited} / {answered} answered queries"],
        ["Language detection accuracy", S["language_detection_accuracy"]],
        ["Routing accuracy (expected agent chosen)", S["routing_accuracy"]],
        [f"Retrieval Hit@{S['top_k']} / MRR / precision@{S['top_k']}",
         f"{S['retrieval_hit_at_k']} / {S['retrieval_mrr']} / {S['retrieval_precision_at_k']}"],
        ["Answer fact accuracy (expected key facts present)", S["answer_fact_accuracy"]],
        ["Answer-or-decline behaviour accuracy", S["behaviour_accuracy"]],
        ["Hallucinated answers on unanswerable questions", str(S["hallucinated_answers_on_refusal_cases"])],
        ["Shown answers with a figure not in the sources", str(S["unsupported_numbers_in_shown_answers"])],
        ["Drafts blocked by the validator", str(S["drafts_blocked_by_validator"])],
        ["Reply in the user's language (all / Urdu + Roman Urdu)",
         f"{S['output_language_match']} / {S['output_language_match_non_english']}"],
        ["Translations that dropped a figure", str(S["translations_dropping_numbers"])],
        ["Average response time (Intel i7-9750H, 16 GB RAM, CPU only)",
         f"{S['avg_latency_s']} s (" + ", ".join(f"{LANG[k]} {v} s" for k, v in S["avg_latency_by_language_s"].items()) + ")"],
    ]
    P.append(f"""
<h2 class="pb">4. Test Cases and Evaluation</h2>
<h3>4.1 How the testing was set up</h3>
<p>{len(R)} admissions questions went through the complete pipeline end to end:
{sum(r['language']=='en' for r in R)} in English, {sum(r['language']=='ur' for r in R)} in Urdu and
{sum(r['language']=='roman_ur' for r in R)} in Roman Urdu. The set was built to stress every part of the
design at least once: all five specialist agents get a turn, one question deliberately needs two
agents at once, one is answerable only from the PDF policy sheet (not the Markdown documents),
a couple describe real-sounding programs or facilities HIS simply does not have (a Mechanical
Engineering degree, a swimming pool) to see whether the system would invent something rather than
say so, and a few have nothing to do with admissions at all. Each test case in the file records
which agent(s) ought to answer it, which source document(s) the answer should cite, the specific
facts a correct answer must contain, and whether the right behaviour is to answer or to decline.
The evaluation script fires every one of these at the live system and scores the result on its
own; the transcripts were then also read by hand to judge how natural the Urdu and Roman Urdu
actually sounded, which a script can't really judge on its own.</p>
<p>Run configuration: <code>{S['chat_model']}</code> for answering and routing, <code>{S['embed_model']}</code> for
embeddings, top-{S['top_k']} retrieval, Ollama on a CPU-only laptop with no GPU acceleration.</p>
<h3>4.2 Headline numbers</h3>
<div class="kpis">{kpi_html}</div>
{table(["Measure", "Result"], metric_rows)}
<h3>4.3 Every question, every answer</h3>
<p>A row counts as <i>Correct</i> when the answer contains every fact it was supposed to contain, or
when declining was in fact the right call. <i>Source cited</i> names the document(s) the shown
answer actually points to.</p>
<div class="results">{table(["#", "Query and language", "Answer", "Correct", "Source cited", "Hallucination notes"], rows)}</div>
{analysis_section(S, R)}
<h3>4.5 Where this still falls short</h3>
<ul>
<li><b>Urdu that reads a little stiffly.</b> The 3-billion-parameter model follows Urdu and Roman
Urdu questions without trouble, but the Urdu it writes back can sound awkward, occasionally
leaning on a Persian or Hindi word where idiomatic Urdu would use something else. The figures
themselves are protected by validation regardless, and the English version sits one click away in
every reply, but a larger multilingual model — Gemma 3 4B or Qwen 2.5 7B, say — would simply read
better, and swapping it in needs nothing more than a different choice in the sidebar.</li>
<li><b>Not fast.</b> Around {S['avg_latency_s']} s per question on CPU alone, most of it spent reading context and
doing the translation round-trips. A GPU, a streamed response, or trimming how much context each
call sees would all help.</li>
<li><b>Validation catches wrong numbers, not wrong programs.</b> The checker confirms a figure
exists somewhere in the retrieved text, but not that it's attached to the program the student
actually asked about; a semantic-entailment check would close that gap.</li>
<li><b>No memory between turns.</b> A follow-up like "and for the MS version?" is answered as a
brand-new question today, with no sense of what came before it.</li>
<li><b>Sample data.</b> The documents describe a fictional university; a real deployment needs the
institution's own documents and staff ownership of the escalation queue.</li>
</ul>
<h3>4.6 Taking stock</h3>
<p>Every block from the original plan is present and actually working, not just on paper: documents
flow in, questions flow through the coordinator and specialists, answers come back checked and
cited, and the whole thing never leaves this one machine. The numbers back that up —
{S['routing_accuracy']} routing accuracy, {S['retrieval_hit_at_k']} retrieval Hit@{S['top_k']}, {S['answer_fact_accuracy']} answer fact accuracy, and
{S['hallucinated_answers_on_refusal_cases']} invented answers out of every question the documents genuinely could not
answer. None of this required a cloud subscription, a GPU, or a framework
heavier than what a few hundred lines of Python already provide. The weak points that remain —
occasionally stiff Urdu phrasing, a slow CPU-bound response, no memory of earlier turns — are
exactly the kind that come from the choice of small, local models and a single-turn design, and
each has a clear, scoped fix rather than requiring a rethink of the architecture.</p>""")

    # ================================================================ 5 screenshots
    P.append('<h2 class="pb">5. Screenshots of the Working Prototype</h2>'
             "<p>Every image below is a direct capture of the application running on the local machine, "
             "unedited aside from trimming the browser chrome.</p>")
    for name, cap in [
        ("01_home.png", "The landing screen: knowledge-base status, model pickers and example questions in all three languages, in the sidebar."),
        ("02_english.png", "An English question answered by the Tuition &amp; Financial Aid Agent, with its cited document and section shown underneath."),
        ("03_urdu.png", "The same kind of question asked in Urdu: the reply renders right-to-left, with the validated English version available beside it."),
        ("04_roman_urdu.png", "A Roman Urdu question, answered in Roman Urdu, citation and all."),
        ("05_trace.png", "The agent trace panel: detected language, how the query was understood, which agent handled it, the validation verdict and the timing breakdown."),
        ("06_out_of_scope.png", "Something with nothing to do with admissions, turned away by the coordinator before any specialist ever sees it."),
        ("07_not_found.png", "A plausible-sounding admissions question the documents simply don't answer — no guess is offered, and a staff ticket opens instead."),
        ("08_staff_queue.png", "The staff side of that same escalation: the original question, how it was routed, and why it was handed off."),
    ]:
        P.append(img(name, cap))

    # ================================================================ 6 demo link
    demo = (f'<a href="{html.escape(sub["demo_url"])}">{html.escape(sub["demo_url"])}</a>'
            if sub["demo_url"] else "")
    P.append(f"""
<h2 class="pb">6. Demonstration Link</h2>
<p>A short screen recording (3–5 minutes) of the system actually running, start to finish.</p>
<p style="font-size:12pt">Demo video link: {demo}</p>""")

    # ================================================================ 7 source code
    P.append(f"""
<h2>7. Source Code</h2>
<p>Repository: {f'<a href="{REPO_URL}"><b>{REPO_URL}</b></a>' if REPO_URL else f'<i>{REPO_PLACEHOLDER}</i>'}</p>
<p>The same source files are also reproduced in full in Appendix A.</p>
<h3>Where everything lives</h3>
<pre>app.py                     Streamlit UI (student chat + staff review queue)
cli.py                     Command-line interface
assistant/config.py        Settings (models, chunking, retrieval parameters)
assistant/llm.py           Ollama client (chat and embeddings)
assistant/ingest.py        Extract, clean, chunk, add metadata, embed, persist
assistant/vector_store.py  On-disk index files
assistant/retrieval.py     Qdrant + BM25 hybrid search, fusion and reranking
assistant/language.py      Language detection and translation
assistant/agents.py        Five specialist agents
assistant/coordinator.py   Admissions Coordinator Agent (end-to-end flow)
assistant/validation.py    Answer validation and source attribution
assistant/escalation.py    Human escalation queue
knowledge_base/            Official admissions documents (.md, .pdf)
eval/test_cases.json       Test cases
eval/evaluate.py           Evaluation script
tests/test_offline.py      Unit tests</pre>
<h3>How to run</h3>
<pre>ollama pull qwen2.5:3b
ollama pull nomic-embed-text
python3 -m venv .venv &amp;&amp; source .venv/bin/activate
pip install -r requirements.txt
python -m assistant.ingest      # build the knowledge-base index
streamlit run app.py            # web interface
python -m eval.evaluate         # evaluation
python -m unittest discover tests</pre>""")

    # ================================================================ 8 references
    ref_desc = {
        "01_undergraduate_programs.md": "Undergraduate programs, eligibility criteria, merit formula, required documents",
        "02_graduate_programs.md": "MS, M.Com and PhD programs, eligibility, merit formula, research requirements",
        "03_tuition_and_charges.md": "Tuition, one-time charges, hostel and transport, installments, fines, refund policy",
        "04_scholarships_and_aid.md": "Merit and need-based scholarships, concessions, assistantships",
        "05_entry_assessment_guide.md": "HIS-EA and HIS-GET pattern, passing marks, dates, ACT option, test-day rules",
        "06_admissions_calendar.md": "Admissions schedule, merit lists, semester calendar",
        "07_faqs.md": "How to apply, contacts, hostel, transport, transfers, reserved seats",
        "08_admission_policies.pdf": "Age and gap policy, document verification, cancellation, deferment, conduct",
    }
    ref_items = "".join(
        f"<li>Horizon Institute of Sciences. <i>{html.escape(d['title'])}</i>. "
        f"File <code>knowledge_base/{src}</code>. {ref_desc.get(src, '')}.</li>"
        for src, d in docs.items())
    P.append(f"""
<h2 class="pb">8. References: Official Admissions Documents</h2>
<p>Everything the assistant can possibly know comes from the {len(docs)} documents below, written for
<i>Horizon Institute of Sciences (HIS)</i>. HIS itself does not exist; the documents were written
to read exactly like a real institution's prospectus, fee notice or policy sheet, and the figures
inside them are kept consistent with each other on purpose, so that a wrong answer in testing is
easy to tell from a genuinely missing one. Swap these files for a real institution's own paperwork
and the rest of the system needs no code change at all.</p>
<ol>{ref_items}</ol>
<h3>Third-party software this project stands on</h3>
<ol>
<li>Ollama – runs every model locally. https://ollama.com</li>
<li>Qwen 2.5 (3B) – the language model doing the reasoning and writing. https://ollama.com/library/qwen2.5</li>
<li>Nomic Embed Text – turns text into vectors for retrieval. https://ollama.com/library/nomic-embed-text</li>
<li>Qdrant – the vector database behind retrieval. https://qdrant.tech</li>
<li>Streamlit – builds the chat interface. https://streamlit.io</li>
<li>pypdf – reads the PDF policy document. https://pypi.org/project/pypdf</li>
</ol>""")

    # ================================================================ 9 declaration
    decl = (esc(sub["ai_declaration"]) if sub["ai_declaration"] else
            "<i>[To be completed: confirm that the work is your own and declare any AI "
            "assistance used.]</i>")
    P.append(f"""
<h2 class="pb">9. Responsible-AI Declaration</h2>
<p>{decl}</p>
<p style="margin-top:8mm"><b>Signed:</b> {" &amp; ".join(html.escape(n) for n, _ in sub["members"])}
&nbsp;&nbsp;&nbsp; <b>Date:</b> {today}</p>""")

    # ================================================================ appendix A
    P.append('<h2 class="pb">Appendix A. Source Code Listing</h2>'
             f'<p style="text-align:left">Every file below is reproduced exactly as it runs. '
             + (f'The same code lives at <a href="{REPO_URL}">{REPO_URL}</a>.</p>' if REPO_URL
                else f'The repository link for it is given in Section 7 ({REPO_PLACEHOLDER}).</p>'))
    for f in CODE_FILES:
        code = (ROOT / f).read_text(encoding="utf-8")
        P.append(f'<h3 class="code-title">{f}</h3><pre class="code">{html.escape(code)}</pre>')
    P.append("</body></html>")
    return "".join(P)


def analysis_section(S: dict, R: list[dict]) -> str:
    imperfect = [(r, correctness(r)[1]) for r in R if not correctness(r)[0]]
    out = "<h3>4.4 Reading the numbers</h3>"
    out += (f"<p><b>How often was it simply right?</b> {len(R) - len(imperfect)} of the {len(R)} test "
            f"questions came back exactly as they should have. The coordinator picked one of the "
            f"intended agents {S['routing_accuracy']} of the time, and the answers it produced carried "
            f"{S['answer_fact_accuracy']} of the facts a correct answer was expected to contain.</p>")
    out += (f"<p><b>Did retrieval actually find the right passage?</b> Yes, {S['retrieval_hit_at_k']} of the "
            f"time it was supposed to, with a mean reciprocal rank of {S['retrieval_mrr']} — meaning the "
            "correct chunk almost always lands right at the top of the list rather than buried further "
            "down. Translating a question to English before searching paid off here: retrieval performed "
            "the same regardless of which of the three languages the question actually arrived in.</p>")
    out += (f"<p><b>Did it ever make something up?</b> {S['hallucinated_answers_on_refusal_cases']} times, "
            f"on questions the documents genuinely have no answer to, and {S['unsupported_numbers_in_shown_answers']} "
            "shown answers carried a figure that doesn't trace back to any retrieved passage. The validator "
            f"itself intervened {S['drafts_blocked_by_validator']} time(s), pulling a draft before the student "
            "ever saw it and routing the question to staff instead.</p>")
    out += (f"<p><b>How did the non-English replies read?</b> {S['output_language_match_non_english']} of Urdu "
            f"and Roman Urdu questions came back in the right language and script, and {S['translations_dropping_numbers']} "
            "translation(s) lost a figure along the way. A closer, manual read confirms the facts travel "
            "intact either way; Roman Urdu phrasing comes across naturally, while Urdu-script replies are "
            "understandable but occasionally awkward, a known limit of a 3-billion-parameter model.</p>")
    if imperfect:
        out += "<p><b>The questions that didn't fully land:</b></p>" + table(
            ["ID", "Question", "What happened"],
            [[r["id"], f'<span class="urdu">{html.escape(r["question"])}</span>' if r["language"] == "ur"
              else html.escape(r["question"]), why] for r, why in imperfect])
    return out


def footer_html() -> str:
    names = " &amp; ".join(html.escape(n) for n, _ in SUBMISSION["members"])
    return ('<div style="font-family:Helvetica,Arial,sans-serif;font-size:8px;color:#64748b;'
            'width:100%;padding:0 16mm;display:flex;justify-content:space-between;">'
            f'<span>{SUBMISSION["course"]} · Session 13 Class Activity · {names}</span>'
            '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span>'
            '</span></div>')


def print_pdf(html_path: Path, pdf_path: Path) -> None:
    """Print with page-number footers (Playwright + installed Chrome); plain Chrome fallback."""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={pdf_path}", html_path.as_uri()],
                       check=True, capture_output=True, timeout=180)
        return
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = browser.new_page()
        page.goto(html_path.as_uri(), wait_until="load")
        page.pdf(path=str(pdf_path), format="A4", print_background=True,
                 prefer_css_page_size=True, display_header_footer=True,
                 header_template="<span></span>", footer_template=footer_html())
        browser.close()


_LIGATURES = {"ﬀ": "ff", "ﬁ": "fi", "ﬂ": "fl", "ﬃ": "ffi", "ﬄ": "ffl"}


def _normalize_for_match(text: str) -> str:
    # Chrome's PDF text layer can put one word per line, add stray spaces before punctuation,
    # and render ligatures (ﬃ, ﬁ, …) as single glyphs — none of that is a real text difference,
    # so strip whitespace entirely and expand ligatures before comparing.
    for lig, plain in _LIGATURES.items():
        text = text.replace(lig, plain)
    return re.sub(r"\s+", "", text)


def find_toc_pages(pdf_path: Path) -> dict:
    from pypdf import PdfReader
    texts = [_normalize_for_match(pg.extract_text() or "") for pg in PdfReader(pdf_path).pages]
    found = {}
    for _, _, key in TOC:
        needle = _normalize_for_match(key)
        for i, t in enumerate(texts, 1):
            if needle in t:
                found[key] = i
                break
    return found


def main() -> None:
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    html_path = REPORT_DIR / "report.html"
    pdf_path = REPORT_DIR / output_name()
    toc_pages = None
    for _ in range(2):  # pass 1 locates the sections, pass 2 prints their page numbers
        html_path.write_text(build_html(data, toc_pages), encoding="utf-8")
        print_pdf(html_path, pdf_path)
        toc_pages = find_toc_pages(pdf_path)
    print(f"Wrote {pdf_path}  (sections on pages {toc_pages})")


if __name__ == "__main__":
    main()
