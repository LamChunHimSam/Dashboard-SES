# Master Action Plan

**This is the daily driver.** Everything to do, in order, with the data required, where to get it, and who to ask.

---

## PART 0 — THE TWO GATES

Resolve these before building anything. Each can invalidate a whole workstream.

| # | Question | Owner | If the answer is bad |
|---|---|---|---|
| **G1** | **Does the FSA grant ESR capital credit for a derivative hedge, and on what terms?** (basis risk, maturity mismatch, counterparty rating, rollover) | **[ASK: insurance solutions / regulatory advisory / Japan legal]** | Life insurer segment collapses to a pure economic hedge. **Move the lead to parent-child listings (Segment 4)** |
| **G2** | **Does Japanese tax treat a collar or PVF as a constructive sale?** | **[ASK: tax counsel]** | The entire hold-and-hedge thesis dies. Pivot to disposal-timing structures and buyback execution |

**Do these in week 1. Everything else waits on them.**

---

## PART 1 — INTERNAL CONVERSATIONS

Order matters: the ones that gate the thesis first, then the ones that supply data.

### 1.1 FRM (Financial Resource Management) — **flagged as required**

Ask in one meeting:
- Cost and availability of **JPY balance sheet** for the desk
- Internal **JPY funding curve** and transfer pricing on a 3–5 year financing
- **RWA treatment** of a collar-financed loan vs an unhedged margin loan — how much does the put actually save?
- Constraints on booking **JPY term financing locally vs offshore**
- View on the **BOJ policy path** and what another 50–100bp does to structure economics
- **Is there appetite for the balance sheet this pitch implies** — before the number goes on a slide

*Why first: if there is no JPY balance sheet, the financing half of the product shelf is theoretical and the deck changes shape.*

### 1.2 Tax counsel
- Constructive sale treatment of collar / PVF (**Gate G2**)
- Current effective corporate rate on disposal gains
- **Dividends received deduction** thresholds and rates
- Withholding tax and treaty position for the likely booking entity
- Consumption tax / stamp duty on derivative vs cash settlement

### 1.3 Japan legal / compliance
- **売主追加請求権** — get two clean sentences on off-market self-purchase mechanics. *This is the pitch pivot*
- **LSR threshold — is it 5% or 3% post-1 May 2026?** (conflicting sources)
- Run the **10-point structure checklist** in `08-DISCLOSURE-REGIME.md` §5
- **FEFTA designated sector list** vs our booking entity status
- Treasury share holding period and third-party disposal rules (for the Korea de-confliction claim)
- Companies Act **distributable amount** formula
- **Enforcement timeline on a Japanese share pledge** — gates the LTV ladder
- Uptick rule current form
- Type I FIEA registration status and what it permits

### 1.4 Prime / stock loan desk
- **Daily extract**, not a spot number: borrow fee (bps), GC vs special flag, utilisation %, lendable balance, hard-to-borrow flag — as a time series for candidate names
- Their view on recall risk, especially around June AGM season
- Whether pre-hedging by shorting is available for financing trades

### 1.5 Cash execution / TCA team
- Historical **slippage vs VWAP** for prints of comparable size
- Their read on closing auction share and how it changes unwind design
- *Frame it as: "I'm building something that will make your prints look better"*

### 1.6 ECM / equity-linked desk
- **CB universe** — conversion prices, call/put dates, outstanding amounts
- **Lock-up calendar**
- **Block trade log** and tombstones
- Fees on comparable public transactions

### 1.7 Product control / finance
- **Realised margin by product type** from the deal log. *Without this the P&L slide is fiction*
- RFP win/loss history in Japan

### 1.8 Credit / risk
- LTV and margin trigger conventions
- Internal haircut methodology
- Single-name limits, gross and net, plus concentration caps
- Provisioning and internal ratings treatment for stake-backed lending

### 1.9 Coverage / Japan team
- **Existing Japan client relationships by segment** — the TAM needs a distribution path
- Who has been in competition on recent Japan mandates (the crowdedness question)
- **Critically: is there an existing Japan coverage team whose toes you'd be stepping on?** If so, the pitch must be *with* them, not about them

### 1.10 Insurance solutions team
- Gate G1
- Whether they already cover the life insurers, and on what
- Their read on ESR risk-module composition in the live FYE26 disclosures

---

## PART 2 — EXTERNAL DATA COLLECTION

### 2.1 Free primary sources — build these first

| Source | URL | What to pull | Priority |
|---|---|---|---|
| **EDINET** | https://disclosure2.edinet-fsa.go.jp/ | **Yuho 株式の保有状況 sections** — every company's policy shareholdings by issuer name, count, book value, market value, stated purpose. Also 大量保有報告書 (LSR filings) | **HIGHEST** |
| **TDnet** | https://www.release.tdnet.info/ | Buyback announcements + **monthly execution progress**; tender offers; timely disclosure | High |
| **JPX** | https://www.jpx.co.jp/english/ | Short-selling balances by name; buyback aggregates; cost-of-capital disclosure list; TOPIX float review calendar; option OI | High |
| **JPX follow-up of market restructuring** | https://www.jpx.co.jp/english/equities/follow-up/02.html | The cost-of-capital request, updated April 2026 | High |
| **JPX continued listing criteria** | https://www.jpx.co.jp/english/equities/follow-up/04.html | The 161 non-compliant companies and the delisting timetable | Medium |
| **FSA** | https://www.fsa.go.jp/en/ | Action Program for Corporate Governance Reform; ESR/J-ICS materials; FIEA amendment materials | High |
| **METI** | https://www.meti.go.jp/english/ | Corporate Takeover Guidelines (Aug 2023); Feb 2026 study group; June 2026 draft interpretive materials | High |
| **MOF** | https://www.mof.go.jp/english/policy/international_policy/fdi/index.html | FEFTA designated sectors and amendment proposals | Medium |
| **BOJ** | https://www.boj.or.jp/en/ | ETF disposal guidelines and monthly sale data | Medium |
| **JSF** | https://www.jsf.co.jp/ | Margin and borrow balances | Medium |
| **Company IR** | Individual | Insurer ESR disclosures; mid-term plans with reduction targets; buyback announcements | High |

Aggregators that save time on buybacks: IR Bank (https://irbank.net/), Kabutan (https://kabutan.jp/).

### 2.2 Bloomberg

| Function / task | Use |
|---|---|
| `HDS` | Ownership register |
| `VWAP`, `TACT` | Volume profile, execution analytics |
| `OMON`, `OVDV` | Option chains and vol surface |
| Buyback screens | Announcement and execution tracking |
| CB monitor / `SRCH` on issuer debt | Convertible universe |
| M&A and ECM league tables | Competitive positioning, precedent fees |

### 2.3 Vendor (if budget exists)
- S&P Global Market Intelligence Securities Finance (ex-IHS Markit) — https://www.spglobal.com/market-intelligence/
- DataLend — https://www.datalend.com/
- Dealogic — league tables

---

## PART 3 — THE EDINET SCREEN (the highest-value build)

This produces the ranked origination pipeline that justifies the whole desk.

**Step 1.** Pull the 株式の保有状況 section from yuho filings across TSE Prime. Fields: holder, issuer held, share count, book value, market value, stated purpose.

**Step 2.** **Invert the dataset.** For each *held* company, aggregate total cross-held value across all holders. Rank descending.
→ *This is a queue of forced supply with names attached.*

**Step 3.** For each held company, compute **absorption capacity**: distributable amount (分配可能額), net cash, existing buyback authorisation and execution progress from TDnet.
→ *High overhang + high absorption capacity = your best calls.*

**Step 4.** Layer the **activist target screen**: low PBR, low leverage, high cash-to-assets, low financial-institution ownership, high foreign institutional concentration.
→ *Predicts who gets targeted next. Approach before the campaign.*

**Step 5.** Layer **hedgeability** from the dashboard: borrow fee and utilisation, option OI, days-to-exit at 15% ADV, BOJ float suppression flag.

**Step 6.** Rank and cut to ~40 names.

**Deliverable:** *"Here are the 40 names where forced supply meets absorption capacity, ranked."*

---

## PART 4 — WORKSTREAM A: DASHBOARD BUILD ORDER

Full specification in `02-DASHBOARD-SPEC.md`. Sequence:

| Week | Build | Blocking dependency |
|---|---|---|
| 1 | Gap & jump statistics (§2.5) | None — you have OHLC |
| 1 | Skew metric standardisation (§2.7) | None |
| 2 | Borrow & lendable supply (§2.1) | Prime data extract |
| 2 | Execution capacity (§2.2) | Bloomberg / tick data; TCA extract |
| 3 | True float & overhang (§2.3) | EDINET pull |
| 3 | Hedgeability of listed surface (§2.9) | Bloomberg option data |
| 4 | LTV ladder incl. FX axis (§2.4) | Credit/structuring terms; legal on enforcement timeline |
| 4 | Proxy-hedge tracking error (§2.10 / Backtest C) | Reuses existing decomposition |
| 5–6 | Backtest A — solved strike grids | Historical option data |
| 6–8 | Backtest B — P&L paths, attribution, bootstrap | Backtest A infrastructure |
| 7–8 | Event calendar overlay (§2.8) | ECM CB and lock-up data |
| 8+ | **Screening mode (§2.10)** | EDINET screen from Part 3 |

**Decide early: who is the primary user?** The modules serve four different audiences (see `02-DASHBOARD-SPEC.md` §4). Either pick one or build four explicit tabs.

---

## PART 5 — WORKSTREAM B: PITCH BUILD ORDER

| Step | Action | Depends on |
|---|---|---|
| 1 | Resolve Gates G1 and G2 | Part 0 |
| 2 | Resolve the crowdedness question | Coverage, league tables |
| 3 | Confirm equity is the dominant ESR risk module in live FYE26 disclosures | Research / insurance solutions |
| 4 | Build the regulatory stack table | Primary sources, Part 2.1 |
| 5 | Build the EDINET screen | Part 3 |
| 6 | Get realised margin by product | Product control |
| 7 | Build TAM bottom-up | Steps 5 + 6 |
| 8 | Gather precedent transactions | ECM, public tombstones |
| 9 | Build competitive map | League tables, coverage |
| 10 | Draft the 15-minute deck | `11-DECK-OUTLINE.md` |
| 11 | Build the appendix | Everything not in the 15 minutes |
| 12 | Rehearse the objection pre-mortem | `03-PITCH-THESIS.md` §9 |

---

## PART 6 — CONSOLIDATED OPEN QUESTIONS

| # | Question | Owner | Priority | Status |
|---|---|---|---|---|
| 1 | ESR capital credit for derivative hedges? | Insurance solutions / regulatory | **GATE** | Open |
| 2 | Constructive sale treatment of collar/PVF? | Tax counsel | **GATE** | Open |
| 3 | LSR threshold — 5% or 3% post-1 May 2026? | Japan legal | Critical | Open — sources conflict |
| 4 | 売主追加請求権 exact mechanics | Japan legal | Critical | Open |
| 5 | JPY balance sheet availability and cost | **FRM** | Critical | Open |
| 6 | Is the market crowded? | Coverage / league tables | Critical | Open |
| 7 | Enforcement timeline on a Japanese share pledge | Credit / legal | High | Open |
| 8 | Realised margin by product | Product control | High | Open |
| 9 | Equity dominant in live FYE26 ESR disclosures? | Research | High | Open |
| 10 | Borrow fee/utilisation time series | Prime | High | Open |
| 11 | Existing Japan coverage team — conflict or ally? | Coverage | High | Open |
| 12 | Type I FIEA registration status | Compliance | Medium | Open |
| 13 | FEFTA sector list vs our booking entity | Compliance | Medium | Open |
| 14 | Current IFRS adopter count among Japanese listed companies | Research | Medium | Open |
| 15 | Dividends received deduction thresholds | Tax | Medium | Open |
| 16 | Closing auction share of TSE volume (compute from tick data) | You | Medium | Open |
| 17 | Treasury share holding/disposal rules confirmation | Japan legal | Medium | Open |
| 18 | Korean inheritance tax rate for the expansion slide | Research | Low | Open |

---

## PART 7 — THE ASK (what you are requesting approval for)

Do not present "expand into Japan." Present:

| Item | Fill in |
|---|---|
| Headcount | ___ structurers, ___ coverage, ___ trader |
| Seniority mix | |
| Balance sheet allocation | ¥___ , tenor ___ |
| Single-name risk limits | Gross ___ , net ___ , concentration cap ___ |
| Tokyo booking entity | Required / not required |
| Licensing gaps | |
| Japanese-language legal & compliance capacity | |
| Resource borrowable from existing teams | |
| **Total annual cost** | ¥___ |

**Milestones to commit to:**

| Quarter | Milestone |
|---|---|
| Q1 | Three named target clients approached; EDINET screen live |
| Q2 | Pipeline of ___ names; two clients in structuring dialogue; G1 resolved and documented |
| Q3 | **First mandate signed** |
| Q4 | First trade closed; second mandate in documentation |

---

## PART 8 — TIMELINE

| Week | Focus |
|---|---|
| **1** | Gates G1, G2. FRM meeting. Legal request submitted as one package |
| **2** | Prime and TCA data requests. Start EDINET pull. Crowdedness check |
| **3** | EDINET screen build. Dashboard modules 1–3 |
| **4** | Product control margin data. TAM first pass. Dashboard LTV ladder |
| **5** | Precedent transactions. Competitive map. Backtest A |
| **6** | Deck v1. Backtest B |
| **7** | Deck v2 + appendix. Rehearse |
| **8** | Rehearse objections. Final data refresh (**all numbers move monthly — re-pull**) |
