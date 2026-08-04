# Japan-Specific Hedging and Risk Concerns

This is where the pitch either earns credibility with the trading floor or loses it. Grouped into six.

---

## A. Borrow and short-sale mechanics

| Item | Detail | Implication |
|---|---|---|
| **Lendable supply concentration** | Held by trust banks (Master Trust Bank of Japan, Custody Bank of Japan) and index funds. Insurers sometimes. Founders, strategic corporates, government entities and retail generally do not lend | Classify the register before assuming hedgeability |
| **Supply improves post-unwind** | When cross-holdings are sold, shares move from non-lending hands into lending hands | **Borrow gets better after the unwind, worse before it. Time the hedge accordingly** |
| **Uptick rule** | Japan applies a price restriction on short sales when a stock has fallen 10%+ from the previous close — you cannot short below the last price `[VERIFY current rule with compliance]` | **Bites exactly when you most need to hedge a falling collar** |
| **Short-sale position reporting** | Positions ≥0.5% of shares outstanding must be reported to the exchange and are published | **Your hedge becomes public information** |
| **Naked short selling prohibited** | Borrow must be arranged | **Pre-arranged locate is a hard gate on any structure with a short leg** |
| **Recall risk around AGM season** | June concentration, when lenders pull stock to vote | Structure maturities around it |
| **BOJ ETF float suppression** | BOJ is a permanent non-economic holder of ~7% of the market | Effective float below screened float in index-heavy names |

**Sources:** JPX short-selling statistics — https://www.jpx.co.jp/english/markets/statistics-equities/short-selling/ ; JSF — https://www.jsf.co.jp/

---

## B. Disclosure and threshold traps

Full treatment in `08-DISCLOSURE-REGIME.md`. Summary of what bites a hedging desk:

| Trap | Mechanic | Why it matters to you |
|---|---|---|
| **Large shareholding report (大量保有報告書)** | Filing within 5 business days of crossing the threshold; further filings on 1%+ changes. **Threshold: 5% — but `[VERIFY]`, sources conflict on whether it moved to 3% on 1 May 2026** | **The calculation can capture shares deliverable under derivatives and pledged shares** — so your hedge or your collateral can trigger a filing in your own name |
| **Cash-settled derivatives now in scope** | From 1 May 2026, "holder" includes holders of equity derivatives including cash-settled, where held for specified purposes | Changes how you and the client are aggregated |
| **TOB threshold** | Lowered from one-third to **30%** effective 1 May 2026, and now captures acquisitions through **any** transaction type, on- or off-market. Rapid Buy-Up Rule abolished | A structured accumulation can trip mandatory tender offer obligations |
| **Off-market self-purchase** | Triggers 売主追加請求権 | See `04-ACCOUNTING.md` §2.1 — this is the pitch pivot |
| **FEFTA** | Restricted sectors (defence, nuclear, cyber, telecom, semiconductors, some infrastructure) require prior notification for foreign investors at 1%+. March 2026 proposals expand scope to indirect acquisitions and allow deeming non-foreign investors as foreign | **If your booking entity is foreign, a delta hedge in a restricted name can become a regulatory event. Clear this before you pitch, not after** |

**[ASK: Japan legal / compliance]** — map every threshold per structure, per booking entity. Not per desk.

---

## C. Buyback execution mechanics

| Item | Detail | Structuring implication |
|---|---|---|
| **ToSTNeT-3** | Off-hours facility; **executes at the previous day's closing price, no discount permitted**; defined morning order window; pro-rata if oversubscribed | **You cannot buy the block at a negotiated discount the way you would elsewhere.** Constrains any ASR-style structure — and is itself a reason clients need a specialist |
| **Daily volume caps** | On own-share purchases during auction hours | Limits the pace of program execution |
| **Blackout periods** | Around material information and results | **The issuer's insider window constrains the timing of your hedge, not just theirs** |
| **Distributable amount (分配可能額)** | Companies Act cap on total buyback capacity, shared with dividends | A real limit on how large a structure can be |
| **Monthly execution disclosure** | Required to TDnet | You can track authorisation vs execution — useful, and it means your activity is visible |

---

## D. Market microstructure

| Item | Detail | Why it matters |
|---|---|---|
| **Price limits (値幅制限) and special quotes (特別気配)** | A name can be limit-up or limit-down and effectively untradeable for a full session | **Your delta hedge is unexecutable precisely on gap days.** This is a genuine, quantifiable difference from US/European hedging — model it in the gap panel and charge for it |
| **Closing auction dominance** | A large share of daily volume prints in the closing auction | Your hedge is auction-dependent. Index rebalance days are simultaneously your best and most dangerous liquidity |
| **Tick sizes and board lots (100 shares)** | Constrain fine delta adjustment in high-priced names | Rounding error becomes real at size |
| **Holiday calendar mismatch** | Golden Week, Obon, New Year — multi-day closures while the US and Europe trade | **You carry unhedged gap risk across them. Quantify it — it is a real premium you should be charging** |
| **Thin single-stock listed options** | In most names you are the entire book | Constrains listed-market hedging, but is also a pitch point: you supply what the listed market cannot |

---

## E. Dividends, financing, and tax

| Item | Detail | Implication |
|---|---|---|
| **March / September fiscal concentration** | Dividend risk bunches into two ex-dates per year | **A 12-month forward has essentially binary dividend exposure at two points, not smooth exposure.** Price accordingly |
| **Dividend policy is rising** | Under the same capital-efficiency pressure driving your thesis. Buybacks + dividends reached ¥32trn in FY2024 | **Historical dividend forecasts systematically under-predict. Your own thesis creates a directional bias in your dividend risk.** Say this out loud in the pitch — it shows you have thought it through |
| **Withholding tax** | On dividends for a foreign hedging entity; treaty position matters | Materially changes the economics of a synthetic long |
| **JPY funding** | Repo and GC levels; cost of JPY balance sheet post-normalisation | **[ASK: FRM]** — confirm you can book JPY balance sheet locally, or the financing pitch is theoretical |
| **Consumption tax / stamp duty** | Treatment of derivative vs cash settlement | `[VERIFY: tax]` |
| **Constructive sale** | Whether a collar or PVF is treated as a disposal for Japanese tax | **[ASK: tax counsel] — thesis-critical.** See `04-ACCOUNTING.md` §4.1 |

---

## F. Credit — these are loans, not trades

Collar financings and margin loans go through credit committee. This is frequently under-treated in a markets pitch and its absence is noticed.

| Item | Question |
|---|---|
| **Who is the borrower?** | Often an SPV or holdco with no operating cash flow. **Your only recourse is the shares** |
| **Recovery** | Not the collateral value — the collateral value **after a liquidation you may not be able to execute** |
| **Pledge structure** | Legal pledge vs title transfer. **Huge difference in how fast you can sell** |
| **Perfection** | Is the security interest properly perfected under Japanese law? |
| **Enforcement timeline** | **[ASK: Japan legal] — if it is 18 months, every assumption in the LTV ladder is wrong** |
| **Disclosure on enforcement** | Does enforcing the pledge trigger a filing obligation? |
| **Internal treatment** | Ratings, provisioning, RWA. **[ASK: credit / FRM]** |
| **Cross-default** | Terms and triggers |
| **Cure period** | How many days does the borrower have to post before enforcement? |

---

## G. FX

Not the SES core, but three places it belongs. See `04-ACCOUNTING.md` §5 for detail.

1. **Reporting currency mismatch** — a ¥50bn structure carries currency P&L whether or not anyone hedges it
2. **Financing leg currency** — **a USD loan against JPY collateral means LTV moves on USDJPY as well as on the stock.** A 10% yen move can breach the margin trigger with the equity flat. **This is the second axis on the LTV ladder**
3. **Cross-border clients** — a foreign sponsor holding a Japanese stake may want the FX bundled. Quanto or composite structures are an FX desk cross-sell

---

## H. Rates — BOJ policy is a live risk, not background

The financing thesis exists because JPY rates left zero. BOJ ended negative rates March 2024 and has been normalising.

Rate moves hit **three things simultaneously**: the financing leg spread, the forward pricing, and the dividend-vs-rates tradeoff in long-dated structures.

**[ASK: FRM]** — full question list in `09-ACTION-PLAN.md`.

---

## I. Concentration and warehousing

| Item | Question |
|---|---|
| **Single-name limit** | What is the cap, gross and net? |
| **Sector concentration** | Cross-holdings cluster by keiretsu and sector — a portfolio of these is not diversified |
| **Correlated unwind risk** | If several cross-holders sell at once (as in the Honda precedent), your positions correlate exactly when liquidity is worst |
| **Vega concentration** | Multi-tranche maturities exist partly to prevent a single roll date concentrating your vega |
| **Warehousing period** | How long can you hold before laying off? Drives the syndication decision |
