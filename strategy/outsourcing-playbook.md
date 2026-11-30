# MZtech Outsourcing Playbook

Strategy for the staff-augmentation (outsourcing) line. Status of the business:
one recurring contract generating ~10,000 EUR/month (David's own billable work).
**Goal for this line: place the first profile working through MZtech, earning MZtech
a recurring cut.** Sales capacity: ~45 min/day (David) + a part-time recruiter.

Companion documents:
- Operating SOP: `.opencode/skills/outsourcing-pipeline/SKILL.md`
- Candidate catalog: `data/candidates/` (master CSV, profiles, pipeline tracker)
- Email templates: `templates/emails/shortlist-email-{en,es}.md`

---

## 1. How the standard works (market reference)

Staff augmentation / body leasing: the client keeps directing the work; MZtech handles
sourcing, vetting, the contract and invoicing. Standard market facts (2026):

| Concept | Market standard |
|---|---|
| Agency markup over consultant pay (IT) | 30-50% typical, 25-75% full range |
| Agency gross margin on bill rate | 15-30% (the rest of the markup is burden: taxes, insurance, benefits, back office) |
| Modelled Spanish vendor rate | 58-77 EUR/h (Eurostat ICT cost 34.8 EUR/h x 1.66-2.2 vendor multiple) |
| Alternative models | EOR (15-30% of salary), payrolling (10-20% of bill rate), direct-hire fee (15-25% of annual salary) |
| Where boutiques win vs big agencies | speed (days not weeks), direct access to the engineer, transparent rate, no black-box subcontracting chains |

**MZtech pricing rule** (already automated in `scripts/candidates/`):
`client_rate = max(25, ceil(cost_rate x 1.75))` where `cost_rate = yearly_salary / 1,760`.
The 1.75 factor covers leave cover, absence buffer, taxes and profit. That equals a 75%
markup on pay / ~43% margin on bill rate — the premium end of the market. It is
defensible with the no-cost trial period differentiator, but expect negotiation; know
the floor before every call (the floor is the cost rate + minimum viable margin).

## 2. Unit economics: the first placement

Using the existing shortlist (client rates already computed in the master CSV):

| Profile | Client rate | Cost rate | MZtech gross margin |
|---|---|---|---|
| Perfil 1 (Databricks senior) | 60 EUR/h | 34.09 | 25.91 EUR/h |
| Perfil 2 (certified) | 55 EUR/h | 31.25 | 23.75 EUR/h |
| Perfil 3 (GxP governance) | 45 EUR/h | 25.57 | 19.43 EUR/h |

Monthly MZtech cut at ~147 billable h/month (1,760 h/year minus ~1 month leave):

- Perfil 3 (most likely first placement): ~2,850 EUR/month gross margin
- Perfil 2: ~3,500 EUR/month
- Perfil 1: ~3,800 EUR/month

One placed profile roughly doubles MZtech's income base on top of the 10k EUR/month
contract (which continues). Two to three placements is the natural scale target after
the first one is stable.

Before the first contract, confirm with the gestor: candidate engagement form
(freelance B2B subcontractor invoicing MZtech vs employment), liability insurance,
and the contract template (T&M, notice period, replacement commitment).

## 3. Supply engine (how to get profiles)

Already in place: `data/candidates/` with 27 vetted candidates across 3 batches, the
catalog builder script, and the SOP. Roles:

- **Part-time recruiter (main owner):** runs Stage 0/1 of the SOP — collect CVs into
  `raw/<batch>/`, extract profile JSONs, run the catalog script, keep the dedup report
  clean. Sources: LinkedIn, local communities, referrals from placed candidates.
- **David (45 min/day):** final say on shortlists; personal outreach to senior profiles
  in his network (highest conversion, lowest cost).
- **Standing rule:** every candidate in the master CSV needs `client_rate_eur` and a
  status in `pipeline.md` (available / shortlisted / placed / parked) so the bench is
  always sellable. Aim: 3-5 sellable profiles per specialty (Databricks/data, cloud,
  AI/ML) — enough to always answer a brief within 48h.

Quality bar (this is what the client rate pays for): CV verified against claims,
availability confirmed, work authorization checked, salary expectation recorded.

## 4. Demand engine (how to get opportunities)

Ranked by expected conversion, cheapest first:

1. **Current client(s) of the 10k contract** — the Capgemini-style draft email already
   exists; the client knows and trusts the work. Offer 1-2 profiles as an extension.
   Highest probability first placement. David sends personally.
2. **Warm network:** former employers/colleagues (Accenture, energy sector, Málaga
   ecosystem), Capgemini contact, LinkedIn company page. Recruiter prepares drafts
   from the ES/EN templates; David sends (his name converts better).
3. **LinkedIn outbound (recruiter):** 10-15 CTO/Engineering-head contacts/week in
   Andalucía + Spain mid-market, offering specific profiles (not generic services).
4. **Inbound (mztech.es):** the site already sells "senior team beside your team";
   add no hard sell — the outsourcing line rides on the existing positioning.
   Optional later: a dedicated landing section with anonymized profile cards.
5. **Later (only after 3+ placements):** freelance marketplaces and partnerships with
   larger consultancies that need niche overflow (the Capgemini route formalized).

Weekly rhythm (45 min/day, ~3.5 h + recruiter time):

| Day | David (45 min) |
|---|---|
| Mon | Review `pipeline.md` + replies; decide the week's 3 sends |
| Tue-Thu | Send/pursue 1-2 concrete outreach emails or calls (drafts ready from recruiter) |
| Fri | Metrics + follow-ups (below), instruct recruiter on next week's drafts |

## 5. 90-day plan

| Weeks | Milestone |
|---|---|
| 1-2 | Catalog complete (done); legal structure confirmed with gestor; shortlist email sent to current client + 2 warm contacts |
| 3-6 | 10-15 outreach conversations; 2+ client presentations (profile deck); first placement signed |
| 7-10 | First profile productive; invoice cycle running; ask for a second seat + referral |
| 11-13 | Second shortlist out to 2 new clients; catalog refreshed with new batch; review economics vs plan |

## 6. KPIs (tracked in `data/candidates/pipeline.md`)

- Outreach conversations started / week (target: 3-5)
- Shortlists or decks delivered / month (target: 2)
- First placement: signed, then utilization (target: >90% billable)
- MZtech gross margin EUR/month per placed profile (see section 2)
- Bench: sellable profiles per specialty (target: 3-5)

## 7. Risks

- **Key person:** David is the only seller today. The recruiter + templates + SOP are
  the mitigation; document every client interaction in `pipeline.md`.
- **Utilization:** a placed profile sitting on the bench still costs the candidate
  goodwill. Never shortlist a profile you cannot place within 4-6 weeks; keep the
  no-cost trial period scoped (e.g., first 2 weeks only).
- **Margin transparency:** the 1.75x rule is on the premium side. Candidates must not
  discover the split casually — be prepared to justify it (leave cover, replacement
  commitment, insurance, sales) or risk losing placed profiles to direct contracts.
  Mitigation: transparent replacement/absence clause in the contract.
- **Legal/compliance:** B2B subcontracting in Spain needs proper invoicing, retention,
  and (for bank clients later) DORA-style vendor clauses.
