# Japan SES Expansion — Master Pack

**Owner:** [your name]
**Created:** August 2026
**Purpose:** Two workstreams — (A) upgrading the single-name risk dashboard, (B) a 15-minute pitch to Head of Markets / CEO on expanding SES coverage of Japan clients.

This pack is designed to be self-contained. Everything discussed and agreed is captured here. You should be able to work from these files alone.

---

## File map

| File | Contents | Read when |
|---|---|---|
| `00-INDEX.md` | This file. Map, conventions, status tracker | First |
| `01-GLOSSARY.md` | Every abbreviation, Japanese term, and market term used across the pack | Keep open alongside everything else |
| `02-DASHBOARD-SPEC.md` | What to add to the dashboard, why, and how to build it — including the backtest design and LTV ladder | Workstream A |
| `03-PITCH-THESIS.md` | The backdrop, the regulatory stack, why now, the core argument | Workstream B — start here |
| `04-ACCOUNTING.md` | J-GAAP vs IFRS on cross-shareholding disposal, buyback and treasury share accounting, capital efficiency mathematics | Workstream B |
| `05-CLIENTS-AND-PRODUCTS.md` | Client segments, their constraints, and the exact structures that fit each | Workstream B |
| `06-TAM-AND-PNL.md` | Bottom-up TAM build, revenue model, assumptions to defend | Workstream B |
| `07-HEDGING-RISKS.md` | Japan-specific hedging concerns — borrow, microstructure, dividends, thresholds | Workstream B + A |
| `08-DISCLOSURE-REGIME.md` | FIEA large shareholding rules, TOB thresholds, FEFTA — including the 1 May 2026 amendments | Workstream B |
| `09-ACTION-PLAN.md` | **The step-by-step execution plan.** Every data item, where to get it, who to ask, in what order | Daily driver |
| `10-SOURCES.md` | Full reference list with URLs, primary sources, and citation conventions | When writing slides |
| `11-DECK-OUTLINE.md` | The 15-minute structure, slide by slide, plus appendix | When building slides |

---

## Conventions used in this pack

- **[VERIFY]** — a claim that needs checking before it goes in a deck. Do not present these as fact.
- **[ASK: <team>]** — an item that requires an internal conversation. Consolidated in `09-ACTION-PLAN.md`.
- **[PRIMARY]** — a primary source (regulator, exchange, statute, standard-setter). Prefer these over commentary in any slide.
- Japanese terms are given in kanji with romaji and English gloss on first use, and are all collected in `01-GLOSSARY.md`.
- Figures are as of early August 2026 unless stated. **Anything numeric should be re-pulled before presenting** — buyback and unwind numbers move monthly.

---

## The two theses in one paragraph each

**Dashboard.** The current build describes risk. What a desk trades on is capacity, cost, and path. The additions are: execution capacity (ADV, participation, auction share, slippage), borrow and lendable supply, true float and overhang, hedgeability of the listed surface, an event calendar, an LTV ladder for financing trades, gap and jump statistics, proxy-hedge tracking error, and structure backtests that replay paths rather than fit models. The single highest-value change is turning it from a one-name tool into a screening tool that ranks a universe — that converts it from an analytic into an origination engine.

**Pitch.** Japan has, for the first time, a structurally forced seller of equity and no natural cash bid to absorb it. Cross-shareholding unwinds, parent-subsidiary unwinds, record buybacks, activism, and take-privates are all driven by dated, public regulatory pressure. That is a monetisation and risk-transfer problem, not a cash execution problem — which is the definition of the SES product set. The narrowest, freshest, least-crowded entry point is **life insurers under the new ESR solvency regime**, where listed equity now carries an explicit, disclosed capital charge as of 31 March 2026.

---

## Critical open questions — these gate the whole thesis

Full list in `09-ACTION-PLAN.md`. The two that can kill it:

1. **Does the FSA grant ESR capital credit for derivative hedges?** If no, the lead segment collapses to a pure economic hedge and the thesis needs re-pointing to parent-child listings.
2. **Does Japanese tax treat a collar or prepaid variable forward as a constructive sale?** If yes, the entire hold-and-hedge argument dies.

Resolve both before building slides.

---

## De-confliction note

A prior-year intern (2025) covered Korea's mandatory treasury share cancellation. **Do not repeat it.** The Japan angle is structurally the opposite — Japan has no mandatory cancellation, so treasury shares persist as a standing inventory with optionality attached. That contrast is a differentiator, not an overlap. See `03-PITCH-THESIS.md` §1.
