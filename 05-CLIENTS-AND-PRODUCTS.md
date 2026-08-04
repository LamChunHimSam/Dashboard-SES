# Client Segments and Product Map

---

## 0. The framing correction that matters most

**SES is not the crossing agent.**

If the client just wants out, that is cash / high-touch or an ECM block. If it is a control transaction, it is IBD/M&A or a sponsor. **Pitching flow that belongs to another desk is how you lose the room** — the Head of Markets will spot it instantly.

> **SES wins where the client cannot or will not sell** — because of accounting, tax, disclosure, control, timing, or capital.
>
> **That constraint is the entire franchise. Structure the product slide around constraints, not assets.**

Note also: **ELNs are not the SES core.** Equity-linked notes are a flow/retail product. What belongs here is bespoke — collar financings, prepaid variable forwards, exchangeables into a *different* issuer's stock, structured buybacks, syndicated risk transfer.

---

## 1. Segment overview

| # | Segment | Core constraint | Crowdedness | Priority |
|---|---|---|---|---|
| 1 | **Life insurers under ESR** | Capital charge on listed equity, not desire to sell | Likely low `[VERIFY]` | **Lead** |
| 2 | Non-life insurers + their counterparties | Public dated deadline; J-GAAP gain timing | Likely high on insurer side | Pitch the **issuers**, not the insurers |
| 3 | Megabanks + corporate borrowers | Larger pool, softer deadlines | Medium | Medium |
| 4 | **Parent companies with listed subsidiaries** | Structural conflict; activist and takeover pressure | Fragmented | **Secondary lead** |
| 5 | Founders / family holdcos | Cannot sell — signalling, control, tax, lock-up | Low | High margin, low notional |
| 6 | Sponsors with residual listed stakes | Lock-up plus fund clock | Medium | Lumpy but repeatable |
| 7 | Activist targets | Need defensive capacity fast | Low | Opportunistic |

---

## 2. Segment 1 — Life insurers under ESR (LEAD)

**Names:** Nippon Life, Dai-ichi Life, Meiji Yasuda, Sumitomo Life, Japan Post Insurance. Mid-tier: Fukoku, Asahi, Taiyo, Daido.

**Constraint.** Does not want to sell — relationships, dividend income, and some are IFRS/FVOCI so there is no P&L benefit. Wants the **capital charge** down. The hedge must be recognised as risk mitigation under J-ICS, not merely economically effective.

**Why they're the best target:**
- Equity was the largest risk module in FSA field testing
- Far larger equity books than non-life
- The problem is *prudential*, not political — no deadline theatre, just capital
- **They already transact on capital optimisation** — asset-intensive reinsurance is being used for exactly this transition, which proves they will do a capital trade. Equity hedging is the same trade in a different asset class
- Nobody has framed this as a derivatives conversation

**Structures:**

| Structure | Why it fits |
|---|---|
| **Portfolio-level put or put spread on a basket** of their top holdings, cash-settled, 1–3y | The capital charge is portfolio-level, not name-level. They hold hundreds of positions — a name-by-name pitch misreads the problem |
| **Ratio put spread** (e.g. long 1× 95% put, short 2× 80% put) | **The single most elegant trade in the pitch.** The capital charge is calibrated to a defined stress magnitude, so you tune the payoff to bite exactly where the stress bites, rather than paying for tail you get no capital credit for. **The capital regime defines the strike** |
| **Collar with call overwriting** | Funded by an equity risk premium they are not being compensated for anyway |
| **Multi-tranche laddered maturities** (1y / 2y / 3y) | ESR relief does not cliff at a single expiry, and they are not rolling the whole book into one vol print |
| **Contingent / knock-in protection** | Priced off the same stress threshold |

**[ASK — THESIS-CRITICAL]** Does the FSA give capital credit for a derivative hedge, on what terms — basis risk, maturity mismatch, counterparty rating, rollover risk? Most economic-capital regimes haircut hedges with residual maturity under one year and for basis. **If "no credit," this segment collapses to a pure economic hedge and the lead moves to Segment 4.**

---

## 3. Segment 2 — Non-life insurers and the issuers absorbing their supply

**Names (sellers):** Tokio Marine, MS&AD (Mitsui Sumitomo, Aioi Nissay Dowa), Sompo.

**Constraint (seller side).** J-GAAP, so they *want* the realised gain — timing it into the right fiscal year matters enormously. The deadline is public, so the market front-runs them.

**Structures for the seller:**

| Structure | Why |
|---|---|
| **Deferred-delivery forward / prepaid variable forward** | Fixes economics now, settles into the desired fiscal period. **Solves the earnings-timing problem a spot block cannot** |
| **VWAP-guaranteed or discount-to-VWAP disposal** over a defined window, with a floor | Certainty of average, protection against the window going against them |
| **Accelerated disposal with an upside participation tail** | Politically easier to explain to the issuer whose shares they're dumping |

**Structures for the issuer absorbing it — this is your differentiated seat:**

| Structure | Why |
|---|---|
| **Accelerated Share Repurchase (ASR)**, adapted to Japanese mechanics | The workhorse, and **underused in Japan relative to the US**. Bank delivers shares up front, unwinds over time, settles on a discount to average |
| **Structured buyback with a discount to VWAP** over the program window | The issuer's alternative is a 12-month drip at market. You offer a guaranteed discount |
| **Put overwriting on own stock** | Issuer sells puts, collects premium, buys stock cheaper if assigned. **[ASK: legal]** on Companies Act treatment |
| **Collar around the buyback program** | Protects against the stock running away mid-execution |

**Recommendation: do not lead with the non-life insurers.** The deadlines are so public that it is the first thing everyone pitches, and a Head of Markets has heard it. **Lead with the counterparties** — build their names from the insurers' own yuho disclosures of top holdings.

**Precedent to cite:** the Honda secondary — ten financial institutions (incl. Tokio Marine, Sompo, two MS&AD units, MUFG, Mizuho) selling ¥535bn including over-allotment, ~300 million shares. A public, citable example of a coordinated multi-seller unwind, and evidence that these arrive as **multi-seller blocks**, not single disposals.

---

## 4. Segment 3 — Megabanks and their corporate borrowers

MUFG, SMFG, Mizuho. Larger aggregate pools, softer deadlines, and the twist that they are your competitors in some products and clients in others. Reduction targets are in their mid-term plans.

Same product set as Segment 2, but longer sales cycle and more competitive.

---

## 5. Segment 4 — Parent companies with listed subsidiaries (SECONDARY LEAD)

**Universe:** **212 parent-child listings** as of 2025, down from 285 in 2020 — versus 178 in Europe and 59 in the US (Jefferies). Driven by activist campaigns, exchange demands, and hostile takeover risk. Foreign investors have explicitly identified listed subsidiaries as the next target.

> **This is a finite, enumerable list of 212 names. You can build the target universe in a day.**

Each name resolves into one of two opposite trades:

### Parent buying in the minority

| Structure | Why |
|---|---|
| **Acquisition financing collateralised by the existing stake** | They already own 55%; they are borrowing against it to buy the other 45% |
| **Pre-hedge of the tender consideration** | If there is a share component |
| **Deal-contingent structures** | Note: deal-contingent is a credit committee conversation, not a trading one |

### Parent selling down

| Structure | Why |
|---|---|
| **Staged disposal with a floor** | Sell 10% now, hedge the residual 45%, sell over three years |
| **Exchangeable bond into the subsidiary stake** | Issuer is the parent, underlying is the sub. **Bespoke, not vanilla ELN** — exactly the SES seat: you structure the embedded option, warehouse the vol, hedge the residual |
| **Margin loan against the retained stake** | Funds the parent's own buyback — recycling the sub's value into the parent's capital efficiency story |

**Precedent:** NTT's ¥40bn+ tender for NTT Docomo minorities (2020); NTT Data Group take-private; Hitachi's simultaneous acquisition and divestment of listed subsidiaries; Sony Financial Holdings.

---

## 6. Segment 5 — Founders, family holdcos, post-IPO Growth names

**Constraint.** Cannot sell — signalling, control, lock-up, tax. Needs liquidity or diversification.

**This is where the specific structuring terms live.**

| Structure | Typical shape | When to use |
|---|---|---|
| **Fully-funded collar financing** — the flagship | 3–5y; put 85–90%; call struck for zero-cost or better; **LTV 60–80% *because* the put is there**, versus 40–50% unhedged | Default pitch. **The put is what buys the LTV — that is the sales line** |
| **Margin loan, no collar** | LTV 35–50%, cheaper, client keeps full upside | Client wants liquidity but refuses to cap upside. **The LTV ladder is the pricing tool here** |
| **Ratio collar** | Sell more calls than puts bought | Net premium or a much higher call strike, at the cost of leveraged upside give-up above a threshold. Use when the client is genuinely indifferent above a level ("I'd never sell above ¥X anyway") |
| **Multi-tranche** | Split into 3–4 tranches, staggered maturities and strikes | **Always pitch this above a few hundred million.** Three reasons: avoids a single roll date concentrating your vega; lets the client take staged liquidity; **materially improves blended LTV because not all tranches breach at once.** It is better for both sides and makes you look like you have done it before |
| **Prepaid variable forward (PVF)** | Cash up front, variable share delivery at maturity | Economically a collar plus loan, but a single instrument — **tax and accounting treatment differs meaningfully** from the two-legged version. Keep both on the shelf and let the client's advisors choose |
| **Syndicated collar / club structure** | Lead and retain a piece, distribute the rest | For stakes too large for one balance sheet. **Say this explicitly in the deck** — it is how you win large mandates without proportionate balance sheet, and Heads of Markets like hearing it |

**On quoting terms:** do **not** put a rate card in the deck. Put a **range and the drivers** — LTV as a function of borrow availability, option liquidity, days-to-liquidate, and collateral quality. All of those come off the dashboard.

> **That is how the dashboard earns its slide: it is not decoration, it is the pricing engine.**

---

## 7. Segment 6 — Sponsors with residual listed stakes

**Names:** Bain, KKR, Carlyle, Advantage Partners, Japan Industrial Partners, Integral, Polaris.

**Constraint.** Lock-up plus a fund clock. Must sit unhedged through the lock-up.

| Structure | Why |
|---|---|
| **Cash-settled hedge during lock-up**, unwound at expiry | Protects value they cannot realise |
| **Put spread collar** | Cheaper than a full collar; accepts tail risk the sponsor can live with over a defined period |
| **Forward sale settling post-lock-up** | Locks economics, defers delivery |
| **Financing against the stake** | Accelerates distributions to LPs — a genuine pain point given fund clocks |

---

## 8. Segment 7 — Activist targets needing defensive capacity

| Structure | Why |
|---|---|
| **Standby accelerated buyback capacity** | Pre-agreed facility they can draw when a campaign lands |
| **Balance sheet financing for a defensive buyback** | Without depleting cash |

**Caution:** this shades into takeover-defence territory, which METI's guidelines have deliberately made harder. **Pitch it as capital efficiency, not defence**, or you will get a compliance question you cannot answer. See `03-PITCH-THESIS.md` §11.

**Origination edge:** the documented activist target profile (low PBR, low leverage, high cash-to-assets, low financial-institution ownership, high foreign institutional concentration) is a screen you can run — see `02-DASHBOARD-SPEC.md` §2.10. **Approach them before the campaign.**

---

## 9. Why we are uniquely the provider — be specific, not generic

- **We warehouse idiosyncratic single-name risk.** Show the dashboard here — this is where it earns its slide
- **We have JPY balance sheet and can hold the financing leg** `[VERIFY with FRM]`
- **We have prime and borrow to hedge names the listed market cannot** — Japanese single-stock listed options are thin; in most names you *are* the market
- **We price dividend and borrow risk explicitly rather than refusing it** — and the backtests are the evidence
- **We are the necessary intermediary** on any cross-holder takeout because of 売主追加請求権 — see `04-ACCOUNTING.md` §2.1
- **Global network** for outbound cross-border, and distribution of Japanese risk to a global investor base

---

## 10. The one-flow-two-fees diagram

Draw this. It is the economic heart of the pitch.

```
   CROSS-HOLDER                                        ISSUER
   (insurer / bank / corporate)                        (the held company)
        |                                                   ^
        | must sell (regulatory deadline)                   | must buy
        | wants HIGH price + fiscal-year timing             | wants LOW price
        | J-GAAP: books the gain                            | buyback program running
        | IFRS/FVOCI: books nothing                         | capped by 分配可能額
        |                                                   |
        v                                                   |
        +-------------->  [ SES DESK ]  --------------------+
                              |
              Fee 1: monetisation / disposal structure
              Fee 2: buyback execution / ASR structure
              Plus: warehousing the residual risk in between
              Plus: 売主追加請求権 means they legally cannot
                    just trade with each other directly
```

**Opposed on price. Aligned on certainty. Both pay for certainty. That is the margin.**
