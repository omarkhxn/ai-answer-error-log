# My checks before I trust an AI analysis

Each rule comes from a case in `ERROR_LOG.md`. The question number shows where it was needed.

1. **Ask what the AI saw.** Rows, years, filters, date range. If it saw a sample, its number is about the sample. (Q1, Q2, Q3, Q5, Q8, Q11, Q13)
2. **Re-run the headline number in code on the full data.** Do this before the number goes in any slide or message. (13 wrong numbers in this log came from skipping it)
3. **Check how the sample was picked.** The first rows of a file are often sorted. Sorted rows are not random rows. Draw a few random samples and see how far they spread. (Q1)
4. **Print count, missing, min and max for every column you use.** A minimum of -7.7 million takes one line to see and ruins every mean. (Q3, Q4)
5. **Show mean and median together when the column is skewed.** If they disagree a lot, say so and use the median. Use a rank correlation when outliers exist. (Q4, Q6)
6. **Compare like with like over time.** Same employers, same period, matched on an ID. Then compare with the unmatched version. (Q10)
7. **Put the group size (n) next to every group number.** Ignore groups under about 30. (Q5, Q7)
8. **Count each thing once.** Cells with several values (like SIC codes) and joins can count one employer many times. Check that totals add up. (Q7)
9. **Check the denominator and the scope.** Is it a share of employers, or of people? Who is not in the file? An average of percentages is not a share of people. (Q8, Q9)
10. **Check the sign with a second method.** If the AI says up, check that a second route also says up. Run B's two wrong signs would both have failed this check. (Q4, Q10)
11. **Test the side claims, not just the headline.** "The link looks shaky" was wrong while the main answer was right. (Q6)
12. **Do not ask an AI for "one line, no caveats" on a number you cannot check.** Run B dropped the warnings and got two answers wrong in direction. A refusal such as "I can't say from this sample" was the best answer to Q7 and Q9 in Run A. (Q4, Q7, Q10)
