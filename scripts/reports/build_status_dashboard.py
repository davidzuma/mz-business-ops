#!/usr/bin/env python3
"""Regenerate the MZtech outsourcing quick-status dashboard.

Inputs (all inside the repo):
  data/candidates/candidates_master.csv   catalog (profile_type, YOE, rates)
  data/candidates/pipeline.md             roster statuses (interviewed/reference/scheduling)
  data/clients/prospects.csv              prospect accounts

Output:
  data/reports/outsourcing-quick-status.html  single-file dashboard (internal use only)

Deterministic: same inputs -> same HTML. Edit the PENDING_FIRST_TOUCHES and
NEXT_ACTIONS constants below when the week's actions change.

Stdlib only.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
MASTER = REPO / "data" / "candidates" / "candidates_master.csv"
PIPELINE = REPO / "data" / "candidates" / "pipeline.md"
OUT = REPO / "data" / "reports" / "outsourcing-quick-status.html"

# --- Editable week-by-week constants -----------------------------------------
PENDING_FIRST_TOUCHES = [
    "Baoss first touch — 6 live Databricks/data roles",
    "Arelance first touch — Málaga Databricks 45–54k",
]
NEXT_ACTIONS = [
    "Interviews done → shortlist out to Baoss + Arelance",
    "First external client expected in 6–10 weeks",
]
# Short blurbs for reference-status candidates (name -> context snippet)
REFERENCE_BLURBS = {
    "Gastón-Manuel Martín Carmona": "Risk/Quant, Unicaja/Marbill",
    "Juan Altamirano Martín": "Data/BI, Bluetab banking",
    "Juan José Gil Cortés": "Senior DE, Deloitte, 5 yrs Databricks",
    "Víctor Miguel Gallardo Fuentes": "Databricks certified + AI",
    "Jose Miguel Arana": "AI/ML Lead, HAICKERS + Trion",
}
# -----------------------------------------------------------------------------

CSS = """
  body{font-family:-apple-system,BlinkMacSystemFont,\"Segoe UI\",Roboto,sans-serif;background:#f6f8fb;color:#1a2332;padding:24px;line-height:1.5}
  .wrap{max-width:880px;margin:0 auto}
  .brand{font-weight:800;font-size:18px}
  .brand span{color:#2563eb}
  .date{color:#5a6a7e;font-size:12.5px}
  .box{background:#fff;border:1px solid #e5eaf1;border-radius:12px;padding:16px 18px;margin-top:12px}
  .k{color:#5a6a7e;font-size:11.5px;text-transform:uppercase;letter-spacing:.6px}
  .v{font-size:34px;font-weight:800;letter-spacing:-.5px}
  .n{color:#5a6a7e;font-size:13px}
  .row{display:flex;justify-content:space-between;gap:10px;padding:5px 0;border-bottom:1px solid #eef1f6;font-size:14px}
  .row:last-child{border-bottom:0}
  .st{font-size:12px;font-weight:600;padding:2px 9px;border-radius:99px;white-space:nowrap}
  .b{background:#dbeafe;color:#1d4ed8}.a{background:#fef3c7;color:#b45309}.g{background:#e5e7eb;color:#4b5563}.gr{background:#dcfce7;color:#15803d}
  ul{margin:6px 0 0 18px;font-size:14px}li{margin-bottom:4px}
  h2{font-size:13px;text-transform:uppercase;letter-spacing:.6px;color:#5a6a7e;margin:0 0 4px}
  table{width:100%;border-collapse:collapse;font-size:13.5px;margin-top:6px}
  th{text-align:left;padding:5px 8px;border-bottom:2px solid #e5eaf1;color:#5a6a7e}
  td{padding:5px 8px}
"""


def parse_pipeline_statuses() -> dict[str, str]:
    """Map full candidate name -> raw roster status text from pipeline.md."""
    statuses: dict[str, str] = {}
    for line in PIPELINE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not (line.startswith("|") and line.endswith("|")):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) == 5 and cells[0] not in ("Candidate", "---"):
            statuses[cells[0]] = cells[4]
    return statuses


def classify(raw_status: str) -> tuple[str, str]:
    """raw status text -> (label, css class)."""
    s = re.sub(r"\*\*", "", raw_status).strip().lower()
    if s.startswith("interviewed"):
        return raw_status.replace("**", ""), "gr"
    if s.startswith("reference"):
        return ("Reference — trusted" if "friend" in s or "trusted" in s
                else raw_status.replace("**", "")), "gr"
    if "scheduling" in s:
        return "Interview being scheduled", "b"
    return "Not interviewed", "g"


def main() -> int:
    import csv
    if not MASTER.is_file() or not PIPELINE.is_file():
        print("ERROR: catalog or pipeline missing; run the candidates catalog build first.",
              file=sys.stderr)
        return 1

    roster_status = parse_pipeline_statuses()
    rows = list(csv.DictReader(MASTER.open(encoding="utf-8")))

    # Collect by status
    interviewed, scheduling, references, junior, pending = [], [], [], [], []
    for r in rows:
        raw = roster_status.get(r["name"], "not interviewed")
        label, cls = classify(raw)
        low = raw.lower()
        rate = (r["client_rate_eur"] + " €/h") if r["client_rate_eur"] else None
        sal = r["salary_expectation_eur"]
        if low.startswith("interviewed"):
            k = f"{int(sal) // 1000}k" if sal else "rate TBD"
            good = " <b>good</b>" if "good" in low else ""
            interviewed.append(
                f'<div class="row"><span>{html.escape(r["name"])} — {k} expected{good}'
                f' ({html.escape(r["profile_type"])})</span>'
                f'<span class="st gr">interviewed</span></div>'
            )
        elif "scheduling" in low:
            scheduling.append((r["name"], rate))
        elif low.startswith("reference") and "junior" in low:
            junior.append(r["name"])
        elif low.startswith("reference"):
            blurb = REFERENCE_BLURBS.get(r["name"], html.escape(r["profile_type"]))
            references.append(
                f'<div class="row"><span>{html.escape(r["name"])} ({blurb})</span>'
                f'<span class="st gr">reference · rate TBD</span></div>'
            )

    sched_txt = " · ".join(
        f"{n.split()[0]}{' ' + n.split()[1][0] + '.' if len(n.split()) > 1 else ''}"
        + (f" {rate}" if rate else "")
        for n, rate in scheduling
    ) if scheduling else "—"

    type_order = {}
    for i, r in enumerate(rows):
        type_order.setdefault(r["profile_type"], len(type_order))
    raw_status_by_name = roster_status
    def sort_key(r):
        raw = raw_status_by_name.get(r["name"], "not interviewed").lower()
        green = 0 if (raw.startswith("interviewed") or raw.startswith("reference")) else 1
        return (green, type_order.get(r["profile_type"], 99), r["name"])
    rows.sort(key=sort_key)

    trs = []
    for r in rows:
        raw = roster_status.get(r["name"], "not interviewed")
        label, cls = classify(raw)
        rate = (r["client_rate_eur"] + " €/h") if r["client_rate_eur"] else "—"
        yrs = (r["experience_years"] + " yrs") if r["experience_years"] else "—"
        trs.append(
            f"<tr><td><b>{html.escape(r['name'])}</b></td><td>{html.escape(r['profile_type'])}</td>"
            f"<td>{yrs}</td><td>{rate}</td><td><span class='st {cls}'>{html.escape(label)}</span></td></tr>"
        )
    roster_table = (
        "<table><tr><th>Candidate</th><th>Profile</th><th>YOE</th><th>Client rate</th>"
        "<th>Status</th></tr>" + "".join(trs) + "</table>"
    )

    # Client-ready candidates: interviewed or friends/references (first section shown)
    client_rows = []
    for r in rows:
        raw = roster_status.get(r["name"], "not interviewed")
        low = raw.lower()
        if low.startswith("interviewed") or low.startswith("reference"):
            rate = (r["client_rate_eur"] + " €/h") if r["client_rate_eur"] else "rate TBD"
            tag = "interviewed" if low.startswith("interviewed") else "reference"
            junior = " · junior card" if "junior" in low else ""
            good = " · good" if "good" in low else ""
            client_rows.append(
                f'<div class="row"><span>{html.escape(r["name"])}'
                f' ({html.escape(r["profile_type"])})</span>'
                f'<span><b>{rate}</b>{junior}{good} <span class="st gr">{tag}</span></span></div>'
            )
    client_ready_box = (
        f'<div class="box"><h2>Ready to introduce to clients · {len(client_rows)}</h2>{"".join(client_rows)}</div>'
    ) if client_rows else ""

    in_motion = (
        client_ready_box
        + "".join(interviewed)
        + "".join(references)
        + "".join(
            f'<div class="row"><span>{html.escape(n)} (42 €/h, 3+ yrs) — junior card</span>'
            f'<span class="st gr">reference</span></div>' for n in junior
        )
        + (f'<div class="row"><span>{len(scheduling)} interviews being booked: {sched_txt}</span>'
           f'<span class="st b">recruiter</span></div>' if scheduling else "")
        + "".join(
            f'<div class="row"><span>{html.escape(x)}</span><span class="st a">draft pending</span></div>'
            for x in PENDING_FIRST_TOUCHES
        )
    )

    next_html = "".join(f"<li>{html.escape(x)}</li>" for x in NEXT_ACTIONS)

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MZtech — Quick status</title>
<style>{CSS}</style>
</head>
<body>
<div class="wrap">
  <div class="brand">MZ<span>tech</span> · outsourcing</div>
  <div class="date">Quick status · generated {__import__('datetime').date.today():%a %b %d, %Y}</div>

  <div class="box">
    <h2>In motion</h2>
    {in_motion}
  </div>

  <div class="box">
    <h2>All profiles · {len(rows)} candidates</h2>
    {roster_table}
    <div class="n" style="margin-top:8px">YOE extracted from CVs (Dec 2026). Missing rate = salary expectation not stated yet.</div>
  </div>

  <div class="box">
    <h2>Next</h2>
    <ul>{next_html}</ul>
  </div>
</div>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT} ({len(rows)} candidates)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
