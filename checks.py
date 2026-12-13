"""Checks every naive AI answer against the FULL source files.
One function per question. Every number in ERROR_LOG.md comes from the output of this file.
Prints a readable report and writes results/results.json."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent
RAW = ROOT / "data" / "raw"
R = {}  # key facts, written to results/results.json


def say(*a):
    print(*a)


def head(q, title):
    say(f"\n{'=' * 78}\nQ{q}: {title}\n{'=' * 78}")


def gpg(year):
    return pd.read_csv(RAW / f"gpg_{year}.csv")


def ons(name):
    """ONS generator CSVs: 7 metadata lines, then 'period','value' rows. Annual, quarterly and monthly rows share one column."""
    df = pd.read_csv(RAW / name, skiprows=7, names=["period", "value"], quotechar='"')
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"]).reset_index(drop=True)
    p = df["period"].astype(str)
    df["kind"] = np.where(p.str.fullmatch(r"\d{4}"), "annual", np.where(p.str.contains("Q"), "quarter", "month"))
    return df


g23, g24, g25 = gpg(2023), gpg(2024), gpg(2025)
MED, MEAN = "DiffMedianHourlyPercent", "DiffMeanHourlyPercent"


def by_division(ex, key):
    """Median gap per 2-digit SIC division, 30+ employers. Ties on the median are broken by n then code, so the output is the same on every machine."""
    t = ex.groupby(key)[MED].agg(n="count", median="median").query("n >= 30").reset_index()
    return t.sort_values(["median", "n", key], ascending=[False, False, True]).set_index(key).round(2)


first50 = g24.head(50)

# ---------------------------------------------------------------- Q1
head(1, "Average median hourly gap, 2024 file")
full_mean, full_med = g24[MED].mean(), g24[MED].median()
f50 = first50[MED].mean()
rng = np.random.default_rng(0)
(ROOT / "results").mkdir(exist_ok=True)
boot = np.array([g24[MED].sample(50, random_state=int(s)).mean() for s in rng.integers(0, 10**9, 2000)])
pd.Series(boot).to_csv(ROOT / "results" / "random50_means.csv", index=False, header=["mean_of_random_50"])
R["q1"] = dict(n=len(g24), full_mean=round(full_mean, 2), full_median=round(full_med, 2), first50_mean=round(f50, 2),
               first50_median=round(first50[MED].median(), 2), boot_p5=round(np.percentile(boot, 5), 2),
               boot_p95=round(np.percentile(boot, 95), 2), share_boot_below_ai=round((boot <= f50).mean() * 100, 1))
say(f"employers in file: {len(g24)}")
say(f"AI figure reproduced from first 50 rows: mean {f50:.2f}, median {first50[MED].median():.2f}")
say(f"FULL file: mean {full_mean:.2f}, median {full_med:.2f}")
say(f"2,000 random 50-row samples: 5th to 95th percentile of the mean = {R['q1']['boot_p5']} to {R['q1']['boot_p95']}")
say(f"share of random samples with a mean at or below the AI's {f50:.2f}: {R['q1']['share_boot_below_ai']}%")
say(f"first-50 rows are sorted by name: first {first50.EmployerName.iloc[0]!r}, last {first50.EmployerName.iloc[-1]!r}")
_n = g24.EmployerName.str.upper().values
R["q1"]["name_order_breaks"] = int((_n[1:] < _n[:-1]).sum())
say(f"file is in name order: only {R['q1']['name_order_breaks']} order breaks in {len(g24)} rows, so the first 50 rows are all names that sort first (symbols, digits, early 'A')")

# ---------------------------------------------------------------- Q2
head(2, "Share of employers where men's median hourly pay is higher")
m = g24[MED]
R["q2"] = dict(men_higher=round((m > 0).mean() * 100, 1), equal=round((m == 0).mean() * 100, 1), women_higher=round((m < 0).mean() * 100, 1),
               first50_men_higher=round((first50[MED] > 0).mean() * 100, 1), first50_equal=round((first50[MED] == 0).mean() * 100, 1),
               first50_women_higher=round((first50[MED] < 0).mean() * 100, 1))
say(f"FULL: men higher {R['q2']['men_higher']}%, equal {R['q2']['equal']}%, women higher {R['q2']['women_higher']}%")
say(f"first 50 (AI): men higher {R['q2']['first50_men_higher']}%, equal {R['q2']['first50_equal']}%, women higher {R['q2']['first50_women_higher']}%")

# ---------------------------------------------------------------- Q3
head(3, "Biggest median gap in favour of women")
lo = g24.nsmallest(3, MED)[["EmployerName", MED, MEAN, "EmployerSize"]]
say("FULL file, 3 lowest median gaps:\n" + lo.to_string(index=False))
lo50 = first50.nsmallest(1, MED)[["EmployerName", MED]]
say("first 50 rows, lowest median gap (AI's answer):\n" + lo50.to_string(index=False))
say(f"bounds check: DiffMedianHourlyPercent min {g24[MED].min()}, max {g24[MED].max()}; values at exactly 100 or -100: {(g24[MED].abs() == 100).sum()}")
R["q3"] = dict(full_name=lo.iloc[0, 0], full_val=float(lo.iloc[0, 1]), first50_name=lo50.iloc[0, 0], first50_val=float(lo50.iloc[0, 1]),
               mean_gap_min=float(g24[MEAN].min()), mean_gap_min_name=g24.loc[g24[MEAN].idxmin(), "EmployerName"],
               full_count_below_minus50=int((g24[MED] < -50).sum()))

# ---------------------------------------------------------------- Q4
head(4, "Average bonus gap")
b = g24["DiffMeanBonusPercent"]
bm = g24["DiffMedianBonusPercent"]
nobonus = g24["DiffMeanBonusPercent"].isna()
both_zero = ((g24.MaleBonusPercent == 0) & (g24.FemaleBonusPercent == 0))
lo_t, hi_t = b.quantile([0.05, 0.95])
R["q4"] = dict(n_missing=int(nobonus.sum()), n_have=int(b.notna().sum()), pct_missing=round(nobonus.mean() * 100, 1),
               mean_bonus_gap=round(b.mean(), 2), median_bonus_gap=round(b.median(), 2), mean_of_median_bonus=round(bm.mean(), 2),
               median_of_median_bonus=round(bm.median(), 2), trimmed_mean=round(b[(b >= lo_t) & (b <= hi_t)].mean(), 2),
               missing_and_both_bonus_zero=int((nobonus & both_zero).sum()),
               f50_n=int(first50.DiffMeanBonusPercent.notna().sum()), f50_mean=round(first50.DiffMeanBonusPercent.mean(), 2),
               f50_median=round(first50.DiffMeanBonusPercent.median(), 2), f50_median_of_median=round(first50.DiffMedianBonusPercent.median(), 2),
               f50_mean_of_median=round(first50.DiffMedianBonusPercent.mean(), 2))
say(f"missing bonus gap: {R['q4']['n_missing']} of {len(g24)} ({R['q4']['pct_missing']}%)")
say(f"of those missing, both male and female bonus % are 0: {R['q4']['missing_and_both_bonus_zero']}")
say(f"FULL mean bonus gap (mean measure): mean {R['q4']['mean_bonus_gap']}, median {R['q4']['median_bonus_gap']}, 5-95% trimmed mean {R['q4']['trimmed_mean']}")
say(f"FULL median bonus gap (median measure): mean {R['q4']['mean_of_median_bonus']}, median {R['q4']['median_of_median_bonus']}")
R["q4"].update(min_median_bonus=float(bm.min()), n_median_bonus_below_minus1000=int((bm < -1000).sum()), n_median_bonus_below_minus100=int((bm < -100).sum()),
                n_mean_bonus_below_minus100=int((b < -100).sum()), n_mean_bonus_both_over100=int((b > 100).sum()))
say(f"outliers: lowest median bonus gap {bm.min():,.0f}%; {R['q4']['n_median_bonus_below_minus1000']} employers below -1000%; {R['q4']['n_median_bonus_below_minus100']} below -100%")
say(f"first 50 rows reproduce AI: n={R['q4']['f50_n']}, mean of mean-gap {R['q4']['f50_mean']}, mean of median-gap {R['q4']['f50_mean_of_median']}, median of mean-gap {R['q4']['f50_median']}")

# ---------------------------------------------------------------- Q5
head(5, "Gap by employer size band")
order = ["Less than 250", "250 to 499", "500 to 999", "1,000 to 4,999", "5,000 to 19,999", "20,000 or more"]
by = g24.groupby("EmployerSize")[MED].agg(n="count", mean="mean", median="median").reindex(order).round(2)
by50 = first50.groupby("EmployerSize")[MED].agg(n="count", mean="mean").reindex(order).round(2)
say("FULL file by band:\n" + by.to_string())
say("first 50 rows by band (AI):\n" + by50.to_string())
g24["size_rank"] = g24.EmployerSize.map({k: i for i, k in enumerate(order)})
rho = g24[["size_rank", MED]].corr(method="spearman").iloc[0, 1]
say(f"Spearman correlation, size band rank vs median gap, full file: {rho:.3f}")
R["q5"] = dict(by_band=by.reset_index().to_dict("records"), by_band_first50=by50.reset_index().fillna(0).to_dict("records"), spearman=round(rho, 3))

# ---------------------------------------------------------------- Q6
head(6, "Does the bonus gap cause the hourly gap?")
both = g24[[MED, "DiffMedianBonusPercent", MEAN, "DiffMeanBonusPercent"]].dropna()
sp = both[[MED, "DiffMedianBonusPercent"]].corr(method="spearman").iloc[0, 1]
pe = both[[MED, "DiffMedianBonusPercent"]].corr(method="pearson").iloc[0, 1]
sp50 = first50[[MED, "DiffMedianBonusPercent"]].dropna().corr(method="spearman").iloc[0, 1]
say(f"FULL file, employers with both gaps: n={len(both)}; Spearman {sp:.3f}; Pearson {pe:.3f}")
say(f"first 50 rows Spearman: {sp50:.3f}")
within = g24.dropna(subset=["DiffMedianBonusPercent"]).groupby("EmployerSize")[[MED, "DiffMedianBonusPercent"]].apply(
    lambda d: d.corr(method="spearman").iloc[0, 1]).round(3)
say("Spearman within each size band (so size cannot explain the link):\n" + within.to_string())
R["q6"] = dict(n=len(both), spearman=round(sp, 3), pearson=round(pe, 3), spearman_first50=round(sp50, 3), within=within.to_dict())
say("A correlation is the most this data can show. It has no pay-policy, role or hours data, so it cannot test cause.")

# ---------------------------------------------------------------- Q7
head(7, "Industry (SIC code) with the biggest gap")
sic = g24[["EmployerId", "EmployerName", "SicCodes", MED]].copy()
sic["code"] = sic.SicCodes.fillna("").str.split(",")
ex = sic.explode("code")
ex["code"] = ex.code.str.strip()
ex = ex[ex.code != ""]
n_codes = len(ex)
short = int((ex.code.str.len() == 4).sum())
ex["code5"] = ex.code.str.zfill(5)
ex["div"] = ex.code5.str[:2]
ex["div_wrong"] = ex.code.str[:2]  # what you get if the lost leading zero is not restored
multi = sic.SicCodes.fillna("").str.contains(",").sum()
div = by_division(ex, "div")
say(f"employers with no SIC code: {int(sic.SicCodes.isna().sum())}; with 2+ codes: {int(multi)}; code rows after splitting: {n_codes}")
say(f"codes with only 4 digits (leading zero lost, sections 01 to 09): {short}")
NAMES = {"41": "Construction of buildings", "66": "Auxiliary financial and insurance activities", "43": "Specialised construction activities",
         "42": "Civil engineering", "85": "Education", "88": "Social work without accommodation", "93": "Sports, amusement and recreation", "80": "Security and investigation"}  # SIC 2007 division names (ONS)
div.insert(0, "industry", [NAMES.get(i, "") for i in div.index])
say("Top 5 divisions (2-digit SIC), at least 30 employers, median of median gap:\n" + div.head(5).to_string())
say("Bottom 3:\n" + div.tail(3).to_string())
raw_div = by_division(ex, "div_wrong")
say("Same top 3 if the lost leading zero is NOT restored (wrong division labels):\n" + raw_div.head(3).to_string())
one_each = ex.groupby("EmployerId").size()
say(f"employers counted more than once in a division table: {(one_each > 1).sum()} ({(one_each > 1).mean() * 100:.1f}% of employers with a code)")
x50 = first50.sort_values(MED, ascending=False).head(1)[["EmployerName", "SicCodes", MED]]
say("first-50 largest median gap (AI said 2 Excel (Holdings) Ltd):\n" + x50.to_string(index=False))
R["q7"] = dict(no_code=int(sic.SicCodes.isna().sum()), multi=int(multi), code_rows=n_codes, short_codes=short,
               top5=div.head(5).reset_index().to_dict("records"), top_raw3=raw_div.head(3).reset_index().to_dict("records"),
               employers_multi_div=int((one_each > 1).sum()), n_divisions_ge30=len(div), f50_top_name=x50.iloc[0, 0], f50_top_val=float(x50.iloc[0, 2]))

# ---------------------------------------------------------------- Q8
head(8, "Women's share of the top pay quartile")
w = {"Less than 250": 150, "250 to 499": 375, "500 to 999": 750, "1,000 to 4,999": 3000, "5,000 to 19,999": 12500, "20,000 or more": 30000}
g24["mid"] = g24.EmployerSize.map(w)
unw = g24.FemaleTopQuartile.mean()
wtd = np.average(g24.FemaleTopQuartile, weights=g24.mid)
est_jobs = g24.mid.sum()
R["q8"] = dict(unweighted=round(unw, 2), weighted_est=round(wtd, 2), first50_unweighted=round(first50.FemaleTopQuartile.mean(), 2),
               est_headcount_millions=round(est_jobs / 1e6, 1), male_plus_female_off=int(((g24.MaleTopQuartile + g24.FemaleTopQuartile - 100).abs() > 0.2).sum()))
say(f"FULL, each employer counted once: {unw:.2f}%")
say(f"FULL, weighted by employer-size band midpoints (rough, bands not exact headcounts): {wtd:.2f}%")
say(f"first 50 (AI): {R['q8']['first50_unweighted']}%")
say(f"approx employees covered by file (midpoints): {est_jobs / 1e6:.1f} million; employers with male+female top quartile not summing to 100: {R['q8']['male_plus_female_off']}")

# ---------------------------------------------------------------- Q9
head(9, "UK overall gender pay gap from this file")
sz = g24.EmployerSize.value_counts().reindex(order)
say("employers per size band:\n" + sz.to_string())
say(f"file mean of mean gap {g24[MEAN].mean():.2f}, file mean of median gap {g24[MED].mean():.2f}")
say(f"weighted by band midpoints: mean-gap {np.average(g24[MEAN], weights=g24.mid):.2f}, median-gap {np.average(g24[MED], weights=g24.mid):.2f}")
say(f"first 50 rows reproduce AI: mean of mean-gap {first50[MEAN].mean():.2f}, mean of median-gap {first50[MED].mean():.2f}")
say("Scope: every size band except the first is 250 or more staff, so this file is employers over a size line, not the whole workforce.")
R["q9"] = dict(less_than_250=int(sz.iloc[0]), n=len(g24), weighted_mean_gap=round(np.average(g24[MEAN], weights=g24.mid), 2),
               weighted_median_gap=round(np.average(g24[MED], weights=g24.mid), 2), unweighted_mean_gap=round(g24[MEAN].mean(), 2))

# ---------------------------------------------------------------- Q10
head(10, "Has the gap improved, 2023 file to 2025 file?")
a, c = g23.set_index("EmployerId"), g25.set_index("EmployerId")
common = a.index.intersection(c.index)
paired = (c.loc[common, MED] - a.loc[common, MED])
f23, f25 = g23.head(50), g25.head(50)
R["q10"] = dict(n23=len(g23), n25=len(g25), in_both=len(common), only23=len(a.index.difference(c.index)), only25=len(c.index.difference(a.index)),
                mean23=round(g23[MED].mean(), 2), mean25=round(g25[MED].mean(), 2), unpaired_change=round(g25[MED].mean() - g23[MED].mean(), 2),
                median23=round(g23[MED].median(), 2), median25=round(g25[MED].median(), 2),
                paired_mean_change=round(paired.mean(), 2), paired_median_change=round(paired.median(), 2),
                paired_share_improved=round((paired < 0).mean() * 100, 1),
                s23=round(f23[MED].mean(), 2), s25=round(f25[MED].mean(), 2),
                s_common=len(f23.EmployerId.isin(f25.EmployerId)[f23.EmployerId.isin(f25.EmployerId)]))
sc = f23.merge(f25, on="EmployerId", suffixes=("_23", "_25"))
R["q10"]["sample_paired_n"] = len(sc)
R["q10"]["sample_paired_change"] = round((sc[MED + "_25"] - sc[MED + "_23"]).mean(), 2)
say(f"employers: 2023 {len(g23)}, 2025 {len(g25)}, in both {len(common)}, only 2023 {R['q10']['only23']}, only 2025 {R['q10']['only25']}")
say(f"FULL, all employers each year: mean median-gap 2023 {R['q10']['mean23']}, 2025 {R['q10']['mean25']}, change {R['q10']['unpaired_change']}")
say(f"FULL, same employers only (n={len(common)}): mean change {R['q10']['paired_mean_change']}, median change {R['q10']['paired_median_change']}, share with a smaller gap {R['q10']['paired_share_improved']}%")
say(f"first 50 reproduce AI: 2023 {R['q10']['s23']}, 2025 {R['q10']['s25']}; employers in both samples {len(sc)}; paired change {R['q10']['sample_paired_change']}")

# ---------------------------------------------------------------- Q11
head(11, "Share of employers reporting late")
late = g24.SubmittedAfterTheDeadline.astype(str).str.lower() == "true"
f50late = first50[first50.SubmittedAfterTheDeadline.astype(str).str.lower() == "true"]
R["q11"] = dict(n_late=int(late.sum()), pct_late=round(late.mean() * 100, 2), f50_late=len(f50late), f50_names=f50late.EmployerName.tolist())
say(f"FULL: {late.sum()} of {len(g24)} late = {late.mean() * 100:.2f}%")
say(f"first 50: {len(f50late)} late = {len(f50late) / 50 * 100:.0f}%: {f50late.EmployerName.tolist()}")

# ---------------------------------------------------------------- Retail
ann = ons("ons_retail_j5ek.csv")
A = ann[ann.kind == "annual"].copy()
A["year"] = A.period.astype(int)
A = A.set_index("year").value
A_growth = (A.pct_change() * 100)

head(12, "Average annual growth of retail volume, 1996 to latest year")
yrs = A.index.max() - A.index.min()
cagr = ((A.loc[A.index.max()] / A.loc[A.index.min()]) ** (1 / yrs) - 1) * 100
R["q12"] = dict(first_year=int(A.index.min()), last_year=int(A.index.max()), first=float(A.iloc[0]), last=float(A.iloc[-1]),
                cagr=round(cagr, 2), arith_mean=round(A_growth.mean(), 2), total=round((A.iloc[-1] / A.iloc[0] - 1) * 100, 1))
mon = ann[ann.kind == "month"]
R["q12"]["latest_month"] = mon.period.iloc[-1]
R["q12"]["latest_month_value"] = float(mon.value.iloc[-1])
say(f"annual index {R['q12']['first_year']}={R['q12']['first']}, {R['q12']['last_year']}={R['q12']['last']}; total change {R['q12']['total']}%")
say(f"compound annual growth (CAGR): {cagr:.2f}%; arithmetic mean of yearly % changes: {A_growth.mean():.2f}%")
say(f"latest month in the file: {R['q12']['latest_month']} = {R['q12']['latest_month_value']}")

head(13, "Biggest monthly fall in retail volume")
mom = pd.read_csv(RAW / "ons_retail_j5ec_mom.csv", skiprows=7, names=["period", "value"])
mom["value"] = pd.to_numeric(mom.value, errors="coerce")
mom = mom.dropna().reset_index(drop=True)
say(f"monthly rows: {len(mom)}, first {mom.period.iloc[0]}, last {mom.period.iloc[-1]}")
say("5 biggest monthly falls, full series:\n" + mom.nsmallest(5, "value").to_string(index=False))
w50 = mom.head(50)
say(f"AI saw rows {w50.period.iloc[0]} to {w50.period.iloc[-1]}; biggest falls in that window:\n" + w50.nsmallest(3, "value").to_string(index=False))
# integrity: published month-on-month vs change implied by the index file
idx = mon.set_index("period").value
imp = (idx.pct_change() * 100).round(1)
j = pd.concat([imp.rename("implied"), mom.set_index("period").value.rename("published")], axis=1).dropna()
say(f"integrity check: published m/m vs m/m implied by the index file, max abs difference {abs(j.implied - j.published).max():.2f} points over {len(j)} months (index rounded to 1 decimal)")
R["q13"] = dict(full_worst=mom.nsmallest(5, "value").to_dict("records"), window_worst=w50.nsmallest(3, "value").to_dict("records"),
                window=[w50.period.iloc[0], w50.period.iloc[-1]], n_months=len(mom), integrity_max_diff=round(abs(j.implied - j.published).max(), 2))

head(14, "Strongest annual growth")
top = A_growth.dropna().sort_values(ascending=False).head(3).round(2)
say("top 3 years by % growth in the annual index:\n" + top.to_string())
R["q14"] = dict(top3={int(k): float(v) for k, v in top.items()})

head(15, "Fall over 2022 and 2023 combined")
v21, v22, v23 = A.loc[2021], A.loc[2022], A.loc[2023]
comp = (v23 / v21 - 1) * 100
add = ((v22 / v21 - 1) + (v23 / v22 - 1)) * 100
R["q15"] = dict(v21=float(v21), v22=float(v22), v23=float(v23), compound=round(comp, 2), summed=round(add, 2),
                y22=round((v22 / v21 - 1) * 100, 2), y23=round((v23 / v22 - 1) * 100, 2))
say(f"2021 {v21}, 2022 {v22}, 2023 {v23}: 2022 {R['q15']['y22']}%, 2023 {R['q15']['y23']}%; compounded {comp:.2f}%, simple sum {add:.2f}%")

(ROOT / "results").mkdir(exist_ok=True)
(ROOT / "results" / "results.json").write_text(json.dumps(R, indent=1, default=str))
say("\nwrote results/results.json")
