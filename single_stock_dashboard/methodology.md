# Methodology

Definitions and conventions used by the dashboard. All windows are in
trading days. Configuration lives in `config/settings.yaml`.

## Price adjustment convention

Prices are retrieved with `yfinance` using `auto_adjust=True`, so **Open,
High, Low and Close are all consistently adjusted** for splits and dividends.
Adjusted close is never combined with unadjusted open/high/low. Rows missing
any required OHLC input are removed (never filled). Duplicate dates are
dropped (keeping the last) and dates are sorted ascending.

## Simple returns (user-facing)

For horizon *h* ∈ {1, 3, 5, 20}:

    R(t, h) = P(t) / P(t−h) − 1

computed on adjusted close, using **overlapping** observations. Displayed as
percentages. Log returns are never shown in the return histograms.

## Yang–Zhang volatility (21d / 63d / 252d)

Per rolling window of *n* daily observations, with previous close C(t−1):

    o(t) = ln(Open(t) / Close(t−1))      overnight
    c(t) = ln(Close(t) / Open(t))        open-to-close
    u(t) = ln(High(t) / Open(t))
    d(t) = ln(Low(t) / Open(t))

    σ²_o  = Var(o), ddof = 1
    σ²_c  = Var(c), ddof = 1
    σ²_rs = mean[ u(u − c) + d(d − c) ]          (Rogers–Satchell)

    k = 0.34 / (1.34 + (n + 1)/(n − 1))
    σ²_YZ = σ²_o + k·σ²_c + (1 − k)·σ²_rs

Annualized as √(252 · σ²_YZ). A window is unavailable (NaN) until it has *n*
complete OHLC observations each with a valid previous close; volatility is
never forward-filled. The 252d series additionally requires at least 300
price observations in total. Implementation is validated against a
separately coded loop-based reference, constant-price and missing-open edge
cases (`tests/test_yang_zhang.py`).

## 30-day realized volatility and spread

    RV30(t) = StdDev(r(t−29..t)) · √252

where r are **daily log returns** (used internally because volatility
aggregation is conventional and stable; the dashboard labels the output
simply as annualized 30-day realized volatility). Computed for the stock and
the benchmark on their own calendars, then:

    RVSpread30(t) = RV30_stock(t) − RV30_index(t)

on the intersection of dates.

## Benchmark mapping

Hierarchy (first match wins): sidebar manual override → `ticker_overrides` →
`exchange_map` (yfinance exchange code) → `country_map` → default `^GSPC`.
The selected index and the rule used are always displayed. Mapping is
approximate by design and must be sanity-checked for unusual listings.

## Market-model regression

Aligned daily close-to-close **simple** returns (inner join on date, NaNs
dropped), trailing 252 observations (configurable), minimum 126:

    r_stock(t) = α + β·r_index(t) + ε(t)     (OLS)

Outputs: β, R², annualized stock vol and index vol (sample std · √252).

## Systematic and idiosyncratic volatility

    σ_systematic    = |β| · σ_index,annual
    σ_idiosyncratic = StdDev(ε) · √252      (residual std, ddof = 2)

These are reported as separate metric cards and must **not** be added
linearly; variances reconcile approximately:

    σ²_stock ≈ σ²_systematic + σ²_idiosyncratic

## Student-t overlays

`scipy.stats.t.fit` (maximum likelihood) estimates degrees of freedom,
location and scale per horizon. Guardrails: minimum 100 observations; on
fitting failure the histogram is shown without an overlay plus a warning.
No winsorization; extreme observations are never removed. Histograms are
density-normalized so the fitted curve is directly comparable.

## Large absolute return events

Daily simple returns are standardized against a rolling 252-day mean and
standard deviation **shifted by one day** (the event never contributes to
its own benchmark; minimum 126 observations in the window):

    z(t) = (R(t) − μ_rolling) / σ_rolling,   flag where |z(t)| ≥ 3.0

Large moves in **either direction** qualify. The three most recent are shown
with the daily return, z-score, open-to-close return, overnight gap
(Open(t)/Close(t−1) − 1) and the 21d Yang–Zhang level at the time.

## Volatility-spike events

On the 21d Yang–Zhang series (restricted to the displayed 5-year window),
the three largest absolute changes over 3 trading days:

    Δ(t) = YZ21(t) − YZ21(t−3)

ranked by |Δ|, keeping only dates at least 5 trading days apart so one
episode is reported once, displayed newest first. Note a large *decline* can
be mechanical (a prior shock rolling out of the 21-day window); the AI
prompt flags this explicitly.

## Ownership split

Institutional and insider percentages from Yahoo (`heldPercentInstitutions`,
`heldPercentInsiders`); retail/other is the residual, floored at zero when
Yahoo's figures sum above 100%.

## Comparables IV term structure

For AI-proposed comp tickers (validated against a strict ticker pattern
before any request), ATM implied vol per expiry is the **median Yahoo IV of
calls and puts with strikes within ±5% of spot**, discarding placeholder
IVs (≤1% or >500%) and same-week expiries, up to 8 expiries within 400
days. Yahoo option quotes are retail-grade and possibly stale: the chart is
a level check for where the target's IV should price, not a pricing input.

## Display window

Time-series charts (Yang–Zhang, RV spread) display the trailing 5 years
(`display.chart_years`); all calculations use the full retrieved history.

## Financial-statement aliases

Row labels vary by ticker; the first matching alias wins:

- **Revenue:** Total Revenue → Operating Revenue → Revenue
- **Operating profit:** EBITDA → Normalized EBITDA → EBIT → Operating Income
  → Total Operating Income As Reported (chart legend always shows the metric
  actually used)
- **Net income:** Net Income → Net Income Common Stockholders → Net Income
  Including Noncontrolling Interests
- **Balance sheet:** see `BALANCE_SHEET_ALIASES` in
  `src/analytics/financials.py`
- **Operating cash flow:** Operating Cash Flow → Total Cash From Operating
  Activities; **Capex:** Capital Expenditure → Capital Expenditures;
  **FCF:** reported Free Cash Flow, else OCF − |capex|

## Four-period selection

Quarterly statements are preferred; annual only if quarterly is entirely
unavailable (and labelled as such). Periods are scanned newest → oldest and
kept only where **revenue is non-null and finite**, until four are found;
they are displayed oldest → newest. A period is anchored by valid revenue —
other metrics may be missing for that period and plot as gaps, never zeros.
Net income margin = NetIncome / Revenue, unavailable where revenue is zero
or missing.

## Balance-sheet reconciliation

Latest period with usable asset values. Non-current assets fall back to
Total Assets − Current Assets; non-current liabilities to Total Liabilities
− Current Liabilities (derivations are reported as fallbacks).

    A*   = CurrentAssets + NonCurrentAssets
    L&E* = CurrentLiabilities + NonCurrentLiabilities + Equity
    Difference = A* − L&E*
    Mismatch% = |Difference| / max(|A*|, |L&E*|)

Status: green ≤ 1% < amber ≤ 5% < red. These are **data-quality flags, not
accounting judgments**. If components cannot be constructed (common for
banks), reconciliation is not forced: available totals are shown with a
warning.

## Capex sign convention

Yahoo reports capex as a negative cash flow. The dashboard displays capex as
a positive outflow magnitude and keeps the raw signed value internally
(`capex_raw` row). Calculated FCF = OCF − |capex|.
