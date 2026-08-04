# Disclosure Regime — FIEA, TOB, FEFTA

**Everything in this file is `[VERIFY with Japan legal]` before it appears in a deck or a term sheet.** Statutory interpretation is not a research exercise.

---

## 1. The 1 May 2026 FIEA amendments — the single most important recent change

**Timeline:** bill passed by the Diet **15 May 2024**. Cabinet Office Ordinances and related regulations promulgated **1 July 2025**; FSA published consultation results and finalised Cabinet Orders **4 July 2025**. **Effective 1 May 2026.**

Based on the Financial System Council Working Group report on Tender Offer Rules and Large Shareholding Reporting, issued **25 December 2023**.

### 1.1 Large shareholding reporting — derivatives now in scope

The definition of "holder" (保有者) in **FIEA Art. 27-23, Para. 3** was expanded by a new item to include persons holding rights relating to share derivative transactions — **including cash-settled** — even without holding shares directly or through a nominee, where held for specified purposes:

1. Acquiring the underlying shares from the derivative counterparty
2. Making a material proposal to the listed company by presenting the derivative position
3. Influencing the voting rights held by the derivative counterparty

**The FSA stated the amendment exists to prevent evasion of large shareholder reporting**, and — critically — that **whether a holder has one of those purposes is determined by looking at the substance behind the holding, even where no contractual right reflects that purpose.**

> **Read that clause again. It is a purpose-and-substance test with no safe harbour for form.**

Also introduced: a standardised method for converting derivative rights into equivalent shareholdings; clarified definitions of who must file; simplified ratio calculation for joint holders with delivery rights; narrowed scope of "joint holders" to permit collaborative engagement; updated report format with clarified "Purpose of Holding" and "Important Contracts" sections; and a requirement that a 5%+ holder disclose in as much detail as possible any proposal it makes or plans to make that would materially affect the issuer's business.

**`[VERIFY] — CONFLICTING SOURCES ON THE THRESHOLD.** One source states the amendments lower the LSR threshold from 5% to **3%**. Chambers' April 2026 Japan guide still describes the obligation at **5% or more** of voting rights. **This materially resizes every structure. Resolve with counsel before any number goes in the deck.**

### 1.2 Tender offer rules

- **Mandatory TOB threshold lowered from one-third to 30%**
- Now triggered by acquisition through **any** transaction type — on-market or off-market. **The on-market sweep route is closed**
- **Rapid Buy-Up Rule abolished**
- **"30% Rule" exemption:** small-scale purchases increasing shareholding by less than 0.5% are exempt, provided no acquisitions occurred in the previous six months `[VERIFY]`

### 1.3 Baseline position on instruments (pre-existing, per Chambers)

- Options over shares may trigger disclosure if, on exercise, they would result in a holding above the threshold
- Cash-settled equity derivatives that do not transfer a right to acquire shares **generally** did not trigger disclosure — **this is precisely what the 1 May 2026 amendment narrows**
- Dealings in derivatives are permitted; a bidder may use them to build economic exposure or hedge

---

## 2. Position on "structuring around disclosure"

**Recorded clearly so it does not resurface.**

Designing structures whose *purpose* is to avoid the large-shareholding regime is not something to build a pitch on, and not because of compliance theatre. **It is because the specific techniques — cash settlement instead of physical, warrants instead of options, splitting across entities — are exactly what the law was just rewritten to catch, and the rewrite is now live.**

The FSA's test is purpose and substance, explicitly stated to apply "even where a holder isn't granted a contractual right reflecting any such purpose." Changing the instrument does not change the analysis. It makes intent more legible after the fact.

Reference points that are not theoretical: the disclosure gap around cash-settled equity exposure is what blew up Archegos, and it is why Japan, Australia and the UK have all moved in the same direction.

### 2.1 What IS legitimate — and more useful

| Approach | Why it works |
|---|---|
| **Stay genuinely below thresholds and size the trade accordingly** | A design constraint, disclosed as such to the client |
| **Structure so the bank's hedge does not aggregate with the client's position** | Real, technical, and worth legal time |
| **Cash settlement where the client genuinely has no acquisition intent and no engagement plan** | Legitimate — but now requires a documented purpose position, and compliance will want it in writing |
| **Time the disclosure** | File when required, but sequence execution so the filing does not front-run your own hedge. Legal and valuable |
| **Manage your own filing obligation** | **The more pressing live issue.** Your delta hedge on a large collar can push *you* over a threshold and force *you* to file, telegraphing the client's trade. Solving that for the client is a genuine selling point |

### 2.2 How to present it

Put this in the deck as a **risk slide, not an evasion slide**:

> *"The 1 May 2026 FIEA amendments materially change how our own hedge is disclosed. Here is how we manage it."*

That reads as sophistication. The other version reads as franchise risk, and a Head of Markets will hear it that way.

---

## 3. FEFTA — foreign investment screening

| Item | Detail |
|---|---|
| **Restricted sectors** | Defence, nuclear, cyber, telecommunications, semiconductors, some infrastructure `[VERIFY current designated list with MOF]` |
| **Threshold** | Prior notification required for foreign investors at 1%+ in designated sectors |
| **March 2026 proposals** | Expand scope to certain **indirect** share acquisitions; introduce substantive and formal criteria to **deem non-foreign investors as foreign**; enable authorities to require reports and order corrective measures **even for transactions not subject to prior notification**; require consultation with the Prime Minister, Foreign Minister and other ministries where necessary |
| **Direction of travel** | A bill has been submitted to the Diet including provisions for a Japanese equivalent of CFIUS and new review criteria for indirect ownership. In April 2026 the government issued a recommendation under FEFTA `[VERIFY details]` |
| **Practical effect** | Counterintuitively, practitioners report the tightening has **clarified** the rules and improved predictability for cross-border bidders |

> **If your booking entity is foreign, a delta hedge in a restricted-sector name can become a regulatory event.**
>
> **[ASK: compliance / legal] — clear the sector list against your booking entity before you pitch, not after.**

**Source:** MOF — https://www.mof.go.jp/english/policy/international_policy/fdi/index.html

---

## 4. Other disclosure obligations that bite

| Obligation | Trigger | Note |
|---|---|---|
| **Short-sale position reporting** | ≥0.5% of shares outstanding | Reported to the exchange and **published** |
| **Buyback monthly execution report** | Any active program | To TDnet |
| **Insider trading windows** | Around material information | Constrains the issuer's execution and therefore your hedge timing |
| **Yuho policy-shareholding disclosure** | Annual | The FSA has signalled expanded disclosure following its survey of all listed companies |

---

## 5. The checklist to run per structure

Give this to legal as a single request rather than piecemeal questions.

1. Does this structure create an LSR filing obligation for the **client**? At what point?
2. Does it create one for **us**, via the hedge or via pledged collateral?
3. Are we and the client **aggregated** as joint holders?
4. Does the structure risk being characterised as having one of the three specified purposes under the amended Art. 27-23?
5. Does any accumulation risk crossing the **30% TOB threshold**?
6. Is the underlying in a **FEFTA-designated sector**, and what is our entity's status?
7. Does an off-market self-purchase leg trigger **売主追加請求権**?
8. Does enforcement of the pledge trigger a filing?
9. What is the **short-sale reporting** consequence of the hedge?
10. What is the position under the **uptick rule** if we need to hedge into a falling market?

---

## 6. Key sources

- DLA Piper, "Recent developments on TOB rules and shareholding transparency in Japan" (Jan 2026) — https://www.dlapiper.com/en/insights/publications/2026/01/recent-developments-on-tob-rules-and-shareholding-transparency-in-japan
- Funds-Axis, "Japan's 2024 FIEA Amendments" — https://funds-axis.com/japans-2024-fiea-amendments-key-shareholder-disclosure-reforms-coming-in-2026/
- Chambers, Corporate M&A 2026 — Japan, Trends and Developments — https://practiceguides.chambers.com/practice-guides/corporate-ma-2026/japan/trends-and-developments
- aosphere, "Japan & Australia: New Rules on Cash-Settled Securities" — https://www.aosphere.com/know-how/japan-australia-cash-settled-changes-are-coming/
- **[PRIMARY]** FSA — https://www.fsa.go.jp/en/
- **[PRIMARY]** MOF FEFTA — https://www.mof.go.jp/english/policy/international_policy/fdi/index.html
