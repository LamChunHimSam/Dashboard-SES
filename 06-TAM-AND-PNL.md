# TAM and P&L

---

## 1. The formula

Build bottom-up, segment by segment. Never top-down.

$$\text{TAM} = \sum_i V_i \cdot u_i \cdot d_i \cdot f_i, \qquad \text{Revenue} = \text{TAM} \cdot c$$

| Symbol | Meaning | Where it comes from |
|---|---|---|
| $V_i$ | Stake value in segment $i$ | EDINET yuho aggregation, insurer disclosures, deal logs |
| $u_i$ | Annual unwind / turnover rate | Public reduction targets ÷ years, or historical realised run rate |
| $d_i$ | Share addressable via **structured solution** rather than outright sale | **Your judgement — this is what gets attacked** |
| $f_i$ | Fee in bps | **[ASK: product control]** — internal realised margin by product |
| $c$ | Capture / wallet share | Your judgement, informed by league table position |

**The CEO will attack $d_i$ and $c$. Pre-empt both.**

---

## 2. Segment build

| Segment | $V_i$ source | Notes |
|---|---|---|
| **Non-life insurer cross-holdings** | ~$60bn to zero by FY2031 → ~$10bn/yr; FY2025 plans were ¥1.37trn combined (Tokio Marine ¥600bn, MS&AD ¥573bn, Sompo ¥200bn) | **Deadlines are public and dated. Strongest segment for defensibility** |
| **Life insurer equity books** | Aggregate from ESR disclosures and yuho. `[VERIFY]` | Larger than non-life. Driver is capital charge, not disposal — so $d_i$ is *higher* (they hedge rather than sell) |
| **Bank strategic holdings** | Megabank yuho disclosures and mid-term plan targets | Larger pool, slower clock |
| **Corporate (non-financial) cross-holdings** | Sum "投資株式" held for purposes other than net investment across TSE Prime yuho | Realised run rate: **FY2023 disposals ~¥3.6trn, up 86% YoY.** Grow from there |
| **Buyback execution** | ¥22.32trn FY2025 announced; ¥16.2trn Jan–May 2026 | $d_i$ is small here — most is plain vanilla — but even 3–5% is enormous |
| **Founder / holdco financing** | Bottom-up screen: Growth + Standard names, founder stake >20%, market cap >¥50bn | Highest fee, smallest notional. Build name by name |
| **Sponsor / lock-up hedging** | ECM deal log + M&A league tables | Lumpy but repeatable |
| **Parent-child listings** | 212 names; enumerate and size each | Finite universe — the most defensible bottom-up build available |

---

## 3. Sanity-checking $d_i$ — read this before you write a number

**If you claim 20% of cross-holdings go through derivatives you will be laughed at.**

Defensible for a first year: **3–8%**, with an explicit path to more as the shelf and relationships mature. State the ramp rather than the endpoint.

Differentiate by segment:
- **Outright disposal segments** (non-life insurers meeting a deadline) — low $d_i$. Most goes as cash blocks. You capture the timing and certainty layer, not the whole notional
- **Hedge-not-sell segments** (life insurers under ESR, IFRS/FVOCI holders) — **much higher $d_i$**, because the derivative *is* the transaction rather than an alternative to it
- **Financing segments** (founders, holdcos, sponsors) — $d_i$ approaches 1.0 within the qualifying universe, because there is no cash alternative that meets the constraint

That segmentation is itself the defence of the number.

---

## 4. Fee assumptions

**Do not invent these.** **[ASK: product control / finance]** for realised margin by product type from the deal log. Without it the P&L slide is fiction and an experienced MD will say so.

Also gather **[ASK: ECM / coverage]** fees on comparable public transactions — tombstones for Japanese collar financings, ASRs, exchangeables into a listed sub, coordinated cross-holding disposals. Public precedent: the Honda ¥535bn multi-seller secondary.

Present fees as a **range with drivers**, not a point estimate:
- Financing spread scales with LTV, borrow risk, and days-to-liquidate
- Structuring margin scales with bespokeness and warehousing period
- Execution margin on ASR scales with program size and discount achieved

---

## 5. Capture rate $c$

Anchor it to something observable:
- Current league table position in Japan structured equity `[ASK: coverage]`
- Number of banks typically in competition on a mandate
- Whether you have the client relationship already

**Present three scenarios** — bear / base / bull — with the capture rate as the swing variable. Never a single number.

---

## 6. Revenue ramp — be honest about the timeline

The Japanese sales cycle is 12–24 months (ringi consensus, board approval cycles, March fiscal year, Japanese-language documentation). See `03-PITCH-THESIS.md` §10.

| Period | Realistic output |
|---|---|
| **Year 1** | Pipeline built, three to five clients in active dialogue, **one or two trades closed** |
| **Year 2** | Run rate begins, repeat business from year 1 clients |
| **Year 3** | Franchise |

> **An aggressive year-one number will cause the room to discount everything else in the deck.** The honest ramp is more persuasive.

---

## 7. The cost side — the ask needs a denominator

"Expand into Japan" is not an approvable decision. Specify:

| Item | Detail needed |
|---|---|
| **Headcount** | How many, what seniority, split across structurer / coverage / trader |
| **Balance sheet allocation** | Size and tenor **[ASK: FRM]** |
| **Single-name risk limits** | Gross and net, plus concentration caps **[ASK: risk]** |
| **Booking entity** | Tokyo entity needed or can it book offshore? **[ASK: FRM / legal]** |
| **Licensing** | Type I FIEA registration status and what it permits **[ASK: compliance]** |
| **Japanese-language legal and compliance capacity** | A real line item, not an assumption |
| **Borrowable resource** | How much can come from existing teams rather than new hires |
| **Total cost** | So the P&L slide has a denominator |

---

## 8. Success metrics — 12-month milestones

Give the room something to hold you to. This makes the ask concrete and makes you look like you would actually run it.

| Quarter | Milestone |
|---|---|
| **Q1** | Three named target clients approached; EDINET screen built and pipeline ranked |
| **Q2** | Pipeline of X names; two clients in structuring dialogue; ESR capital-credit question resolved with the FSA position documented |
| **Q3** | **First mandate signed** |
| **Q4** | First trade closed; run-rate revenue target; second mandate in documentation |

---

## 9. What to show on the slide

Keep the TAM slide to:
1. The formula, written out
2. A table of segments with $V_i$, $u_i$, $d_i$, $f_i$ visible
3. Three scenarios on capture rate
4. The honest ramp

**Put the methodology and the assumption defence in the appendix.** When challenged, flip to it — that is where you win.
