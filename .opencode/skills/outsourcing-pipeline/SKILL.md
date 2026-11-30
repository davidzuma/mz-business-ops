---
name: outsourcing-pipeline
description: MZtech outsourcing sales pipeline SOP — ingest candidate CVs into the catalog, deduplicate, qualify against a role brief, and hand off to the profile-deck and proposal skills.
---

# MZtech Outsourcing Sales Pipeline SOP

Run the repeatable process that turns incoming CVs into qualified shortlists and client
proposals. Every stage keeps its artifacts in `data/candidates/` so the catalog stays
queryable by CSV.

## Stage 0 — Intake

1. Ask the user for the folder (Desktop or elsewhere) holding new CVs and a short label
   for the source batch, e.g. `senior-cloud-engineers`.
2. Copy the files into `data/candidates/raw/<batch-label>/`. Keep the original folder
   untouched on the user's disk. Preserve any subfolders as-is; never delete sources.
3. If the batch ships a summary CSV (contacts, salary expectations), keep it next to the
   CVs — the catalog script consumes it as a fact source.
4. For CVs without a summary CSV, extract one structured profile JSON per unique person
   into `data/candidates/profiles/<slug>.json` using the schema in
   `data/candidates/README.md`. One subagent per batch is a good way to keep this fast.

## Stage 1 — Catalog and deduplicate

Run the deterministic catalog build:

```sh
python3 scripts/candidates/build_candidates_catalog.py
```

It regenerates, from `data/candidates/raw/` + `data/candidates/profiles/`:

- `data/candidates/candidates_master.csv` — one row per unique candidate
- `data/candidates/by-category/<category>.csv` — per-batch lookup views
- `data/candidates/DEDUP_REPORT.md` — exact-duplicate files (sha256), candidates with
  multiple source files, and any ingested file not yet linked to a candidate row

Rules:

- Dedupe by content hash first; same person in different formats (PDF vs DOCX) is merged
  by name match and must be listed with all `source_files` in the master CSV.
- Never merge two different people. If two files share a name but differ in contact
  details, keep them separate and flag it to the user.
- If the dedup report lists unreferenced files, resolve them (new candidate or
  duplicate) before moving on.

## Stage 2 — Qualify against the role brief

1. Get the role brief from the user (mandatory requirements, nice-to-haves, location,
   work authorization constraints, rate band).
2. Filter the master CSV (read it, or grep by skill/category) and score each candidate:
   meets mandatory requirements (count), preferred coverage, location/timezone fit,
   work-authorization fit, stated salary vs. rate band.
3. Produce a shortlist table for human review: candidate, fit score, gaps, salary,
   source file. Mark every inference (e.g. experience years estimated from the CV) as
   an estimate. Do not upgrade claims to fit the brief.
4. Record the shortlist in `data/candidates/shortlists/<date>-<role-slug>.md`.
5. When the user approves, draft the shortlist email for the client from
   `templates/emails/shortlist-email-en.md` or `shortlist-email-es.md` (match the
   client's language). Present **exactly three anonymized profiles at client rates** so
   the client chooses; full CVs go out only after they pick. Save drafts in
   `data/emails/`. Nothing is sent without explicit human confirmation.

## Stage 3 — Client-facing deck

For the shortlisted candidates the user wants to present, follow the
`profile-deck` skill (anonymized, factual, no contact details unless requested).

## Stage 4 — Proposal

When the client asks for commercial terms, follow the `proposal` skill
(branded 16:9 PDF from a JSON content file, Ebro Fleet Control reference).

### Pricing rule

MZtech conversion rules:

1. **Yearly salary = hourly cost rate × 8 h × 220 days (= 1,760 h)**, i.e.
   `hourly_cost = yearly_salary / 1760`. The catalog script computes it automatically
   (`hourly_rate_eur`, 2 decimals).
2. **Client rate = max(25, ceil(hourly_cost × 1.75))** — the 1.75× factor covers layout
   buffer, leave, taxes and profit; the result is rounded UP to a whole euro with a
   25 EUR/h floor. The script emits it as `client_rate_eur`. Send only this
   rate to clients; never present the cost rate unless the user explicitly asks.
3. Any other markup beyond this rule is applied by the user and must never be inferred.

## Stage 5 — Follow-up and state

- The master CSV is a **lookup**, not a deal tracker: it stays reproducible from raw
  sources. Track opportunity state (contacted, in conversation, proposal sent, won,
  lost) in `data/candidates/pipeline.md` or Notion, keyed by `candidate_id`.
- When CVs are updated or new batches arrive, drop them in `raw/` and rerun Stage 1;
  the script re-merges and the report shows what changed.

## Guardrails

- No external email, calls, or messages to candidates/clients without explicit human
  confirmation (see AGENTS.md).
- Never place credentials in source files; read them from env or local `.env`.
- Keep personal data (emails, phones) inside this repo; anonymize anything
  client-facing unless the user explicitly asks otherwise.
- Flag estimates and anomalies for human review; never present inferred facts as
  verified.
