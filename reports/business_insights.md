# Credit Risk Analysis & Loan Application Behaviour — Business Insights Report

## 1. Executive Scope & Analytical Disclaimer

This analysis evaluates **50,000** historical loan application records merged horizontally from `Loan_data_1st_half.csv` (18 columns) and `Loan_data_2nd_half.json` (18 columns). After removing **104 exact duplicate rows**, the cleaned analytical dataset contains **49,896 unique application records** across **44,471 distinct customers (`SK_ID_CURR`)**.

> **Important Scope Note:** The source dataset records historical loan applications and underwriting outcomes (`Approved`, `Refused`, `Canceled`, `Unused offer`). It does **not** contain a post-disbursement repayment default flag, applicant income (`AMT_INCOME_TOTAL`), or applicant age (`DAYS_BIRTH`). Accordingly, this report measures **application-level credit risk indicators** (refusal rates, rejection reason codes, yield pricing tiers, credit-to-application expansion, and repeat-application churn) rather than actual post-disbursement repayment defaults.

---

## 2. Portfolio Overview & Conversion Funnel

| Metric | Value |
|---|---|
| Cleaned Loan Applications | **49,896** |
| Unique Customers (`SK_ID_CURR`) | **44,471** |
| Total Credit Amount (`AMT_CREDIT`) | **9,425,311,110.94** (Avg: **188,899.13**, Median: **79,272.00**) |
| Total Application Amount (`AMT_APPLICATION`) | **8,442,879,580.53** (Avg: **169,209.55**) |
| Average Periodic Annuity (`AMT_ANNUITY`, n=39,401) | **15,482.59** |
| Approved Applications | **31,885 (63.90%)** |
| Refused Applications | **8,650 (17.34%)** |
| Canceled Applications | **8,503 (17.04%)** |
| Unused Offers | **858 (1.72%)** |

### Key Observation on Ticket Size vs. Refusal
- **Refused** applications carry a dramatically higher average credit size (**358,188.65**) than **Approved** applications (**194,728.26**) — an **83.9%** larger average ticket, confirming stricter underwriting resistance on large-ticket requests.

---

## 3. Contract Type & Product Mix Findings

| Contract Type | Applications | Approval Rate | Refusal Rate | Cancellation Rate | Avg Credit | Avg Annuity |
|---|---:|---:|---:|---:|---:|---:|
| **Consumer loans** | 23,507 | **85.71%** | 10.49% | 0.22% | 91,926.29 | 10,135.92 |
| **Cash loans** | 20,770 | 42.85% | 22.79% | **34.28%** | **303,407.04** | **26,074.52** |
| **Revolving loans** | 5,611 | 50.56% | **25.84%** | 23.60% | 171,562.20 | 11,284.14 |
| **XNA** | 8 | 0.00% | 0.00% | 100.00% | 0.00 | N/A |

- **Consumer loans** are the core approval engine (**85.71%** approval) with small, POS-anchored ticket sizes.
- **Cash loans** represent **66.86%** of total credit volume (**6.30B** out of **9.43B**) but convert at only **42.85%** due to combined **22.79%** refusals and **34.28%** cancellations (largely `Cash` / `XNA` early-drop applications with zero requested amount).
- **Revolving loans** carry the highest refusal rate (**25.84%**).

---

## 4. Customer Segment & Repeat-Application Risk Patterns

| Client Type | Applications | Share | Approval Rate | Refusal Rate | Cancellation Rate | Avg Credit |
|---|---:|---:|---:|---:|---:|---:|
| **Repeater** | 36,073 | 72.30% | 54.93% | **21.49%** | **21.73%** | **210,558.66** |
| **New** | 9,545 | 19.13% | **93.70%** | 4.26% | 1.18% | 106,567.52 |
| **Refreshed** | 4,221 | 8.46% | 73.68% | 11.35% | 12.41% | 190,549.03 |
| **XNA** | 57 | 0.11% | 29.82% | 21.05% | 47.37% | 146,212.71 |

When grouped by application frequency per `SK_ID_CURR`:
- **1 Application** (39,697 customers): **67.17%** approval / **15.58%** refusal
- **2 Applications** (4,219 customers): **53.06%** approval / **22.99%** refusal
- **3–4 Applications** (542 customers): **42.65%** approval / **29.24%** refusal
- **5+ Applications** (13 customers): **33.82%** approval / **45.59%** refusal

**Risk Insight:** Repeat applicants with multiple historical submissions exhibit sharply higher refusal rates (**15.58% -> 45.59%**), signaling repeated credit-seeking stress or prior underwriting declines.

---

## 5. Rejection Reason Drivers (`CODE_REJECT_REASON`)

Among **8,650** refused applications:
1. **`HC`** — **5,076** cases (**58.68%** of all refusals; avg refused credit **417,406.69**)
2. **`LIMIT`** — **1,780** cases (**20.58%**; avg refused credit **271,535.10**)
3. **`SCO`** — **1,135** cases (**13.12%**; avg refused credit **211,928.45**)
4. **`SCOFR`** — **360** cases (**4.16%**)
5. **`XNA`** — **167** cases (**1.93%**)
6. **`VERIF`** — **116** cases (**1.34%**, highest avg refused credit at **1,098,361.67**)
7. **`SYSTEM`** — **16** cases (**0.18%**)

---

## 6. Data Quality & Engineering Highlights

- **Sentinel Normalization:** Converted **46,601** occurrences of `365243.0` across five `DAYS_*` columns and **21,076** `-1` values in `SELLERPLACE_AREA` to `NULL/NaN`, preventing massive upward bias in schedule duration calculations.
- **Structural Missingness Preserved:** `RATE_INTEREST_PRIMARY` and `RATE_INTEREST_PRIVILEGED` are **99.67% missing** (only 165 populated records) and were preserved as nullable columns rather than synthetically imputed.

---

## 7. Actionable Lending Recommendations

1. **Streamline Cash Loan Onboarding:** With **34.28%** of Cash loan applications ending in cancellation (especially zero-amount drafts), introduce pre-filled offer amounts and faster branch/contact-center handoffs.
2. **Pre-Screen High-Frequency Repeat Applicants:** Flag `SK_ID_CURR` profiles with 3+ prior applications for automated limit/score pre-checks before full manual underwriting, as refusal rates exceed **29%–45%**.
3. **Enhance Large-Ticket Verification (`AMT_CREDIT > 500,000`):** Refused `VERIF` applications average over **1.09M**; deploy upfront document verification earlier in the funnel for large-ticket requests.
4. **Reduce `XNA` Metadata Blind Spots:** `XNA` accounts for **23,672** seller-industry records and **17,491** payment-type records; enforcing structured capture at origination will improve portfolio segmentation.
5. **Integrate Post-Disbursement Repayment Data:** Joining these application records with loan repayment/delinquency tables will enable calibrated Probability of Default (PD) scoring in Phase 2.
