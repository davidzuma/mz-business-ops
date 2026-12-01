#!/usr/bin/env python3
"""Build the outsourcing candidates catalog from data/candidates/raw.

Reads the ingested CV folders (as-received copies) plus the structured
profile JSONs extracted per candidate, deduplicates by content hash and
by explicit name->file mapping, and writes:

  data/candidates/candidates_master.csv        one row per unique candidate
  data/candidates/by-category/<category>.csv   per-category lookup views
  data/candidates/DEDUP_REPORT.md              hash duplicates + merged sources

Stdlib only. Deterministic: same inputs -> same outputs.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
RAW = REPO / "data" / "candidates" / "raw"
PROFILES = REPO / "data" / "candidates" / "profiles"
OUT_MASTER = REPO / "data" / "candidates" / "candidates_master.csv"
OUT_BY_CATEGORY = REPO / "data" / "candidates" / "by-category"
OUT_REPORT = REPO / "data" / "candidates" / "DEDUP_REPORT.md"

# Non-CV reference files that ship with a folder.
METADATA_FILES = {
    "data-engineer-databricks/candidatos_databricks.csv",
    "senior-cloud-engineers/candidates.csv",
}

# Explicit name -> source file mapping (relative to RAW).
DATABRICKS_MAP = {
    "Ignacio Sánchez Grau": "Ignacio Sánchez Grau Databricks CV.pdf",
    "Francisco Florido Valero": "Francisco Florido Valero Databricks CV.pdf",
    "Bruno Manuel Pirrello": "Manuel Pirrello Databricks CV.pdf",
    "Iván López Martín": "Iván L. Databricks CV.pdf",
    "Juan José Navarro": "Juan José N. Databricks CV.pdf",
    "Alberto García Aparicio": "Alberto García Aparicio Databricks CV.pdf",
    "Allison Garcés Castaño": "Allison Garces Databricks CV.pdf",
    "Daniel Paulí Schmolling": "Daniel Paulí Schmolling Databricks CV.pdf",
}
SENIOR_CLOUD_MAP = {
    "Jon Ander Fuentes Gómez": "Jon Ander Fuentes CV.pdf",
    "John Jairo Vargas González": "John Jairo Vargas CV AI Machine Learning Engineer.pdf",
    "Sowmiya Arumugam": "Sowmiya Arumugam CV.pdf",
    "Esteban Pedro Aramendi Terpin": "Esteban Aramendi CV 2026.pdf",
    "Alexis Sanchez": "Alexis Sanchez.pdf",
    "Xavier Palomo Teruel": "Xavier Palomo CV.pdf",
    "Eloy Salamanca Ramírez": "Eloy Salamanca Ramirez v26.0.docx",
    "Alexander Hasratyan": "Alexander Hasratyan Resume.pdf",
}

COLUMNS = [
    "candidate_id",
    "name",
    "category",
    "profile_type",
    "role_title",
    "location",
    "email",
    "phone",
    "linkedin",
    "work_authorization",
    "languages",
    "key_skills",
    "experience_years",
    "summary",
    "salary_expectation_eur",
    "hourly_rate_eur",
    "client_rate_eur",
    "source_files",
    "sha256_primary",
    "received_on",
]


def fold(text: str) -> str:
    """ASCII-fold and lowercase for matching/ids."""
    return unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode().lower()


def path_key(rel: str) -> str:
    """Fold accents/case of a relative path so NFC/NFD filename variants match."""
    return fold(rel.replace("\\", "/"))


def build_path_index() -> dict[str, str]:
    """Map folded relative path -> actual on-disk relative path."""
    idx: dict[str, str] = {}
    for path in sorted(RAW.rglob("*")):
        if path.is_file() and path.name != ".DS_Store":
            rel = str(path.relative_to(RAW))
            idx[path_key(rel)] = rel
    return idx


def resolve_source_files(source_files: list[str], idx: dict[str, str]) -> list[str]:
    """Remap profile-JSON paths to the actual on-disk paths (accent-agnostic)."""
    resolved = []
    for rel in source_files:
        resolved.append(idx.get(path_key(rel), rel))
    return resolved


def slug(name: str) -> str:
    words = [
        w
        for w in fold(name).replace(".", " ").split()
        if w and all(c.isalnum() or c == "-" for c in w)
    ]
    return "-".join(words) or "unknown"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def received_date(path: Path) -> str:
    ts = path.stat().st_mtime
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")


def load_csv_rows(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def collect_hashes() -> dict[str, list[str]]:
    """Map sha256 -> sorted list of relative file paths (duplicate detection)."""
    hashes: dict[str, list[str]] = {}
    for path in sorted(RAW.rglob("*")):
        if not path.is_file() or path.name == ".DS_Store":
            continue
        rel = str(path.relative_to(RAW))
        hashes.setdefault(sha256_file(path), []).append(rel)
    return hashes


def rows_from_databricks() -> list[dict]:
    src = RAW / "data-engineer-databricks" / "candidatos_databricks.csv"
    rows = []
    for r in load_csv_rows(src):
        name = r["Nombre"].strip()
        rel = f"data-engineer-databricks/{DATABRICKS_MAP[name]}"
        strengths = r["Puntos fuertes (resumen)"].strip()
        sal_raw = r["Expectativas salariales (EUR bruto anual)"].strip()
        match = re.search(r"\d{3,6}", sal_raw)
        salary = int(match.group()) if match else None
        sal_note = ""
        if match:
            remainder = sal_raw[match.end() :].strip(" ()")
            if remainder and remainder != "-":
                sal_note = remainder
        summary = strengths + (f" [Salary note: {sal_note}]" if sal_note else "")
        rows.append(
            {
                "name": name,
                "category": "data-engineer-databricks",
                "profile_type": "Data Engineer (Databricks)",
                "role_title": "Data Engineer (Databricks)",
                "location": None,
                "email": r["Correo"].strip() or None,
                "phone": None,
                "linkedin": r["LinkedIn"].strip() or None,
                "work_authorization": None,
                "languages": None,
                "key_skills": strengths,
                "experience_years": None,
                "summary": summary,
                "salary_expectation_eur": salary,
                "source_files": [rel],
            }
        )
    return rows


def rows_from_senior_cloud() -> list[dict]:
    src = RAW / "senior-cloud-engineers" / "candidates.csv"
    rows = []
    for r in load_csv_rows(src):
        name = r["Candidate Name"].strip()
        rel = f"senior-cloud-engineers/{SENIOR_CLOUD_MAP[name]}"
        rows.append(
            {
                "name": name,
                "category": "senior-cloud-engineers",
                "profile_type": "Cloud / Platform Engineer",
                "role_title": r["Role / Title"].strip() or None,
                "location": r["Location"].strip() or None,
                "email": r["Email"].strip() or None,
                "phone": r["Phone"].strip() or None,
                "linkedin": None,
                "work_authorization": r["Work Authorization / Citizenship"].strip() or None,
                "languages": r["Languages"].strip() or None,
                "key_skills": None,
                "experience_years": None,
                "summary": r["Short Summary of Experience"].strip() or None,
                "salary_expectation_eur": None,
                "source_files": [rel],
            }
        )
    return rows


def rows_from_profiles(idx: dict[str, str]) -> list[dict]:
    rows = []
    for path in sorted(PROFILES.glob("*.json")):
        p = json.loads(path.read_text(encoding="utf-8"))
        skills = p.get("key_skills")
        if isinstance(skills, list):
            skills = "; ".join(skills)
        rows.append(
            {
                "name": p.get("name"),
                "category": p.get("category", "mixed"),
                "profile_type": p.get("profile_type") or "",
                "role_title": p.get("role_title"),
                "location": p.get("location"),
                "email": p.get("email"),
                "phone": p.get("phone"),
                "linkedin": p.get("linkedin"),
                "work_authorization": p.get("work_authorization"),
                "languages": p.get("languages"),
                "key_skills": skills,
                "experience_years": p.get("experience_years"),
                "summary": p.get("summary"),
                "salary_expectation_eur": p.get("salary_expectation_eur"),
                "source_files": resolve_source_files(p.get("source_files") or [], idx),
                "notes": p.get("notes", ""),
            }
        )
    return rows


def merge_duplicates(rows: list[dict]) -> list[dict]:
    """Merge rows whose candidate_id + email (or id) coincide across categories."""
    merged: dict[str, dict] = {}
    order: list[str] = []
    for row in rows:
        key = slug(row["name"])
        if key in merged:
            base = merged[key]
            for field in ("email", "phone", "linkedin", "salary_expectation_eur"):
                if not base.get(field) and row.get(field):
                    base[field] = row[field]
            for rel in row["source_files"]:
                if rel not in base["source_files"]:
                    base["source_files"].append(rel)
        else:
            merged[key] = dict(row)
            merged[key]["source_files"] = list(row["source_files"])
            order.append(key)
    return [merged[k] for k in order]


def load_overrides() -> dict[str, dict]:
    """Manual contact corrections keyed by candidate_id (phone, email, notes...)."""
    path = REPO / "data" / "candidates" / "contact-overrides.json"
    if not path.is_file():
        return {}
    raw = json.loads(path.read_text(encoding="utf-8"))
    return {k: v for k, v in raw.items() if not k.startswith("_")}


def finalize(rows: list[dict], hashes: dict[str, list[str]]) -> list[dict]:
    overrides = load_overrides()
    final = []
    for row in rows:
        cid = slug(row["name"])
        for field, value in overrides.get(cid, {}).items():
            if field in ("phone", "email", "linkedin", "location", "notes") or field in COLUMNS:
                row[field] = value
        client_rate_override = overrides.get(cid, {}).get("client_rate_eur")
        primary = row["source_files"][0] if row["source_files"] else ""
        digest = ""
        if primary:
            primary_path = RAW / primary
            if primary_path.is_file():
                digest = sha256_file(primary_path)[:12]
        received = ""
        if primary and (RAW / primary).is_file():
            received = received_date(RAW / primary)
        # MZtech pricing rule: yearly salary = hourly rate x 8h x 220 days (=1760h).
        # Client rate: cost rate x 1.75 (buffer for layout, leave, taxes and profit),
        # rounded UP to a whole euro, floor of 25 EUR/h.
        hourly = ""
        client_rate = ""
        try:
            salary = float(row.get("salary_expectation_eur"))
        except (TypeError, ValueError):
            salary = None
        if salary is not None:
            hourly = round(salary / (8 * 220), 2)
            client_rate = max(25, math.ceil(salary / (8 * 220) * 1.75))
        if client_rate_override not in (None, ""):
            client_rate = client_rate_override
        final.append(
            {
                "candidate_id": cid,
                "name": row["name"],
                "category": row["category"],
                "profile_type": row.get("profile_type") or "",
                "role_title": row.get("role_title") or "",
                "location": row.get("location") or "",
                "email": row.get("email") or "",
                "phone": row.get("phone") or "",
                "linkedin": row.get("linkedin") or "",
                "work_authorization": row.get("work_authorization") or "",
                "languages": row.get("languages") or "",
                "key_skills": row.get("key_skills") or "",
                "experience_years": row.get("experience_years")
                if row.get("experience_years") is not None
                else "",
                "summary": row.get("summary") or "",
                "salary_expectation_eur": row.get("salary_expectation_eur")
                if row.get("salary_expectation_eur") is not None
                else "",
                "hourly_rate_eur": hourly,
                "client_rate_eur": client_rate,
                "source_files": "; ".join(sorted(set(row["source_files"]))),
                "sha256_primary": digest,
                "received_on": received,
            }
        )
    return final


def write_csvs(rows: list[dict]) -> None:
    rows = sorted(rows, key=lambda r: (r["category"], fold(r["name"])))
    OUT_BY_CATEGORY.mkdir(parents=True, exist_ok=True)
    with OUT_MASTER.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    categories = sorted({r["category"] for r in rows})
    for cat in categories:
        subset = [r for r in rows if r["category"] == cat]
        with (OUT_BY_CATEGORY / f"{cat}.csv").open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=COLUMNS)
            writer.writeheader()
            writer.writerows(subset)
    return rows


def write_report(rows: list[dict], hashes: dict[str, list[str]]) -> None:
    dupes = {h: files for h, files in hashes.items() if len(files) > 1}
    multi = [r for r in rows if ";" in r["source_files"]]
    lines = [
        "# Candidates dedup report",
        "",
        f"Generated: {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC — deterministic output of "
        "`scripts/candidates/build_candidates_catalog.py`.",
        "",
        f"- Unique candidates: **{len(rows)}**",
        f"- Exact duplicate files (same sha256): **{len(dupes)}**",
        f"- Candidates with multiple source files: **{len(multi)}**",
        "",
        "## Exact duplicate files",
        "",
    ]
    for h, files in sorted(dupes.items(), key=lambda kv: kv[1][0]):
        lines.append(f"- `{h[:12]}…`")
        for f in files:
            lines.append(f"  - {f}")
    lines += ["", "## Candidates with multiple source files", ""]
    for r in multi:
        lines.append(f"- **{r['name']}** ({r['candidate_id']})")
        for f in r["source_files"].split("; "):
            lines.append(f"  - {f}")
    lines += [
        "",
        "## Unreferenced files (ingested but not linked to a candidate row)",
        "",
    ]
    referenced = set()
    for r in rows:
        referenced.update(r["source_files"].split("; "))
    file_hash = {f: h for h, files in hashes.items() for f in files}
    ref_rels = [f for f in referenced if f]
    ref_hashes = {file_hash[f] for f in ref_rels if f in file_hash}
    for rel in sorted(str(p.relative_to(RAW)) for p in RAW.rglob("*") if p.is_file()):
        if rel.endswith(".DS_Store") or rel in METADATA_FILES:
            continue
        if path_key(rel) in {path_key(x) for x in ref_rels}:
            continue
        if file_hash.get(rel) in ref_hashes:
            lines.append(f"- {rel} — exact duplicate copy of a linked file (no action needed)")
        else:
            lines.append(f"- {rel} — REVIEW: not linked to any candidate")
    OUT_REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if not RAW.is_dir():
        print(f"ERROR: {RAW} does not exist. Ingest CV folders first.", file=sys.stderr)
        return 1
    PROFILES.mkdir(parents=True, exist_ok=True)
    hashes = collect_hashes()
    idx = build_path_index()
    rows = []
    rows += rows_from_databricks()
    rows += rows_from_senior_cloud()
    rows += rows_from_profiles(idx)
    rows = merge_duplicates(rows)
    rows = finalize(rows, hashes)
    rows = write_csvs(rows)
    write_report(rows, hashes)
    print(f"Wrote {OUT_MASTER} ({len(rows)} candidates)")
    for cat in sorted({r['category'] for r in rows}):
        n = sum(1 for r in rows if r['category'] == cat)
        print(f"  by-category/{cat}.csv: {n}")
    print(f"Wrote {OUT_REPORT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
