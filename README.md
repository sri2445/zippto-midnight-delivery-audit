# Zippto Night Owl — Midnight-to-4 AM Delivery Economics

**End-to-end data audit, CFO decision memo and interactive Streamlit war room evaluating Zippto's midnight-to-4 AM delivery expansion and free-delivery experiment.**

---

## Executive Verdict: Habit Builder or Cash Burn?
**Do not roll out blanket free night delivery.** While Growth is right that waiving the ₹25 delivery fee lifts night orders/user by **+13.69%** (0.5757 vs. 0.5064) with a **75.97%** repeat rate, the CFO is right that nights currently burn cash:
* **Unit Economics:** Night orders earn **+₹48.64/order** before store overhead, but the **₹2,300/store-night** fixed cost turns every city negative (**-₹50.11/order** overall vs. **+₹97.17/order** by day)—worst in **Hyderabad (-₹93.28)** and **Gurugram (-₹90.81)**.
* **Experiment Decay:** Free delivery failed to lift new-user conversion or AOV (**₹474.38** night vs. **₹575.26** day), cut pre-store CM/user by **-31.79%**, and decayed from **44.61%** weekly lift into single digits by November.
* **Recommended Action:** Retain Night Owl only under a margin-gated model—reinstate tiered delivery fees or basket minimums, pilot co-located night stores (e.g., 24-hour pharmacy partners), and audit picking defects driving the **4.10%** night refund rate.

---

## Headline Audited Findings (Q1–Q12)

| Metric | Audited Result | Notes |
| :--- | :--- | :--- |
| **Delivered Orders (16 Weeks)** | **316,981** | Cleaned from ~340k raw rows (917 test rows & 3,685 duplicates removed; `app > legacy_pos`) |
| **UTC Timestamps Normalized** | **101,970** | Converted mixed UTC/IST logs to IST before window classification |
| **Post-Launch Night Share** | **15.65%** | 00:00–03:59 IST window (cutoff: `2026-09-28`) |
| **Contribution Margin / Order** | **-₹50.11** (Night) vs. **+₹97.17** (Day) | Includes ₹2,300/night fixed store cost across active store-nights (including 49 zero-order nights) |
| **On-Time SLA & Repeat Rate** | **80.24%** SLA / **75.97%** Repeat | Day SLA: 66.55% |
| **Refund Rate** | **4.10%** (Night) vs. **1.63%** (Day) | 2.5× higher refund leakage at night |
| **Free-Delivery Experiment Lift** | **+13.69%** night orders/user | +13.92% GMV, -8.49% net revenue/user, -31.79% pre-store CM/user |

---

![image alt](https://github.com/sri2445/zippto-midnight-delivery-audit/blob/a8c76a1c24af6164e037ea74ca090eed5cbb8e97/Analysis_pic.png)

## Repository Structure

```text
zippto-night-owl-economics/
├── Data_Audit_and_Analysis.ipynb                  # Full data audit, IST normalization & Q1–Q12 calculations
├── app.py                                         # Interactive single-page Streamlit War Room
├── requirements.txt                               # Python dependencies for Streamlit
├── Report.pdf                                     # Full analytical write-up with 1-page CFO decision memo & 6-week pilot proposal 
├── cost_sheet.json                                # Margin, packaging & fixed night-store cost parameters
├── Analysis_pic                                   # Streamlit Dashboard picture 
└── README.md                                      # Project overview & setup guide
