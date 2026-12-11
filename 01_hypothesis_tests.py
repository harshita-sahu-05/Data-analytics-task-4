"""Task 4 - Step 1: statistical validation of the key findings from Tasks 1-3.

PRIMARY HYPOTHESIS (stated before testing)
  Business question : Revenue dropped in Q3 2025 (Jul-Sep). Did order value really fall, or is that normal variation?
  H0 : mean order value in Q3 equals the mean order value in the other quarters of 2025
  H1 : the means differ (two-sided)
  Test: Welch two-sample t-test (unequal variances), 95% CI for the difference, robustness checks
        (Mann-Whitney U, bootstrap CI, permutation test for "the weakest quarter").

SECONDARY TESTS (the findings the story relies on), all corrected together with the Holm method.

Input : data/orders_with_segments.csv (Task 3 output; one row per order)
Output: outputs/hypothesis_tests.csv / .json, charts/*.png
Run   : python 01_hypothesis_tests.py
"""
import json
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
BASE = Path(__file__).parent
OUT, CH = BASE / "outputs", BASE / "charts"
OUT.mkdir(exist_ok=True)
CH.mkdir(exist_ok=True)
rng = np.random.default_rng(2025)
ALPHA = 0.05

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE, MUTED = "#2a78d6", "#eb6834", "#b9bdc4"
plt.rcParams.update({
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "axes.edgecolor": GRID, "axes.labelcolor": INK2, "text.color": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "axes.axisbelow": True, "font.size": 10, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left"})

df = pd.read_csv(BASE / "data" / "orders_with_segments.csv", parse_dates=["Order_Date"])
df["Weekend"] = df.Order_Date.dt.dayofweek >= 5
full = df[df.Order_Date < "2026-01-01"].copy()                       # 1 Jan 2026 holds only 5 orders
full["Q"] = full.Order_Date.dt.quarter
full["Half"] = np.where(full.Order_Date.dt.month <= 6, "H1", "H2")


# ------------------------------------------------------------------ helpers
def welch(a, b, label_a, label_b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = a.mean() - b.mean()
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = np.sqrt(va + vb)
    dof = (va + vb) ** 2 / (va ** 2 / (len(a) - 1) + vb ** 2 / (len(b) - 1))
    t = d / se
    p = 2 * stats.t.sf(abs(t), dof)
    ci = (d - stats.t.ppf(1 - ALPHA / 2, dof) * se, d + stats.t.ppf(1 - ALPHA / 2, dof) * se)
    sp = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    mw = stats.mannwhitneyu(a, b, alternative="two-sided").pvalue
    boot = np.array([rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean() for _ in range(10000)])
    return dict(n1=len(a), n2=len(b), mean1=a.mean(), mean2=b.mean(), diff=d, ci_low=ci[0], ci_high=ci[1], stat=t, dof=dof,
                p=p, effect=d / sp, effect_name="Cohen's d", mann_whitney_p=mw,
                boot_ci=(np.percentile(boot, 2.5), np.percentile(boot, 97.5)),
                mde=(stats.norm.ppf(1 - ALPHA / 2) + stats.norm.ppf(0.8)) * sp * np.sqrt(1 / len(a) + 1 / len(b)))


def two_prop(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    pp = (x1 + x2) / (n1 + n2)
    z = (p1 - p2) / np.sqrt(pp * (1 - pp) * (1 / n1 + 1 / n2))
    p = 2 * stats.norm.sf(abs(z))
    se = np.sqrt(p1 * (1 - p1) / n1 + p2 * (1 - p2) / n2)
    h = 2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2))
    return dict(n1=n1, n2=n2, p1=p1, p2=p2, diff=p1 - p2, ci_low=p1 - p2 - 1.96 * se, ci_high=p1 - p2 + 1.96 * se,
                stat=z, p=p, effect=h, effect_name="Cohen's h")


R = []   # result rows


def add(tid, name, h0, kind, res, unit, primary=False, note=""):
    R.append(dict(id=tid, primary=primary, hypothesis=name, h0=h0, test=kind, unit=unit, note=note, **res))


# ------------------------------------------------------------------ T1 PRIMARY: Q3 order value vs other quarters
q3 = full[full.Q == 3].Total_Sales
rest = full[full.Q != 3].Total_Sales
r1 = welch(q3, rest, "Q3", "other quarters")
add("T1", "Average order value in Q3 is different from the other quarters", "Mean order value Q3 = mean in other quarters",
    "Welch t-test", r1, "INR", primary=True,
    note="Primary hypothesis. Mann-Whitney U and a bootstrap CI are robustness checks (skewed data).")

# T2 gender
r2 = welch(full[full.Gender == "Male"].Total_Sales, full[full.Gender == "Female"].Total_Sales, "Male", "Female")
add("T2", "Average order value differs between male and female customers", "Mean order value male = female", "Welch t-test", r2, "INR")

# T3 weekend vs weekday
r3 = welch(full[full.Weekend].Total_Sales, full[~full.Weekend].Total_Sales, "Weekend", "Weekday")
add("T3", "Average order value differs between weekend and weekday orders", "Mean order value weekend = weekday", "Welch t-test", r3, "INR")

# T4 electronics vs rest
r4 = welch(full[full.Category == "Electronics"].Total_Sales, full[full.Category != "Electronics"].Total_Sales, "Electronics", "Other")
add("T4", "Average order value differs between Electronics and other categories", "Mean order value Electronics = other", "Welch t-test", r4, "INR")

# T5 Mobile share H1 vs H2
h1, h2 = full[full.Half == "H1"], full[full.Half == "H2"]
r5 = two_prop((h1.Product == "Mobile").sum(), len(h1), (h2.Product == "Mobile").sum(), len(h2))
add("T5", "Mobile's share of orders changed between Jan-Jun and Jul-Dec", "Mobile share H1 = H2", "Two-proportion z-test", r5, "share",
    note="Mobile was picked after looking at all six products, so correction for multiple testing matters here.")

# T6 Premium Bulk share H1 vs H2
r6 = two_prop((h1.Segment == "Premium Bulk").sum(), len(h1), (h2.Segment == "Premium Bulk").sum(), len(h2))
add("T6", "Premium Bulk's share of orders changed between Jan-Jun and Jul-Dec", "Premium Bulk share H1 = H2", "Two-proportion z-test", r6, "share")

# T7 age group vs category
real = full[~full.Age_Imputed]
ct = pd.crosstab(real.Age_Group, real.Category)
chi2, p7, dof7, _ = stats.chi2_contingency(ct)
v = np.sqrt(chi2 / (ct.values.sum() * (min(ct.shape) - 1)))
add("T7", "Category preference depends on age group", "Age group and category are independent", "Chi-square test of independence",
    dict(n1=int(ct.values.sum()), n2=None, stat=chi2, dof=dof7, p=p7, effect=v, effect_name="Cramer's V"), "orders")

# ------------------------------------------------------------------ Holm correction over the family of 7
res = pd.DataFrame(R)
order = res.p.sort_values().index
m = len(res)
holm = pd.Series(index=res.index, dtype=float)
running = 0.0
for rank, i in enumerate(order):
    running = max(running, min(1.0, (m - rank) * res.loc[i, "p"]))
    holm[i] = running
res["p_holm"] = holm
res["significant_raw"] = res.p < ALPHA
res["significant_holm"] = res.p_holm < ALPHA

# ------------------------------------------------------------------ primary: permutation test for "weakest quarter"
qrev = full.groupby("Q").Total_Sales.sum()
obs_min, obs_q = qrev.min(), qrev.idxmin()
sizes = full.groupby("Q").size().values
vals = full.Total_Sales.values
mins = np.empty(10000)
for k in range(10000):
    s = rng.permutation(vals)
    cuts = np.cumsum(sizes)[:-1]
    mins[k] = min(part.sum() for part in np.split(s, cuts))
perm_p = float((mins <= obs_min).mean())

# ------------------------------------------------------------------ monthly view of the dip
mon = full.groupby(full.Order_Date.dt.month).Total_Sales.sum() / 1e6
mon_mean, mon_sd = mon.mean(), mon.std(ddof=1)
q_aov = (full.groupby("Q").Total_Sales.mean()).round(0).to_dict()
q_orders = full.groupby("Q").size().to_dict()
q_rev = (qrev / 1e6).round(2).to_dict()

# ------------------------------------------------------------------ bootstrap CIs for the headline numbers (all 1,000 orders)
sales = df.Total_Sales.values
is_pb = (df.Segment == "Premium Bulk").values
is_el = (df.Category == "Electronics").values
k20 = int(round(len(df) * 0.2))
B = {"pb_share": [], "pb_order_share": [], "top20": [], "electronics": []}
for _ in range(5000):
    ix = rng.integers(0, len(df), len(df))
    s, pb, el = sales[ix], is_pb[ix], is_el[ix]
    B["pb_share"].append(s[pb].sum() / s.sum() * 100)
    B["pb_order_share"].append(pb.mean() * 100)
    B["top20"].append(np.sort(s)[::-1][:k20].sum() / s.sum() * 100)
    B["electronics"].append(s[el].sum() / s.sum() * 100)
boot = {k: dict(low=float(np.percentile(v, 2.5)), high=float(np.percentile(v, 97.5)), mean=float(np.mean(v))) for k, v in B.items()}
boot["pb_share"]["point"] = float(sales[is_pb].sum() / sales.sum() * 100)
boot["pb_order_share"]["point"] = float(is_pb.mean() * 100)
boot["top20"]["point"] = float(np.sort(sales)[::-1][:k20].sum() / sales.sum() * 100)
boot["electronics"]["point"] = float(sales[is_el].sum() / sales.sum() * 100)

# ------------------------------------------------------------------ sample size for the recommended A/B pilot (Value Light "add a second unit" offer)
vl = df[df.Segment == "Value Light"].Total_Sales
zsum = stats.norm.ppf(1 - ALPHA / 2) + stats.norm.ppf(0.8)
pilot = dict(mean=float(vl.mean()), sd=float(vl.std(ddof=1)),
             n_per_arm={f"{int(l * 100)}pct_lift": int(np.ceil(2 * (zsum * vl.std(ddof=1)) ** 2 / (l * vl.mean()) ** 2)) for l in (0.10, 0.15, 0.20, 0.30)})

# ------------------------------------------------------------------ outputs
def fmt_row(r):
    out = dict(id=r["id"], primary=r["primary"], hypothesis=r["hypothesis"], test=r["test"], n=f'{int(r["n1"])}' + (f' vs {int(r["n2"])}' if pd.notna(r["n2"]) else ""),
               estimate=None, ci95=None, effect=f'{r["effect_name"]} = {r["effect"]:.2f}', p_value=r["p"], p_holm=r["p_holm"],
               significant_raw=bool(r["significant_raw"]), significant_holm=bool(r["significant_holm"]))
    if r["unit"] == "INR":
        out["estimate"] = f'{r["diff"]:+,.0f} (means {r["mean1"]:,.0f} vs {r["mean2"]:,.0f})'
        out["ci95"] = f'{r["ci_low"]:+,.0f} to {r["ci_high"]:+,.0f}'
    elif r["unit"] == "share":
        out["estimate"] = f'{r["diff"] * 100:+.1f} pts ({r["p1"] * 100:.1f}% vs {r["p2"] * 100:.1f}%)'
        out["ci95"] = f'{r["ci_low"] * 100:+.1f} to {r["ci_high"] * 100:+.1f} pts'
    else:
        out["estimate"] = f'chi-square = {r["stat"]:.1f}, {int(r["dof"])} dof'
        out["ci95"] = "n/a"
    return out


table = pd.DataFrame([fmt_row(r) for _, r in res.iterrows()])
table.round(4).to_csv(OUT / "hypothesis_tests.csv", index=False)

J = dict(
    alpha=ALPHA, family_size=m,
    primary=dict(q3_n=int(r1["n1"]), rest_n=int(r1["n2"]), q3_mean=r1["mean1"], rest_mean=r1["mean2"], diff=r1["diff"],
                 diff_pct=r1["diff"] / r1["mean2"] * 100, ci=[r1["ci_low"], r1["ci_high"]],
                 ci_pct=[r1["ci_low"] / r1["mean2"] * 100, r1["ci_high"] / r1["mean2"] * 100], t=r1["stat"], dof=r1["dof"], p=r1["p"],
                 d=r1["effect"], mann_whitney_p=r1["mann_whitney_p"], boot_ci=list(r1["boot_ci"]),
                 mde=r1["mde"], mde_pct=r1["mde"] / r1["mean2"] * 100),
    permutation=dict(weakest_quarter=int(obs_q), weakest_revenue_m=obs_min / 1e6, p=perm_p, mean_min_m=float(mins.mean() / 1e6),
                     p5_min_m=float(np.percentile(mins, 5) / 1e6)),
    bootstrap_headlines=boot, ab_pilot=pilot,
    quarters=dict(revenue_m=q_rev, orders={int(k): int(v) for k, v in q_orders.items()}, aov=q_aov),
    monthly=dict(values_m={int(k): round(float(v), 2) for k, v in mon.items()}, mean_m=float(mon_mean), sd_m=float(mon_sd)),
    tests=[{k: (v if not isinstance(v, (np.floating, np.integer, np.bool_)) else v.item()) for k, v in r.items() if k != "boot_ci"} for r in res.to_dict("records")],
)
(OUT / "hypothesis_tests.json").write_text(json.dumps(J, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)), encoding="utf-8")

# ------------------------------------------------------------------ charts
# 1. monthly revenue with Q3 highlighted
fig, ax = plt.subplots(figsize=(8.6, 4))
mn = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
cols = [ORANGE if m_ in (7, 8, 9) else BLUE for m_ in mon.index]
ax.axhspan(mon_mean - mon_sd, mon_mean + mon_sd, color=MUTED, alpha=0.3, lw=0, zorder=1, label="Average +/- 1 SD")
ax.bar(mn, mon.values, color=cols, width=0.65, zorder=3)
ax.axhline(mon_mean, color=INK, lw=1.2, ls="--", zorder=4, label=f"Average of the 12 months ({mon_mean:.1f}M)")
ax.legend(frameon=False, loc="upper center", ncol=2, fontsize=9)
for x, v in zip(range(12), mon.values):
    ax.text(x, v + 0.12, f"{v:.1f}", ha="center", fontsize=8.5, color=INK2, zorder=5)
ax.set_ylabel("Revenue (INR million)")
ax.set_ylim(0, mon.max() * 1.25)
ax.grid(axis="x", visible=False)
ax.set_title("Monthly revenue, 2025 (Q3 in orange)")
fig.savefig(CH / "02_monthly_revenue_q3.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# 2. forest plot of mean order value differences
fr = res[res.unit == "INR"].copy()
fig, ax = plt.subplots(figsize=(8.2, 3.6))
labels = ["Q3 vs other quarters", "Male vs female", "Weekend vs weekday", "Electronics vs other"]
y = np.arange(len(fr))[::-1]
for yi, (_, r), lab in zip(y, fr.iterrows(), labels):
    ax.plot([r.ci_low / 1e3, r.ci_high / 1e3], [yi, yi], color=BLUE, lw=2.2, solid_capstyle="round")
    ax.plot(r["diff"] / 1e3, yi, "o", color=BLUE, ms=7, markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.text(r.ci_high / 1e3 + 1.5, yi, f"{r['diff'] / 1e3:+.1f}K  (p = {r.p:.2f})", va="center", fontsize=9, color=INK2)
ax.axvline(0, color=INK, lw=1)
ax.set_yticks(y)
ax.set_yticklabels(labels)
ax.set_xlabel("Difference in average order value, INR thousand (dot = estimate, line = 95% confidence interval)")
ax.set_xlim(-55, 70)
ax.grid(axis="y", visible=False)
ax.set_title("Order value differences: every interval includes zero")
fig.savefig(CH / "03_forest_order_value.png", dpi=160, bbox_inches="tight")
plt.close(fig)

# 3. permutation histogram
fig, ax = plt.subplots(figsize=(8.2, 3.9))
ax.hist(mins / 1e6, bins=40, color=MUTED, edgecolor=SURFACE)
ax.axvline(obs_min / 1e6, color=ORANGE, lw=2.2)
ax.text(obs_min / 1e6 - 0.12, ax.get_ylim()[1] * 0.9, f"Real weakest quarter\n(Q{obs_q}): {obs_min / 1e6:.1f}M", color=ORANGE, fontsize=9.5, fontweight="bold", ha="right", va="top")
ax.set_xlabel("Revenue of the weakest quarter after shuffling order values (INR million)")
ax.set_ylabel("Shuffles (of 10,000)")
ax.grid(axis="x", visible=False)
ax.set_title(f"A weakest quarter as low as Q3 appears in {perm_p * 100:.0f}% of random shuffles")
fig.savefig(CH / "04_permutation_weakest_quarter.png", dpi=160, bbox_inches="tight")
plt.close(fig)

pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_colwidth", 70)
print(table[["id", "hypothesis", "n", "estimate", "ci95", "effect", "p_value", "p_holm", "significant_holm"]].round(4).to_string(index=False))
print(json.dumps(J["primary"], indent=1))
print(J["permutation"], J["quarters"], J["monthly"])
