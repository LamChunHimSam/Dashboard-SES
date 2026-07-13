# Single-Stock Volatility and Fundamental Risk Dashboard

A repeatable Streamlit dashboard for initial underwriting research on a listed
equity: enter a ticker and get realized-volatility analytics (Yang-Zhang
21/63/252d), return distributions with Student-t overlays, the 30-day
realized-volatility spread versus an automatically mapped benchmark index,
systematic/idiosyncratic volatility decomposition, a four-period financial
view, balance-sheet reconciliation, a cash-flow snapshot, and the three most
recent unusually large negative return days.

**Data source:** Yahoo Finance via `yfinance` (open-source wrapper, not an
institutional market-data service). This dashboard is a research aid, not an
approved pricing or risk model.

## Installation

Requires Python 3.11+ (developed and verified on 3.12.10, Windows 11).

```bash
cd single_stock_dashboard
python -m pip install -r requirements.txt
```

`kaleido` (PNG chart export) is optional and needs a local Chrome/Chromium;
everything else works without it.

## Running the dashboard

```bash
streamlit run app.py
```

Then in the browser:

1. Enter a ticker in the sidebar (e.g. `AAPL`, `0005.HK`, `7203.T`).
2. Optionally override the automatically selected benchmark index.
3. Click **Run analysis**.

Export controls (self-contained HTML report, processed-data CSV zip, PNG of
the volatility chart) appear in the sidebar after a run. HTML reports are
written to `outputs/`.

### AI commentary (bring-your-own)

The dashboard never calls an AI service itself. Instead, after a run:

1. Click **Download AI prompt (.md)** in the sidebar — a self-contained
   prompt packaging the run's analytics (vol levels, regression, financials,
   and the large-downside event dates to attribute).
2. Paste it into any external AI assistant (Claude, ChatGPT, an internal
   tool) and save the reply — ideally the JSON it is asked to produce, but
   plain markdown/text works too.
3. Drag the reply file (`.json`, `.md`, or `.txt`) into the **AI commentary**
   uploader in the sidebar.

A structured JSON reply (schema v2) populates, in one upload:

- a **Qualitative commentary** section (markdown card);
- **headline + category attributions** under both event tables (large
  absolute return days and the largest 3-day moves in 21d Yang-Zhang vol);
- a **Top shareholders** list beside the ownership donut;
- a **Gap risk** panel (3 gap-up / 3 gap-down points);
- a **Comparables** table — and the dashboard then automatically pulls each
  comp's option chain from Yahoo and draws an **ATM implied-vol term
  structure** chart (target stock overlaid where it has listed options), for
  benchmarking where the target's IV should price.

Plain markdown/text replies render verbatim as commentary only. All AI
content is labelled as user-supplied with a verification disclaimer, nothing
is stored on disk, and a malformed reply degrades to warnings — it never
breaks the page.

## Running the tests

```bash
python -m pytest tests -q
```

Unit tests use synthetic data only (no network). For a live end-to-end check
against Yahoo Finance:

```bash
python scripts/live_check.py            # AAPL, 0005.HK, RIVN
python scripts/live_check.py MSFT JPM   # any tickers
```

## Folder structure

```text
single_stock_dashboard/
├── app.py                  # Streamlit interface only (no calculation logic)
├── requirements.txt        # pinned dependencies
├── methodology.md          # formula and convention definitions
├── config/
│   ├── settings.yaml       # windows, lookbacks, thresholds, cache TTLs
│   └── benchmark_map.yaml  # ticker/exchange/country -> index mapping
├── src/
│   ├── data/               # yfinance retrieval only
│   ├── analytics/          # calculations only
│   ├── charts/             # Plotly chart construction only
│   ├── validation/         # schemas (dataclasses) and data-quality checks
│   ├── reporting/          # HTML/CSV/PNG export and number formatting
│   └── pipeline.py         # orchestration; returns one PipelineResult
├── scripts/live_check.py   # live acceptance check
├── tests/                  # pytest unit tests (synthetic data)
├── cache/                  # reserved for future disk cache
├── outputs/                # exported HTML reports
└── logs/                   # per-run JSONL audit records
```

## Configuration

- **`config/settings.yaml`** — volatility windows, return horizons, regression
  lookback (default 252 trading days), z-score threshold, minimum-observation
  guards, cache TTLs.
- **`config/benchmark_map.yaml`** — benchmark mapping hierarchy:
  `ticker_overrides` > `exchange_map` (yfinance exchange code) > `country_map`
  \> `default` (`^GSPC`). The sidebar override always wins.

**Adding a new benchmark mapping:** add a line under `exchange_map` (find the
exchange code in the dashboard header or `Ticker.info["exchange"]`) or pin a
single ticker under `ticker_overrides`. Verify the index ticker actually
returns history on Yahoo Finance first.

**Adding a new financial metric:** add its row-label aliases to the alias
lists in `src/analytics/financials.py` and extend the relevant
`build_*_view` function; charts read from the view dictionaries, so the
dashboard layout does not change.

## Caching, logs and audit trail

Results are cached per (ticker, benchmark) with a 24h TTL via
`st.cache_data`. Every pipeline run appends a JSON record to
`logs/runs_YYYY-MM-DD.jsonl` with the ticker, benchmark and mapping rule,
yfinance version, data date range, row counts, missing fields, fallbacks,
warnings and errors.

## Known limitations

- yfinance wraps publicly available Yahoo Finance data; coverage, field names
  and statement row labels vary by ticker, exchange and reporting standard.
- Financial statements may be delayed, incomplete, restated or differently
  classified. Banks and insurers often lack EBITDA and a current/non-current
  balance-sheet split — those sections degrade to warnings by design.
- Automatic benchmark mapping is approximate; always sanity-check it and use
  the manual override where needed.
- Realized volatility is backward-looking and is not an implied-volatility
  estimate. Student-t overlays describe sample distributions, not a pricing
  model.
- Daily OHLC data may understate risk for illiquid stocks.
- PDF export is not implemented (HTML reports print to PDF from the browser).

## Troubleshooting

- **"No price history returned"** — ticker invalid/delisted, or Yahoo
  temporarily rate-limiting. Check the ticker on finance.yahoo.com and retry.
- **Benchmark warnings** — the mapped index ticker returned no data; set a
  manual override (e.g. `^GSPC`) in the sidebar.
- **PNG export unavailable** — kaleido needs Chrome/Chromium installed.
- **Stale numbers** — cached for 24h; press `C` in Streamlit and clear cache,
  or restart the app.
- **Yahoo rate limits** — space out runs; yfinance retries internally, but
  rapid-fire ticker changes can produce empty frames.
