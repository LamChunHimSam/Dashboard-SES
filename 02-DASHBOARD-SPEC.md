# Dashboard Build Specification

**Note:** the dashboard is **not** Japan-specific. It is a general single-name tool. Japan-specific notes are marked `[JP]` and should be optional overlays, not hardcoded assumptions.

---

## 0. What exists today (baseline)

Fundamental data; ratios; 4-period balance sheet and income statement; price data; short interest time series; days-to-cover time series; Yang-Zhang volatility time series; close-to-close realised vol spread vs benchmark index; idiosyncratic/systematic risk and variance decomposition with R²; return distributions over 1/3/5/20-day windows; ownership structure; qualitative news attribution for large drawdowns, gaps, vol changes and short interest trends; separate comparables section plotting skew across liquid names.

**Diagnosis:** this is a *risk description* tool. What a desk trades on is **capacity, cost, and path**. Everything below fills that gap.

---

## 1. Priority order

Build in this order. Each earns its place with a specific trader question it answers.

| # | Module | Question it answers | Effort |
|---|---|---|---|
| 1 | Borrow & lendable supply | "Can I hedge this at all?" | Low (once data secured) |
| 2 | Execution capacity | "How fast can I get out and at what cost?" | Medium |
| 3 | True float & overhang map | "Who else could sell, and when?" | Medium |
| 4 | LTV ladder | "Where do we margin-call and can we liquidate in time?" | Medium |
| 5 | Gap & jump statistics | "What happens when I can't hedge?" | Low (you have OHLC) |
| 6 | Structure backtests | "What does this trade actually do?" | High |
| 7 | Event calendar overlay | "What's coming that moves this?" | Medium |
| 8 | Hedgeability of listed surface | "Is there an options market or am I it?" | Low |
| 9 | Proxy-hedge tracking error | "Can I warehouse the residual?" | Low (reuses existing decomposition) |
| 10 | **Screening mode** | "Which names should we be calling on?" | High — but highest strategic value |

Module 10 is what converts this from an analytic into an origination engine, and it is the reason the dashboard belongs in the pitch.

---

## 2. Module specifications

### 2.1 Borrow and lendable supply

Short interest and DTC tell you what happened. **Borrow tells you what you can do.** A collar you cannot hedge is not a product.

**Fields:**
- Indicative borrow fee (bps), daily time series
- GC vs special flag
- Utilisation % (borrowed / lendable)
- Lendable balance
- Hard-to-borrow flag and history
- Recall events

**Sources:**
- **[ASK: Prime / stock loan desk]** — ask for a *daily extract*, not a spot number. The time series is the point: a name at 40bps and 15% utilisation is a different product from the same name at 300bps and 85%.
- S&P Global Market Intelligence Securities Finance (ex-IHS Markit) — https://www.spglobal.com/market-intelligence/
- DataLend — https://www.datalend.com/
- Bloomberg has partial coverage
- `[JP]` JSF publishes margin loan and borrow balances daily — https://www.jsf.co.jp/
- `[JP]` JPX publishes short-selling balances by name — https://www.jpx.co.jp/english/markets/statistics-equities/short-selling/

**Fallback if prime won't provide a feed — lendable supply proxy from the register:**

Classify holders by lending propensity. Trust banks (Master Trust Bank of Japan, Custody Bank of Japan), index funds, and foreign institutions lend. Insurers sometimes. Founders, strategic corporates, government entities and retail generally don't.

$$\text{Lendable}_{\text{est}} \approx \sum_j w_j \cdot \text{Shares}_j$$

with $w_j$ a calibrated propensity per holder type. Crude, but it tells you whether a 5% block is hedgeable before anyone wastes time.

`[JP]` **Extra input:** BOJ ETF holdings suppress effective float in index-heavy names. The BOJ is a permanent non-economic holder — see `03-PITCH-THESIS.md` §7. Flag names with high BOJ index exposure.

---

### 2.2 Execution capacity

**Fields:**
- ADV (20d, 60d, 250d)
- Participation curves — implied days-to-exit at 10 / 15 / 20% ADV
- Closing auction share of daily volume
- Off-exchange volume share
- Tick size and board lot constraints
- Historical slippage vs VWAP for prints of comparable size

**Output line:** *"We can move X shares in Y days at Z bps of impact."*

**Sources:**
- ADV and volume profile: Bloomberg (`VWAP`, `TACT`) or exchange tick data. **Auction share must be computed yourself** from timestamped volume — nobody hands it to you clean.
- **[ASK: cash execution / TCA team]** for their slippage extract. This is a favour, not a feed. Frame it as "I'm building something that will make your prints look better."
- `[JP]` Closing auction is a large share of daily volume on TSE (frequently 25–35%), which changes unwind design entirely. `[VERIFY]` the current figure from your own tick data rather than quoting a rule of thumb.

---

### 2.3 True float and overhang map

Two panels.

**Panel A — true float.** Strip out treasury shares, cross-holdings, insider stakes, strategic corporate stakes, and government/central bank holdings from shares outstanding.

> **Warning:** Bloomberg free float is often stale or wrong on cross-holdings. For any name you would actually trade, verify against filings.

**Panel B — overhang map.** Who else could sell, how much, and what would trigger them. Rank holders by (size × probability of selling × proximity of trigger).

**Sources:**
- `[JP]` **EDINET / yuho, 株式の保有状況 section** — https://disclosure2.edinet-fsa.go.jp/ — every company discloses its own policy shareholdings by issuer name, share count, book value, market value, and stated purpose. **This is the richest free dataset in the entire project.** See `09-ACTION-PLAN.md` for the scrape plan.
- `[JP]` Large shareholding reports (大量保有報告書) on EDINET
- US: 13D/13G/13F via EDGAR — https://www.sec.gov/edgar
- Bloomberg `HDS` for the register
- Treasury share count: annual report / yuho

---

### 2.4 LTV ladder

**What it is.** A large part of SES revenue is financing against a concentrated stake — a founder, family holdco, or corporate posts shares as collateral and you lend against them. You are long credit risk collateralised by a single volatile equity. LTV = loan / collateral value.

The ladder answers: **at what price do we margin-call, and can we actually liquidate before we're underwater?**

**Layout — one row per stress:**

| Spot shock | Collateral value | LTV | Status | Days to liquidate at 15% ADV | Est. liquidation cost |
|---|---|---|---|---|---|
| 0% | ¥100bn | 50% | OK | 6 | 80bps |
| −20% | ¥80bn | 62.5% | Warning | 8 | 150bps |
| −35% | ¥65bn | 77% | **Margin call** | 11 | 300bps |
| −50% | ¥50bn | 100% | **Underwater** | 15+ | 600bps+ |

**Mechanics:**

$$\text{LTV}(s) = \frac{L}{V_0(1+s)}$$

So a 50% initial LTV breaches an 80% trigger at $s = -37.5\%$.

$$\text{Liquidation window (days)} = \frac{\text{Shares pledged}}{\alpha \cdot \text{ADV}}, \quad \alpha \approx 0.10\text{–}0.20$$

**Honest version stresses two things the naive version misses:**
1. **ADV falls in a crisis for illiquid names**, even as it spikes in large caps. Don't assume constant ADV.
2. **The price can gap through your trigger overnight.** Overlay the expected gap size at the trigger level from the jump distribution in §2.5. This is where the gap panel earns its keep.

**Add a second axis: FX.** If the loan is in USD and collateral is in JPY, LTV moves on USDJPY as well as on the stock. A 10% yen move blows through the margin trigger with the equity flat. Two-dimensional ladder: spot shock × FX shock.

**Data to request:**
- **[ASK: structuring / credit]** — current and proposed LTV, margin trigger levels, cure period, cross-default terms, and whether the pledge is legally a pledge or a title transfer (huge difference in enforcement speed)
- **[ASK: legal / compliance]** — whether the pledge is perfected, share transfer restrictions, whether enforcement triggers a disclosure obligation
- **[ASK: prime]** — whether you can pre-hedge by shorting, or whether you depend entirely on liquidating collateral
- **[ASK: risk]** — internal haircut methodology, so the ladder speaks their language
- `[VERIFY]` **[ASK: legal]** enforcement timeline on a Japanese share pledge. If it is 18 months, every assumption in this ladder is wrong.

**Output line for the trader:** *"At −35% we call; at 15% ADV we need 11 days to exit; historical worst 11-day drawdown conditional on a −35% move is a further −22%; therefore 50% LTV is too generous — 40%, or we need a put."*

That last sentence is why this panel sells a collar.

---

### 2.5 Gap and jump statistics

You already have OHLC, so this is cheap.

- Count and size distribution of overnight gaps > 5% / 10%
- Earnings-day realised move vs implied move
- IV−RV carry over time
- `[JP]` **Limit-up / limit-down days** — 値幅制限 and 特別気配. On these days the stock is effectively untradeable and **your delta hedge is unexecutable precisely when you need it.** This is a genuine, quantifiable difference from US/European hedging and belongs in the pitch as a priced risk, not a caveat.

Same information a variance model would produce, in a form nobody argues with.

---

### 2.6 Structure backtests

The desk dislikes GARCH, HAR, SABR and similar. **The fix is not to model volatility — replay it.** Three distinct backtests for three audiences.

#### Backtest A — "What could the client have gotten?" (pitch tool)

Fix a **rule**, not a price. Example: *3-month, zero-premium, put at 90% of spot, call struck to make premium zero, no dividend protection.* Roll monthly over 8–10 years.

**Output: the time series and distribution of the solved call strike.**

- Median call strike: e.g. 112%
- 10th percentile: 106%
- 90th percentile: 121%
- Today: 109%

That chart is the client slide: *"Historically this structure let you keep upside to +12% on average; today's market gives +9%; here's why."* It answers "is now a good time" without saying the word "model."

**Run the full grid:** tenor 3m/6m/12m × put strike 85/90/95 × div-protected or not × cash or physical settlement. Salespeople use matrices.

**Dividend protection:** run both ways. The gap between the two solved call strikes **is the price of dividend risk**, expressed in strike points rather than Greeks. Same trick for borrow: run at today's borrow vs stressed borrow; the strike difference is what you charge for borrow risk.

#### Backtest B — "What does the desk make, and what's the worst path?" (trader tool)

Replay the hedged position. **Decompose, don't report a single number:**

$$\Pi = \underbrace{\Pi_{\text{gamma/theta}}}_{\text{IV vs RV}} + \underbrace{\Pi_{\text{skew}}}_{\text{smile roll \& vanna}} + \underbrace{\Pi_{\text{div}}}_{\text{dividend surprises}} + \underbrace{\Pi_{\text{borrow}}}_{\text{fee drift}} + \underbrace{\Pi_{\text{slippage}}}_{\text{rehedge cost}}$$

The dominant term for a delta-hedged short vol position:

$$\Pi_{\text{gamma/theta}} \approx \frac{1}{2}\int_0^T \Gamma_t S_t^2 \left(\sigma_{\text{imp}}^2 - \sigma_{\text{real},t}^2\right) dt$$

You never show the desk that integral. You show them that it is **path-dependent** — which is the honest answer to the objection — by reporting paths instead of averages.

**Five outputs:**
1. **Every trade's cumulative P&L path**, overlaid in faint grey, with the five worst in red. Traders read this instantly.
2. **Histogram of terminal P&L in bps of notional.** Not a mean.
3. **Max intra-trade drawdown distribution.** This sizes the position, not the expected value.
4. **Attribution bar chart** for the average trade — gamma vs skew vs div vs borrow. Tells the desk *which risk they are actually paid for.*
5. **Rehedge frequency sensitivity** — daily close, twice daily, 1% band. The spread is the real transaction cost, and it's usually shockingly wide in a gappy name.

#### Handling the regime problem

Three fixes, none academic:

**(i) Condition, don't average.** Bucket every historical entry by state at inception: implied vol tercile, IV−RV spread tercile, borrow regime, index level vs 200d. Report P&L per bucket. The trader's question is never "what's the average" — it's *"when it looked like it does today, what happened?"* Build an **analogue set**: the 15–25 historical entries whose conditions most resemble today, and plot those paths specifically. Macro traders already think this way, so it lands.

**(ii) Report in vol points, not currency.** Realised vol over the trade's life minus implied at inception. "We sold at 28, it realised 22, we made 6 vol points" survives a regime change. "We made ¥400m" does not.

**(iii) Block-bootstrap the paths.** Resample historical returns in ~10-day blocks to preserve volatility clustering, re-run the hedge 1,000 times per trade. Gives a distribution of outcomes *for the same entry conditions*, separating "this structure is good" from "we got lucky in 2013." No parameter estimation, no explaining coefficients. Just the desk's own data reshuffled — which is why they accept it.

#### Backtest C — "Does the hedge work?" (risk tool)

Replay the proxy hedge: hold the single name, hedge with index futures or a sector basket at rolling beta. Report realised tracking error, worst month, beta instability. Tells you whether you can warehouse the residual or must lay it off. Directly reuses the existing idio/systematic decomposition, run forward as P&L rather than backward as attribution.

---

### 2.7 Skew metrics — pick one primary and be consistent

| Metric | Role | Why |
|---|---|---|
| **25-delta risk reversal** $\sigma_{25P}-\sigma_{25C}$ | **Primary** | Delta space is self-normalising across vol regimes. A 10%-moneyness strike is a completely different option at 20 vol vs 60 vol, so fixed-moneyness skew is contaminated by the vol level |
| **90/110 moneyness spread** | Secondary | That's where structures actually strike, and salespeople think in percentages |
| **RR / $\sigma_{ATM}$** | Third line | Lets you compare a 15-vol name against a 60-vol name honestly |

**For the comparables section:** plot 25d RR against ADV or market cap across the liquid comp set. **The outliers are the trade idea.**

---

### 2.8 Event calendar overlay

- Earnings, ex-dividend dates
- Index reviews — `[JP]` TOPIX free-float weight reviews, Nikkei 225 reviews, MSCI/FTSE review calendars
- Lock-up expiries
- CB conversion dates and call/put dates
- Buyback program windows and monthly execution progress
- AGM dates `[JP]` — heavily concentrated in June, drives borrow recall

**Sources:**
- Earnings, dividends: Bloomberg, company IR
- **[ASK: ECM / equity-linked desk]** for the CB universe — conversion prices, call/put dates, outstanding. Far faster than filings.
- **[ASK: ECM syndicate]** for the lock-up calendar
- `[JP]` Buyback announcements and **monthly execution disclosure**: TDnet — https://www.release.tdnet.info/. Japanese issuers must report repurchase progress monthly, so you can track authorisation vs execution name by name. Aggregators: IR Bank (https://irbank.net/), Kabutan (https://kabutan.jp/)
- Index events: JPX for TOPIX (https://www.jpx.co.jp/english/), Nikkei Indexes (https://indexes.nikkei.co.jp/en/), MSCI and FTSE Russell review calendars

**Why it matters:** index events are a large share of the alpha in a cross-holding unwind. When a strategic holder sells, float weight rises and passive demand follows.

---

### 2.9 Hedgeability of the listed surface

- Open interest by strike and expiry
- Listed IV vs your mark
- Maximum size executable before you are the entire book

`[JP]` Japanese single-stock listed options are thin. In most names you *are* the market — which is itself a pitch point: you supply what the listed market cannot. JPX publishes equity option OI: https://www.jpx.co.jp/english/markets/derivatives/

Pairs directly with the existing skew comparables section. Combine into a single "hedgeability" score.

---

### 2.10 Screening mode — the strategic upgrade

Flip the tool from one-name to universe-wide. Rank all of TSE Prime (or any universe) on the same fields:

- Cross-holding % of shares outstanding
- PBR, net cash / market cap
- Activist present on the register
- Borrow cost and utilisation
- Option liquidity
- Overhang concentration
- Days-to-exit at 15% ADV

`[JP]` **Add the activist-target screen.** The documented profile is: low PBR, low leverage, high cash-to-assets, low financial-institution ownership, high foreign institutional concentration (source: Japan Research Institute, May 2026 — see `10-SOURCES.md`). That screen **predicts who gets targeted next**, which lets you approach them before the campaign.

**Output:** a ranked origination pipeline. *"Here are the 40 names where forced supply meets absorption capacity, ranked."* That single deliverable is worth more than any slide of prose and is a legitimate reason to request the EDINET and Bloomberg data.

---

## 3. Consolidated sourcing table

| Field | Source | Type |
|---|---|---|
| ADV, participation, auction share | Bloomberg `VWAP`/`TACT`, exchange tick data | Vendor |
| Slippage vs VWAP | **[ASK: TCA / cash execution]** | Internal |
| Borrow fee, utilisation, lendable | **[ASK: Prime]**; S&P Global Securities Finance; DataLend; `[JP]` JSF | Internal + vendor |
| Short selling balances `[JP]` | JPX — https://www.jpx.co.jp/english/markets/statistics-equities/short-selling/ | **[PRIMARY]** |
| Treasury shares, true float | Filings — `[JP]` yuho via EDINET; US 10-K via EDGAR | **[PRIMARY]** |
| Ownership / strategic holders | Bloomberg `HDS`; `[JP]` LSR on EDINET; US 13D/G/F | **[PRIMARY]** + vendor |
| Policy shareholdings by name `[JP]` | **EDINET yuho, 株式の保有状況** — https://disclosure2.edinet-fsa.go.jp/ | **[PRIMARY]** |
| CB universe and conversion terms | **[ASK: ECM / equity-linked]**; Bloomberg | Internal + vendor |
| Buyback announcement + monthly execution `[JP]` | TDnet — https://www.release.tdnet.info/; IR Bank; Kabutan | **[PRIMARY]** |
| Lock-up expiries | Offering circular; **[ASK: ECM syndicate]** | Internal |
| Index review calendars | JPX, Nikkei Indexes, MSCI, FTSE Russell | **[PRIMARY]** |
| Listed option OI and surface | Bloomberg `OMON`, `OVDV`; JPX | Vendor + **[PRIMARY]** |
| Gaps and jumps | Your own OHLC | Have it |
| LTV terms, triggers, cure periods | **[ASK: structuring / credit / risk]** | Internal |
| Realised margin by product | **[ASK: product control]** | Internal |

---

## 4. Who is the primary user?

**Unresolved and worth deciding.** The dashboard currently tries to serve three audiences, and the modules belong to different ones:

| Module | Primary user |
|---|---|
| Backtest A (solved strikes) | **Salesperson** — client-facing |
| Backtest B (P&L paths, attribution) | **Trader** — pricing and sizing |
| Backtest C, tracking error, LTV ladder | **Risk** — book sizing and limits |
| Screening mode | **Coverage / origination** |

Either pick one and optimise, or explicitly build four tabs. Trying to serve all three in one view is why it currently reads as unfocused.
