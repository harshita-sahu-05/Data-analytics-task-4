# Hypothesis Testing Summary

**Data:** 1,000 sales orders, 1 Jan 2025 - 1 Jan 2026 (cleaned in Task 1). Tests use the 995 orders placed in 2025; the 5 orders on 1 Jan 2026 are left out as a partial month.
**Script:** `01_hypothesis_tests.py` (Python, SciPy). All results are in `outputs/hypothesis_tests.csv` and `.json`. Significance level: 5%.
**All money figures are in INR.**

## 1. Primary hypothesis: was the Q3 dip real?

Revenue fell from Rs 36.1M in Q2 to Rs 30.4M in Q3 (Jul-Sep 2025). Total revenue depends on how many orders arrive and how much each is worth. The orders only fell slightly (248 to 237), so the main question is whether **order value** really dropped.

| | |
|---|---|
| **Business question** | Did customers spend less per order in Q3, or is this normal variation? |
| **H0 (no change)** | Mean order value in Q3 equals the mean order value in the other quarters of 2025 |
| **H1** | The means are different (two-sided) |
| **Test** | Welch two-sample t-test (does not assume equal variances) |
| **Groups** | Q3: 237 orders; other quarters: 758 orders |

### Result

| Measure | Value |
|---|---|
| Average order value, Q3 | Rs 128,163 |
| Average order value, other quarters | Rs 142,764 |
| Difference | **-Rs 14,602 (-10.2%)** |
| 95% confidence interval | **-Rs 31,034 to +Rs 1,831** (-21.7% to +1.3%) |
| t statistic / degrees of freedom | t = -1.75, df = 404 |
| **p-value** | **0.081** |
| Effect size (Cohen's d) | -0.13 (small) |

### Robustness checks
| Check | Result |
|---|---|
| Mann-Whitney U test (no normality assumption; order value is right-skewed) | p = 0.065 |
| Bootstrap 95% CI for the difference (10,000 resamples) | -Rs 30,658 to +Rs 2,177 |
| Permutation test for "the weakest of four quarters" (10,000 shuffles of order values, orders per quarter held fixed) | p = 0.050: a quarter at least as weak as Q3 appears in about 5% of shuffles |

The permutation test matters because Q3 was picked **after** looking at the data as the worst quarter. It asks the fair question: "if order values were random, how often would the weakest of four quarters be this weak?"

### Interpretation
- **p = 0.081** means: if order value had not changed at all, a gap this large or larger would still show up about 8 times in 100. That is above the 5% bar, so we **cannot reject H0**.
- **The confidence interval** runs from a 22% drop to a 1% rise. It leans negative but includes zero, which is why the result is not "significant". The best single estimate is a 10% drop.
- **Power:** with these group sizes, the test could reliably detect (80% power) only a difference of about Rs 23,800, or 16.7% of the average order. The observed gap (10.2%) is smaller than that, so **a non-significant result here is not proof that nothing happened**.
- The three views agree: the evidence is **suggestive but not conclusive** (p = 0.08, 0.065 and 0.050).

### Business conclusion
Do not treat the Q3 dip as a confirmed problem, and do not dismiss it either. Keep it as a **watch item**: run the cheap checks (stock-outs, pricing, lost large buyers in Aug-Sep), avoid large budget changes on this evidence, and **re-run this same test on Q1 2026 data** with the same H0, H1 and rules written down in advance.

## 2. Secondary tests (the findings the story relies on)

Six more tests were run. To avoid false alarms from running several tests, all seven p-values were adjusted together with the **Holm method**; "Adjusted p" is the value to compare with 0.05.

| ID | Hypothesis (H1) | Test | Groups | Estimate | 95% CI | Effect size | p | Adjusted p |
|---|---|---|---|---|---|---|---|---|
| T1 | Order value in Q3 differs from other quarters (primary) | Welch t | 237 vs 758 | -14,602 | -31,034 to +1,831 | d = -0.13 | 0.081 | 0.489 |
| T2 | Order value differs between male and female customers | Welch t | 509 vs 486 | +5,155 | -9,039 to +19,348 | d = 0.05 | 0.476 | 1.000 |
| T3 | Order value differs on weekends vs weekdays | Welch t | 288 vs 707 | -8,519 | -24,129 to +7,091 | d = -0.07 | 0.284 | 1.000 |
| T4 | Order value differs between Electronics and other categories | Welch t | 353 vs 642 | +6,640 | -8,422 to +21,702 | d = 0.06 | 0.387 | 1.000 |
| T5 | Mobile's share of orders changed, Jan-Jun vs Jul-Dec | Two-proportion z | 499 vs 496 | 21.2% to 15.5% (5.7 pts) | +0.9 to +10.5 pts | h = 0.15 | **0.020** | 0.139 |
| T6 | Premium Bulk's share of orders changed, Jan-Jun vs Jul-Dec | Two-proportion z | 499 vs 496 | 25.3% to 23.2% (2.1 pts) | -3.3 to +7.4 pts | h = 0.05 | 0.447 | 1.000 |
| T7 | Category preference depends on age group | Chi-square | 975 orders | chi2 = 9.9, 16 dof | n/a | V = 0.05 | 0.874 | 1.000 |

Estimates for T1-T4 are differences in average order value (first group minus second). T5 and T6 show the first period minus the second.

![Forest plot](charts/03_forest_order_value.png)

**Reading the table**
- **No test is significant after correction.** Gender, weekend, category and age group show no reliable effect on order value or category choice, and every confidence interval includes zero.
- **Mobile (T5)** is the only raw p-value under 0.05 (0.020), but Mobile was singled out after checking six products, and after the Holm adjustment p = 0.139. Treat Mobile's drop from 21% to 15.5% of orders as a lead to follow, not a finding. (Task 2 reported p = 0.026 for the same idea because it also counted the 5 orders from 1 Jan 2026; the conclusion is the same.)
- **Small effects can hide in these intervals.** For T2-T4 the intervals still reach about Rs 20,000-24,000 in one direction (15-17% of the average order), so real differences of that size cannot be ruled out; the data only shows that they are not clearly there.

## 3. How certain are the headline numbers?

Bootstrap 95% confidence intervals (5,000 resamples of the 1,000 orders):

| Headline number | Estimate | 95% CI |
|---|---|---|
| Premium Bulk share of revenue | 52.5% | 48.5% to 56.2% |
| Premium Bulk share of orders | 24.2% | 21.6% to 26.8% |
| Top-20% orders' share of revenue | 46.8% | 45.5% to 48.2% |
| Electronics share of revenue | 36.4% | 32.6% to 40.3% |

Even at the low end, Premium Bulk brings about half the revenue from about a quarter of the orders. The concentration findings are solid; the "why did revenue dip" findings are not.

## 4. Sample size for the recommended pilot

Task 3 suggested nudging Value Light buyers (low price, 1-5 units) to add a second unit. To test an offer like this as an A/B experiment, the average Value Light order is Rs 40,836 with a standard deviation of Rs 33,335. For 80% power at the 5% level:

| Lift in average order value to detect | Orders needed per group |
|---|---|
| 10% | 1,047 |
| 15% | 465 |
| 20% | 262 |
| 30% | 117 |

This business has about 261 Value Light orders per year, so a pilot would need to target a lift of 30% or more, or run for a long time. The right test would be a Welch t-test (or a chi-square test if the success measure is "added a second unit: yes/no").

## 5. Assumptions and limits
- Orders are treated as independent. Customer repeat behaviour cannot be modelled because Customer_ID is not reliable (Task 1).
- Welch's test handles unequal variances; order value is right-skewed (skew about 1), but groups are large and the Mann-Whitney and bootstrap checks agree with the t-test.
- Q3 and Mobile were found by exploring the data, so the p-values are looser than for a hypothesis fixed in advance. That is why the Holm adjustment and the weakest-quarter permutation test were used, and why the recommendation is to re-test on new data.
- This is observational data, not an experiment. The tests show whether differences are bigger than chance, not why they happen.
- The data looks simulated (flat distributions, wide price ranges for every product), so these results show the method more than they describe a real business.
