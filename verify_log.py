"""Fails if a key number from checks.py is missing from ERROR_LOG.md, or if ai_answers.md no longer holds the raw answers verbatim."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
R = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
log = (ROOT / "ERROR_LOG.md").read_text(encoding="utf-8")
answers = (ROOT / "ai_answers.md").read_text(encoding="utf-8").replace("\r\n", "\n")

q1, q2, q3, q4, q5, q6, q7, q8, q10, q11, q12, q13, q15 = (R[k] for k in ["q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q10", "q11", "q12", "q13", "q15"])
must = {
    "Q1 full mean": f"{q1['full_mean']}", "Q1 first50": f"{q1['first50_mean']}", "Q1 pct": f"{q1['share_boot_below_ai']}%",
    "Q2 full": f"{q2['men_higher']}%", "Q3 true": f"{q3['full_val']}", "Q3 true name": "QUEST PAY SOLUTIONS",
    "Q4 median": f"{q4['median_bonus_gap']}", "Q4 mean": f"{q4['mean_bonus_gap']}", "Q4 missing": f"{q4['n_missing']:,}",
    "Q4 outlier": f"{q4['min_median_bonus']:,.0f}",
    "Q5 band1": f"{q5['by_band'][0]['median']}", "Q5 band4": f"{q5['by_band'][3]['median']}", "Q5 band5": f"{q5['by_band'][4]['median']}",
    "Q6 spearman": f"{q6['spearman']}", "Q6 pearson": f"{q6['pearson']}",
    "Q7 top": q7["top5"][0]["industry"], "Q7 multi": f"{q7['multi']:,}",
    "Q8 full": f"{q8['unweighted']}", "Q8 weighted": f"{q8['weighted_est']}",
    "Q10 unpaired": f"{q10['unpaired_change']}", "Q10 paired": f"{q10['paired_mean_change']}", "Q10 sample": f"{q10['s25'] - q10['s23']:.2f}",
    "Q11": f"{q11['pct_late']}%", "Q12": f"{q12['cagr']}%", "Q13": f"{q13['full_worst'][0]['value']}", "Q15": f"{q15['compound']}",
}
bad = [k for k, v in must.items() if v not in log]
if bad:
    print("ERROR_LOG.md is missing numbers from the latest checks:", ", ".join(f"{k} ({must[k]})" for k in bad))
    sys.exit(1)
for tag in ("A", "B"):
    raw = (ROOT / "ai_input" / f"raw_answers_{tag}.md").read_text(encoding="utf-8").replace("\r\n", "\n").strip()
    if raw not in answers:
        print(f"ai_answers.md no longer contains ai_input/raw_answers_{tag}.md verbatim")
        sys.exit(1)
print(f"verify_log: {len(must)} key numbers found in ERROR_LOG.md; raw AI answers A and B present verbatim in ai_answers.md")
