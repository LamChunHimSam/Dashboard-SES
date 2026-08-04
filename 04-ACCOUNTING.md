# Accounting, Tax, and Capital Efficiency

**This is the section that wins the room.** It is also the section that most bankers get wrong, which is why getting it right is a credibility marker.

---

## 1. Cross-shareholding disposal — the J-GAAP / IFRS fork

This single distinction determines **which client will do which trade.**

### 1.1 Under J-GAAP

Policy shareholdings (政策保有株式) are classified as "other securities" (その他有価証券), carried at fair value with unrealised gains sitting in net assets via the valuation difference account (評価差額金), net of deferred tax.

**On sale, the gain recycles into P&L** as an investment or extraordinary gain. J-GAAP permits recycling — the amount in other comprehensive income becomes realised gain through net income.

**Consequence:** a J-GAAP company holding a stake bought at ¥100, now worth ¥1,000, books a **¥900 profit on sale.**

**Live example:** Tokio Marine's nine-month net profit jumped 73% to ¥895.21bn (from ¥517.48bn), attributed to accelerated sales of business-related equities of ¥781.0bn during the period. **The sale is the earnings.**

### 1.2 Under IFRS 9 with the FVOCI election

Fair value changes go to OCI; dividends go to P&L. **On disposal the cumulative fair value change is not recycled to profit or loss** — it can only be transferred between reserves within equity. The election is irrevocable and made instrument by instrument.

The IASB explicitly discussed Japanese cross-shareholding when designing this election. Japanese stakeholders objected precisely *because* non-recycling means the investor's performance is not reflected in P&L.

Roughly 280 Japanese companies have adopted IFRS. **[VERIFY]** the current count — the EY J-GAAP/IFRS comparison (v9.0) is the reference, see `10-SOURCES.md`.

**Note on JMIS:** Japan's Modified International Standards would require full recycling, but no Japanese company uses it. Not a live option.

### 1.3 The three client behaviours that fall out — this is a slide

| Client accounting | Behaviour | Product |
|---|---|---|
| **J-GAAP, wants the gain** | Wants to sell, and wants to *time* the sale into a weak earnings year. The disposal is an earnings-management lever | Forward sale / deferred-delivery structure that fixes economics now and settles in the desired fiscal period |
| **J-GAAP, doesn't want the gain yet** | Selling creates a large taxable gain and a one-off profit that inflates the base and damages next year's comparatives | Collar plus margin loan — monetise economically without triggering disposal. Prepaid variable forward |
| **IFRS / FVOCI** | **Gets zero P&L benefit from selling.** All the governance pressure, none of the accounting reward. Structurally unmotivated to sell outright | **Hedge rather than sell.** Overwrite for yield |

> **That third row is a slide by itself.** The IFRS adopters among Japan's large caps are the single most under-served cross-holding constituency in the market, because **every cash-equity pitch they receive is premised on a P&L gain they will never book.**

### 1.4 The tax wedge on top

The corporate tax gain on disposal arises **regardless of accounting treatment** — roughly 30–31% effective rate `[VERIFY current rate with tax]`.

So for an **IFRS / FVOCI holder, selling delivers no P&L gain but full tax.** The worst of both. That is the strongest single tax argument for a derivative over a sale, and it is specific enough to open a meeting.

Tax timing and accounting timing therefore *diverge* for IFRS filers — another wedge favouring a structure over a disposal.

---

## 2. Buyback and treasury share accounting — Japan

| Item | Treatment |
|---|---|
| **Repurchased shares** | Deducted from net assets as treasury stock (contra-equity). **Not an asset** |
| **Disposal or cancellation** | **No gain or loss through P&L.** Differences go to other capital surplus (その他資本剰余金); a negative balance is charged against retained earnings |
| **Cancellation effect** | Reduces issued share count. The treasury deduction is reclassified within net assets. **Cancellation does not change total net assets** — CFOs frequently misunderstand this, and stating it correctly wins credibility |
| **Capacity cap** | The **distributable amount** (分配可能額) under the Companies Act. A hard legal ceiling combining retained earnings and other capital surplus, **shared with dividend capacity** |
| **Authorisation** | Possible by board resolution if permitted in the articles of incorporation; otherwise shareholder approval |
| **Disclosure** | Announcement via TDnet, plus **monthly execution progress reports** — so you can track authorisation vs execution name by name |
| **Mandatory cancellation** | **None in Japan.** Unlike Korea. See `03-PITCH-THESIS.md` §1 |

`[VERIFY with Japan legal]` — confirm all of the above, particularly the distributable amount formula and any recent changes.

### 2.1 Execution channels — and the constraint that matters most

| Channel | Mechanics | Constraint |
|---|---|---|
| **On-market auction** | Ordinary buying during session | Daily volume caps; blackout windows around material information |
| **ToSTNeT-3** | Off-hours, single price | **Executes at the previous day's closing price. No discount permitted.** Fixed morning window. Pro-rata allocation if oversubscribed |
| **Self-tender offer** | Public TOB for own shares | Full TOB procedure, timetable, disclosure |
| **Off-market negotiated purchase** | Direct from a specific holder | Requires shareholder approval and triggers **other shareholders' right to demand inclusion** (売主追加請求権) unless carefully structured |

> ### The legal pivot of the entire pitch
>
> **A company cannot simply buy its shares back from one cross-holder on negotiated terms without other shareholders having a statutory right to join the sale (売主追加請求権).**
>
> This is precisely why the intermediated structure exists: the bank takes the block, then feeds the issuer through a permitted channel. **It is the strongest single argument for why the desk is necessary rather than optional.**
>
> **[ASK: Japan legal]** — get counsel to write you two clean sentences on this. It becomes the pivot of the pitch.

**ToSTNeT-3 implication for structuring:** because purchases execute at the previous close with no discount permitted, you **cannot** simply buy a block at a negotiated discount the way you would in the US or Europe. This constrains any ASR-style structure and is a genuine Japan-specific design problem — which is itself a reason clients need a specialist.

---

## 3. Capital efficiency mathematics

### 3.1 The identities

DuPont decomposition:

$$\text{ROE} = \underbrace{\frac{\text{NI}}{\text{Sales}}}_{\text{margin}} \times \underbrace{\frac{\text{Sales}}{\text{Assets}}}_{\text{turnover}} \times \underbrace{\frac{\text{Assets}}{\text{Equity}}}_{\text{leverage}}$$

The valuation identity the entire TSE campaign rests on:

$$\text{PBR} = \text{PER} \times \text{ROE}, \qquad \text{PBR} > 1 \iff \text{ROE} > r_e$$

Constant-growth form:

$$\text{PBR} = \frac{\text{ROE} - g}{r_e - g}$$

### 3.2 Mapping transactions onto the identity

**Selling a cross-holding alone** removes a low-yielding asset. Dividend yield on a cross-held stake is typically ~2% against a cost of equity around 8%. It raises asset turnover and reduces the equity base **only if the proceeds leave the company.** Otherwise you have swapped equity for cash, which is *also* low-yielding, and ROE barely moves.

> **Selling without redeploying is close to accounting theatre.** That is the honest insight that makes a room trust you.

**The full loop:**

sell cross-holding → book gain (if J-GAAP) → use proceeds to buy back stock → cancel → equity base down, share count down.

Both numerator and denominator improve. For a buyback of size $B$ against book equity $E$:

$$\Delta\text{ROE} \approx \text{ROE}_0 \cdot \frac{B}{E - B}$$

So retiring 10% of the book value base lifts ROE by roughly 11% relative. Show this as two lines of arithmetic rather than the formula — CFOs respond to ΔROE in basis points.

EPS accretion for retiring fraction $b$ of shares, ignoring the foregone return on cash:

$$\Delta\text{EPS}\% \approx \frac{b}{1-b}$$

### 3.3 The trade that falls out

**The sell-side and the buy-side of that loop are the same shares**, moving from a cross-holder to the issuer. Buybacks in Jan–May 2026 hit ¥16.2trn *driven by cross-shareholding unwinding*, with Sony and Hitachi named.

> **You are not intermediating two separate flows. You are intermediating one flow with two clients and two fees.**
>
> This is the economic heart of the pitch and deserves its own diagram.

**Timing asymmetry to exploit:** the seller wants a high price (bigger gain, better optics); the issuer wants a low price (more shares per yen). Their interests are opposed on price but **aligned on certainty.** Both will pay for certainty. That is the margin.

---

## 4. Tax — client side and your side

### 4.1 Client side

| Item | Position | Status |
|---|---|---|
| Corporate gain on disposal | ~30–31% effective rate, regardless of accounting treatment | `[VERIFY: tax]` |
| **Constructive sale doctrine** | Whether a collar or PVF is treated as a disposal for Japanese tax purposes | **[ASK: tax counsel] — THESIS-CRITICAL** |
| **Dividends received deduction** | Japanese corporates get partial or full exclusion on dividends from domestic shares, depending on ownership percentage | `[VERIFY: tax]` — get current thresholds |
| Consumption tax / stamp duty | Treatment of derivative vs cash settlement | `[VERIFY: tax]` |

**On constructive sale:** in the US, IRC §1259 kills hedges that eliminate substantially all risk and reward, which is why prepaid variable forwards are structured with genuine price variability. Japan's treatment differs and should not be asserted without counsel. **Put this on your slide as an open item — doing so is itself credible.**

**On the dividends received deduction:** a holder above the relevant ownership threshold receives dividends very tax-efficiently. That **raises the true cost of giving up the shares and strengthens the hold-and-hedge case.** Get the current thresholds and use them.

### 4.2 Your side

| Item | Why it matters |
|---|---|
| **RWA on the financing leg** | And how much the collar reduces it. The whole internal argument for balance sheet. **[ASK: FRM]** |
| **Withholding tax on dividends** | If the hedging entity is offshore. Materially changes forward pricing |
| **Treaty position** | Determines the effective withholding rate |
| **Booking entity choice** | Drives capital, tax, and FEFTA treatment simultaneously |

---

## 5. FX

Not the SES core, but it belongs in three specific places. Keep it to one slide — overweighting FX in an SES pitch reads as padding.

1. **Your P&L is JPY; the desk's reporting currency may not be.** A ¥50bn structure carries currency P&L whether or not anyone hedges it. State how it is managed (funded in JPY, or hedged with the FX desk) so nobody thinks you missed it.

2. **The financing leg's currency — this is the real one.** A JPY loan against JPY collateral is clean. **A USD loan against JPY collateral means LTV moves on USDJPY as well as on the stock.** A 10% yen move can blow through the margin trigger with the equity flat. **Add a second axis to the LTV ladder for FX** — see `02-DASHBOARD-SPEC.md` §2.4. This is a concrete dashboard upgrade and exactly the kind of thing that makes a risk manager trust the whole tool.

3. **Cross-border clients.** A foreign sponsor holding a Japanese stake has an FX exposure they may want bundled. Quanto or composite structures are a cross-sell to the FX desk. Mentioning it shows you think about the franchise, not just your book.
