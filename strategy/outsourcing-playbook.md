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

### Sourcing channels (LinkedIn is one of several — it is the expensive one)

LinkedIn Recruiter (700+ EUR/mo) and Sales Navigator (~100 EUR/mo) are too heavy while
scaling the bench. Ranked channel mix, cheapest/highest-ROI first:

1. **Referral program** — 500-1,000 EUR paid only on successful placement. Offer it to
   every placed profile and every engineer in David's network. Highest conversion,
   zero fixed cost.
2. **Malt.es** — Spain's biggest freelance IT marketplace. Freelance profiles with
   public rates are exactly the B2B bench profile; free to browse, contact per credit.
3. **Inbound via own posting** — post "Senior Data Engineer (freelance/B2B)" on
   Tecnoempleo (first posting free for new companies) and InfoJobs. Inbound CVs arrive
   pre-qualified against your own brief.
4. **Tecnoempleo / InfoJobs CV databases** — Spain-specific CV search, pay per use;
   much cheaper than LinkedIn Recruiter for Spanish senior profiles.
5. **Local communities** — PyData/Python Málaga, GDG Málaga, Málaga TechPark events:
   one sponsorship or talk beats weeks of cold messaging, and it feeds the mztech.es
   brand at the same time.
6. **GitHub + Databricks Community** — find people publishing PySpark/Databricks repos
   or active in Spain-filtered community forums; reach them by email, not LinkedIn.
7. **LinkedIn (free tier only)** — reserve it for David's 2/week personal touches;
   never license it for volume sourcing.

## 4. Demand engine (how to get opportunities)

**Current focus: NEW clients.** The existing 10k/month client has no current need for
the bench. The motion is trigger-based prospecting: companies that are actively hiring
Databricks/Azure/cloud profiles in Spain already have the need and the budget pain —
approach them while the posting is live.

**The system (recruiter runs it, David sends the important ones):**

1. **Weekly job scan (recruiter, fixed 1h slot):** scan Tecnoempleo, InfoJobs and
   **Hiring Café** (free aggregator of LinkedIn/Indeed/company postings — no LinkedIn
   account needed) for Databricks / Azure / cloud / AI roles in Spain. Every hit becomes
   a row in `data/clients/prospects.csv` with the posting as the trigger and a target
   contact role. Two segments:
   - **Consultancies** (Baoss, Serem, Arelance, CONVOTIS, Talan, PANEL, UST...): they
     win projects and need deployable profiles fast. Easiest yes, fastest cycle —
     *first wins here*.
   - **End clients** (banks, energy, pharma, industry: Camlin, Técnicas Reunidas, BME,
     MET, BASF...): slower, bigger margin potential; David handles these personally.
2. **Partner directories as a standing lead source (recruiter):** the Databricks
   partner directory lists Spanish Databricks consultancies (Bluetab, SDG Group,
   Keepler, Plain Concepts...) that constantly need certified DEs; Microsoft and AWS
   partner finders do the same for the cloud bench. Málaga TechPark's public directory
   (600+ local tech companies) feeds the local face-to-face channel. All free.
2. **First touch** from `templates/emails/first-touch-{es,en}.md`: name their trigger
   specifically, offer a 48h shortlist of 2-3 verified Spain-based profiles, no rates
   yet, no-cost trial as the differentiator. Log every touch in `prospects.csv`.
3. **On interest:** shortlist email (`shortlist-email-{es,en}.md`) + anonymized profile
   deck (profile-deck skill) + full CVs after they pick.
4. **Follow-up:** once (after 5-7 working days), then park. Never push past one follow-up.

**Seed list:** 15 accounts already in `data/clients/prospects.csv` (11 actionable, 2
parked for Q1) taken from live postings observed 2026-11-30. Verify contact names on
LinkedIn before each send.

**Funnel math (10 touches/week: 8 recruiter + 2 David):**

- ~2-3 replies/week -> 1-2 first meetings/week
- 1 shortlist or deck per 2 meetings
- 1 new client per 4-8 meetings
- Expectation: first external client within 6-10 weeks, 2-3 active clients by month 6.

Weekly rhythm (45 min/day, ~3.5 h + recruiter time):

| Day | David (45 min) |
|---|---|
| Mon | Review `pipeline.md` + prospects.csv; pick the week's 2 personal sends (end clients) |
| Tue-Thu | Send/pursue 1-2 concrete outreach emails or calls (drafts ready from recruiter) |
| Fri | Metrics + follow-ups (below), instruct recruiter on next week's drafts |

## 5. 90-day plan

| Weeks | Milestone |
|---|---|
| 1-2 | Catalog complete (done); legal structure confirmed with gestor; first-touch sent to 8-10 accounts from prospects.csv (consultancies first); warm network mapped |
| 3-6 | 15-25 first touches sent; 3-5 first meetings; 1-2 shortlists or decks delivered; first placement signed (internal client or new client) |
| 7-10 | First profile productive; invoice cycle running; ask for a second seat + referral |
| 11-13 | 2-3 active client conversations; catalog refreshed with new batch; review economics vs plan |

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
