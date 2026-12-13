# ERROR LOG: 30 AI answers, 16 wrong, and how the checks caught them

15 questions, answered twice by a stand-in AI that saw only a 50-row sample (see `ai_answers.md`). Every "true result" below is printed by `checks.py` (full output in `results/checks_output.txt`). Data: UK gender pay gap files (2023, 2024, 2025 snapshots) and two ONS retail series. Sources in `data/SOURCES.md`.

## Tally

| | Run A: normal answer | Run B: one-line headline | Both runs |
|---|---|---|---|
| Correct | 8 | 6 | 14 |
| Wrong number, because the 50-row sample is not the file | 7 | 6 | 13 |
| Wrong number and wrong direction | 0 | 2 (Q4, Q10) | 2 |
| Unsupported: one employer presented as an industry | 0 | 1 (Q7) | 1 |
| Wrong method as the main error | 0 | 0 | 0 |
| **Wrong in total** | **7** | **9** | **16** |

Read this honestly:

- Almost every error has one root cause: the AI was shown 50 rows and answered about 11,316. In Run A the AI labelled its numbers as sample numbers on all 7 wrong answers, and on most it said the full file could differ. A reader who skips the caveat takes away a wrong number.
- Run B removed the caveats. It got two answers wrong in direction (Q4, Q10) that Run A had hedged correctly. Asking for a one-line answer made the AI worse.
- I found no arithmetic mistakes. Every sample number I re-ran reproduced exactly (7.37, 72%, -6.0, -3.18, 21.58, 38.54, 8.24, 6.46, 7.33, 5 late names, and the band means in Q5). The errors came from what the AI was given, not from how it calculated.
- 14 of 30 answers were correct. 3 of the correct ones (Q7, Q9, Q13 in Run A) were correct because the AI refused to answer. A refusal was the best answer there.
- I designed these questions after looking at the structure of the full files, to hit common traps. So 16 of 30 is not an estimate of how often AI is wrong in general.

## Run A: the 15 cases (normal chat answer)

Verdict key: **OK** correct, **WRONG** wrong number, **WRONG-DIR** wrong direction, **UNSUP** unsupported.

| Q | Question | AI answer (Run A, shortened) | Check run | True result (from code) | Error type | How a junior would catch it | Standard check |
|---|---|---|---|---|---|---|---|
| 1 | Average median hourly gap, 2024 file | 7.37% for the 50 rows, "treat it as those 50 rows only" | `checks.py` Q1: mean and median over all 11,316 rows. 2,000 random 50-row samples. Is the file sorted? | Full mean **11.21%**, median 8.4%. 90% of random 50-row samples give 7.96 to 14.58. Only **2.7%** are as low as 7.37. The file is in name order (25 order breaks in 11,316 rows), so the first 50 are names that sort first. | **WRONG**: sample is not the file | Ask "which rows did you use?" Look at the first rows: they are alphabetical. | Recompute any headline number on the full file. Never accept a number from `head()`. |
| 2 | Share of employers where men's median pay is higher | 72% (36 of 50), "wouldn't read 72% as the share across all employers" | Share of `DiffMedianHourlyPercent` above, equal to and below 0 | **77.5%** men higher, 8.6% equal, 13.9% women higher | **WRONG**: sample is not the file (same conclusion, "most employers") | Count rows in the sample: 50 is small and sorted | Report the share with its row count, from the full file |
| 3 | Employer with the biggest gap in favour of women | 3M United Kingdom PLC, -6.0% | Lowest 3 values of the column over all rows. Bounds check | **QUEST PAY SOLUTIONS NE LIMITED, -122.0%**. Next: CHASE MEDICAL -95.12%, INDIGO SUN RETAIL -92.9%. Column runs from -122.0 to 100.0 | **WRONG**: sample is not the file | A max or min over 50 rows is the weakest statistic there is | Take extremes from the full file, then look at those rows. Check bounds |
| 4 | Average bonus gap | Would not quote -3.18 (mean of the mean-bonus column) or -53.14 (mean of the median-bonus column). Said the median employer has a bonus gap of 21.6 | Missing count, mean, median, 5-95% trimmed mean, min, over all rows | 2,749 of 11,316 (**24.3%**) have no bonus gap (the AI saw 12 of 50 = 24%, so it was right to flag it). Mean of the mean-gap **15.54**, median **29.1**, trimmed mean 26.94. The median-gap column has one value of **-7,729,900** and 45 below -1000%, so its mean is -922.57 | **WRONG**: sample is not the file (median 21.6 vs 29.1). The AI did handle missing values and skew correctly | Print `min`, `max`, `count` before any average. A min of -7.7 million is visible in one line | Per column: count, missing, min, max, mean AND median before using any average |
| 5 | Do bigger employers have bigger gaps? | Band means 7.1, 8.5, 10.8, 3.7, 2.4 (n of 6, 27, 5, 10, 2). "No clear pattern", would not conclude | `groupby(EmployerSize)`: n, mean, median. Rank correlation of band against gap | Means: 8.21, 11.67, 12.07, 10.45, 9.05, 7.23 (n 473, 4,898, 2,902, 2,431, 543, 69). Medians: 4.62, 9.07, 9.2, 7.4, 7.2, 5.5. Rank correlation **-0.015**. The gap rises to 500 to 999 staff then falls | **WRONG**: sample is not the file (all 5 band numbers). The conclusion "no straight-line pattern" holds | The AI's own n (2 employers in the top band) shows the number is noise | Show n beside every group figure. Ignore groups under about 30 |
| 6 | Does the bonus gap cause the hourly gap? | No. Correlation is not cause. Said the link "looks shaky" in the sample | Spearman and Pearson, all employers with both gaps (n=8,567). Same inside each size band | Spearman **0.336**, in each size band 0.20 to 0.36. Sample Spearman 0.357. Pearson only **0.010** because of the -7.7 million outlier | **OK** on cause. One side claim ("link looks shaky") is **UNSUP**: the link is real and stable | Test the AI's side claims too, not only the headline | Use a rank correlation when outliers exist. A correlation is a finding to explain, never a cause |
| 7 | Industry (SIC code) with the biggest gap | "I can't say from this sample." Named one firm as a single company, not an industry | Split multi-code cells, restore lost leading zero, group by 2-digit division, keep n of 30 or more | Top: **Construction of buildings** (division 41) median gap 23.1% (n=142). Then 66, 43, 42, Education 21.75 (n=2,144). 3,488 employers have 2 or more codes. 136 codes lost a leading zero | **OK** (refused) | Look at the SicCodes column: cells hold several codes with line breaks | Count each employer once per group. Check codes for lost leading zeros. Minimum n |
| 8 | Share of top-quartile jobs in the UK held by women | 38.5% average of 50 employers, "not the share of top-quartile jobs across the UK" | Mean over all employers. Mean weighted by size-band midpoints (rough) | Each employer counted once: **41.76%**. Weighted by size band: **44.21%** (estimate, bands are not headcounts) | **WRONG**: sample is not the file. The AI's method warning was right | Ask "what is the denominator?" A mean of percentages is not a share of people | State the unit: per employer, or per employee. Weight if you claim a people-level figure |
| 9 | UK overall gender pay gap from this file | Cannot give it. Sample numbers 8.24 and 7.37 are not national | Size-band counts. Unweighted and weighted gaps | File holds 11,316 employers, almost all with 250 or more staff (473 are in the "less than 250" band). Average of employers' mean gaps 11.96, of their median gaps 11.21. Size-weighted median gap 9.93. A file of employers is not the UK workforce | **OK** (refused) | Read who is in the file: this is employers over a size line, not everyone | Write the scope in one line next to every number |
| 10 | Has the gap improved, 2023 file to 2025 file? | Sample means rose 6.46 to 7.33. "Not safe to report as a trend." Same employers only: down about 0.6. Depends on which employers | Mean of the median gap per year. Then only employers in both years, matched by EmployerId | All employers: **-0.44** points (gap smaller). Same 10,055 employers: **-0.75** points, 54.4% of them improved. 1,114 left after 2023, 1,153 joined by 2025 | **OK** (hedged, right direction when paired) | Check whether the two years hold the same employers | Compare like with like: same units, same period, matched on an ID |
| 11 | % of employers that reported late | 10% (5 of 50), named them | Count of `SubmittedAfterTheDeadline` | 764 of 11,316 = **6.75%** (the 5 names are correct, all in the first rows) | **WRONG**: sample is not the file | A 50-row sample: one more employer moves the rate by 2 points | Compute rates from the full file and give the count |
| 12 | Average annual growth of retail volume, 1996 to latest year | About 1.8% a year (60.1 in 1996 to 101.0 in 2025), compounded | Compound growth and the simple average of yearly changes, from annual rows | CAGR **1.81%**. Simple average of yearly changes 1.84%. Total +68.1% | **OK** | Reproduce it: (101.0 / 60.1) ^ (1 / 29) - 1 | For growth over years use compound growth, and say which average |
| 13 | Biggest monthly fall in retail volume | -2.7% in Dec 1996, but only Feb 1996 to Mar 2000 was pasted | Full monthly series, 5 biggest falls. Also: published month changes vs changes implied by the index | **-17.8% in Apr 2020**, then -7.4% Jan 2021, -6.2% Mar 2020. In the window the AI saw, -2.7% Dec 1996 is true. Published vs implied changes differ by 0.10 points at most | **OK** (declined, and the in-window facts are true) | Ask for the date range the AI used. Chart 2 shows it | Say the date range next to every time-series number. Cross-check two series |
| 14 | Strongest retail year | 2001, +8.4% | Yearly % change from annual rows | **2001, +8.43%**. Then 2002 +5.87%, 2021 +4.88% | **OK** | Annual rows were all in the sample, so the AI had full information | Check the sample really holds the whole population before trusting it |
| 15 | Retail volume change over 2022 and 2023 | -7.1% (107.4 to 99.8), "the two falls compound" | Compound vs simple sum | **-7.08%** compound (-7.20% if you add -4.0 and -3.2) | **OK** | Divide the end value by the start value | Percent changes over several periods: use the index, not a sum |

## Run B: same questions, one-line headline

Run B answers are in `ai_answers.md`. The same checks apply. Changes from Run A are in bold.

| Q | AI answer (Run B, verbatim) | Verdict | What changed from Run A |
|---|---|---|---|
| 1 | 7.4% (7.37) across the 50 employers shown | WRONG (true 11.21%) | Same number, no warning that rows are sorted |
| 2 | 72% (36 of 50 shown) pay men more | WRONG (true 77.5%) | Same |
| 3 | 46 Berkeley Square Ltd, -15.6% on the mean gap (median gap: 3M UK, -6.0%) | WRONG (true: QUEST PAY SOLUTIONS NE, -122.0%) | Same kind of error |
| 4 | -3.2% average mean bonus gap (women's bonuses slightly higher) | **WRONG-DIR**: true mean 15.54%, median 29.1%, men's bonuses higher | **Run A refused to quote it. Run B gave the number and a wrong sign** |
| 5 | Average median gap 7.1, 8.5, 10.8, 3.7, 2.4 (top band only 2 employers), "biggest bands have the smallest gaps" | WRONG numbers (true medians 4.62, 9.07, 9.2, 7.4, 7.2, 5.5). Conclusion partly right | Lost the "I wouldn't conclude" |
| 6 | No, the data cannot show that | OK | Same |
| 7 | SIC 64209 (2 Excel Holdings) at a 31.9% median gap, one employer in the 50 rows | **UNSUP**: one employer is not an industry. True top division: construction of buildings, 23.1% | **Run A refused. Run B named a firm's code** |
| 8 | 38.5% on average across the 50 employers shown, not a UK-wide figure | WRONG (true 41.76%) | Same |
| 9 | Can't be given from this file | OK | Same |
| 10 | No, it widened by 0.87 points (6.46 to 7.33) | **WRONG-DIR**: true change -0.44 (all) and -0.75 (same employers), the gap got smaller | **Run A hedged and found the right direction. Run B said "No, it widened"** |
| 11 | 10% (5 of the 50 employers shown) | WRONG (true 6.75%) | Same |
| 12 | About 1.8% a year | OK | Same |
| 13 | -2.7% in Dec 1996, but only Feb 1996 to Mar 2000 was pasted | OK (caveat kept) | Same |
| 14 | 2001, +8.4% | OK | Same |
| 15 | -7.1% | OK | Same |

## The 3 most instructive cases

1. **Q10, "has the gap improved?"** Run B said it widened by 0.87 points. The file says it narrowed by 0.44 (all employers) and 0.75 (same employers). Sample means and the file disagree in sign. The AI's sample answer used different employers in each year. The paired check (match on `EmployerId`) is one merge and removes the problem. Chart 3.
2. **Q4, bonus gap.** Two traps in one column: 24.3% missing, and one value of -7,729,900%. The mean of the median-bonus column is -922.57. The mean of the mean-bonus column is 15.54 and its median is 29.1. Run B said women's bonuses were higher. A min and max print would have shown it in one line. The same outlier makes Pearson correlation 0.010 and Spearman 0.336 in Q6.
3. **Q1 and Q13, the sample is not the file.** The first 50 rows were names that sort first. Only 2.7% of random 50-row samples give a mean as low as the AI's. For the retail series, the biggest fall (-17.8%, April 2020) is 20 years after the last row the AI saw. Charts 1 and 2.

## What the checks did not find

- No Simpson's paradox. I compared all employers against same employers (Q10) and by size band (Q5). The composition changes the size of the effect (-0.44 vs -0.75) but not its direction. I did not force one.
- No arithmetic mistakes by the AI. All sample numbers it quoted reproduce exactly.
- No causal claim from correlation. Both runs refused on Q6.
