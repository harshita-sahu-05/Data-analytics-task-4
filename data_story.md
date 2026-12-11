# Data Story: Where Does Our Revenue Come From, and How Far Can We Trust It?

**Audience:** business stakeholders (sales, operations, leadership)
**Basis:** 1,000 orders, Jan 2025 - 1 Jan 2026, Rs 139.4M revenue. Built from Tasks 1-3 and validated in Task 4.

## 1. Objective
Leadership wants to know three things: **where revenue comes from, how safe it is, and what to do next.** Every slide in the deck answers one of them.

## 2. The story in six beats

**1. Situation.** The business sold Rs 139.4M across 1,000 orders in 2025. A typical order is Rs 109K (median), but the average is higher at Rs 139K because a minority of large orders pull it up.

**2. Revenue is concentrated, not spread.**
- Electronics brings 36% of revenue.
- The biggest 20% of orders bring 47%.
- One order type, **Premium Bulk** (price above the median and 6-10 units), is 24% of orders and **52.5% of revenue** (95% CI 48.5% to 56.2%). It holds all 19 of the largest orders.
- The opposite type, **Value Light**, is 26% of orders and 7.6% of revenue.

**3. The buyer's profile does not predict value, the basket does.** Age, gender, city, category and weekday show no reliable link to order value (none significant after correction), and age, gender, city and category do not identify who buys Premium Bulk (all p-values above 0.09 in Task 3). Targeting by demographics would find nothing; the order itself (price and quantity) is the signal.

**4. Revenue is uneven, and Q3 looked weak.** Revenue ranged from Rs 9.2M (Sep) to Rs 13.1M (Mar) a month. Q3 fell Rs 5.7M from Q2, and 94% of that drop came from Premium Bulk. Mobile also slipped from the top product to the last.

**5. Validation: is the weakness real?** Order value in Q3 was 10% lower (95% CI: -22% to +1%, p = 0.081). The result is suggestive but not conclusive, and with this much data only a 17% drop could be detected reliably. Mobile's drop does not survive correction for multiple testing (adjusted p = 0.139). **Conclusion: a watch item, not a confirmed problem.**

**6. So what?** The business depends on a quarter of its orders. Protecting those orders matters more than chasing the Q3 dip or any customer group.

## 3. Call to action

| # | Action | Why | Owner / timing |
|---|---|---|---|
| 1 | **Track Premium Bulk weekly.** Alert if orders fall below 13 a month (the lowest level seen in 2025; typical is 13-25). | It carries half the revenue. | Sales operations, start within 30 days |
| 2 | **Run the cheap Q3 checks:** stock-outs, pricing and lost large buyers in Aug-Sep, including Mobile. No budget changes yet. | The dip is plausible but unproven. | Category managers, 2 weeks |
| 3 | **Trigger offers from the basket, not the profile.** Pilot a "add a second unit" offer for Value Light orders as an A/B test. At about 261 such orders a year, plan for a 30% lift target or a longer run (117 orders per group for 30%). | Demographics show no signal; the basket does. | Marketing, plan in 60 days |
| 4 | **Fix the data.** Add a reliable customer ID, order margin and marketing spend. | Retention, profitability and spend-versus-sales questions cannot be answered today. | Data / IT, next quarter |
| 5 | **Re-run the Q3 test on Q1 2026 data** with the hypotheses written down in advance. | Turns "suggestive" into a decision. | Analytics, after Q1 2026 closes |

## 4. What we are not claiming
- We are not claiming the Q3 dip is caused by anything; the data is observational.
- We are not claiming Mobile is declining.
- We are not claiming that profit follows revenue: there is no cost data.
- The data behaves like simulated data (flat distributions, wide price ranges for every product), so the story demonstrates the method more than it describes a real business.

## 5. Likely stakeholder questions

**"Why not just say Q3 was bad?"** Because order value is noisy: a gap of this size would appear by chance about 8 times in 100. We would rather wait for the next quarter than act on a coin flip.

**"Is 52.5% reliable?"** Yes. Even in the worst case consistent with the data, Premium Bulk brings 48.5% of revenue from about a quarter of orders.

**"What is a p-value?"** The chance of seeing a difference at least this big if there were no real difference. Below 0.05 we call it significant.

**"Why correct for multiple tests?"** Run enough tests and one will look significant by luck. The Holm correction makes each test earn its result as part of the whole set.
