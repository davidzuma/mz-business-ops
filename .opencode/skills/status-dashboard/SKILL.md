---
name: status-dashboard
description: Regenerate the MZtech outsourcing quick-status dashboard (HTML) from the candidates catalog and pipeline tracker, and show it to the user.
---

# MZtech Status Dashboard SOP

Rebuild the single-page internal dashboard of the outsourcing initiative
(`data/reports/outsourcing-quick-status.html`): interviews in motion, references,
pending first touches, and the full candidate roster with YOE, rates and statuses.

## When to run it

After any change to the pipeline: an interview happens, a salary expectation is
confirmed, a reference is added, first touches are sent, or the catalog is rebuilt.

## Steps

1. Make sure the underlying data is current:
   - Candidate facts/rates: run `python3 scripts/candidates/build_candidates_catalog.py`
     (rebuilds `data/candidates/candidates_master.csv` from raw CVs, profile JSONs and
     `contact-overrides.json`).
   - Statuses: keep the roster tables in `data/candidates/pipeline.md` as the single
     source of truth. Status values: `interviewed <date> — <notes>`,
     `reference — friend, can be used`, `reference (junior)`,
     `not interviewed — interview being scheduled (recruiter)`, `not interviewed`.
2. Build the dashboard:

   ```sh
   python3 scripts/reports/build_status_dashboard.py
   ```

   It reads `candidates_master.csv` + `pipeline.md` and writes
   `data/reports/outsourcing-quick-status.html`. Same inputs → same output.
3. Show it to the user via the browser preview tool (`tools.browser.preview` with the
   output path) so it opens in the Review pane.

## Editing the dashboard content

Static week-by-week items live as constants at the top of
`scripts/reports/build_status_dashboard.py`:

- `PENDING_FIRST_TOUCHES` — outreach drafts awaiting send (e.g. Baoss, Arelance).
  Remove a line when the touch is sent; log the send in `data/clients/prospects.csv`.
- `NEXT_ACTIONS` — the "Next" checklist.
- `REFERENCE_BLURBS` — one-line context for reference-status candidates.

Everything else (roster, YOE, rates, interview/reference statuses) is generated from
the catalog and pipeline files — never edit the HTML by hand.

## Data sources & rules

- Rates follow the MZtech rule: cost = salary ÷ 1,760 h; client = max(25, ceil(cost × 1.75)).
- YOE values come from `data/candidates/yoe-extraction.json` (CV extraction, Dec 2026),
  applied via `contact-overrides.json`.
- The dashboard is INTERNAL (contains pipeline states and candidate data). Never send
  it to clients or candidates; the client-facing view is the anonymized profile deck
  (`profile-deck` skill).
