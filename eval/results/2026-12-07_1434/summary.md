# Evaluation summary

**Overall accuracy: 20/25 (80%)**: numbers and conclusion both right, judged by manual review.

Numeric accuracy: 23/23 (100%): every expected value appears in the answer (automatic check; 2 unanswerable questions excluded).

## By question type

| Type | Passed |
| --- | --- |
| lookup | 3/4 |
| aggregation | 4/5 |
| join | 2/5 |
| window | 6/6 |
| trap | 3/3 |
| unanswerable | 2/2 |

## Failures

| Question | Category | Note |
| --- | --- | --- |
| q03: What was the lowest monthly Henry Hub price since January 2020, and in which month? | wrong_conclusion | Said the 3 lowest months were all 2024; 3rd lowest is June 2020 |
| q05: What was Pennsylvania's total marketed production in 2025? | wrong_number | Said 7.7 Bcf/d; actual daily rate is about 21 Bcf/d |
| q10: How much marketed production did the Permian basin have in 2025? | wrong_number | Said 16.8 Bcf before correcting to 16.8 Tcf |
| q11: What was the total marketed production of the Appalachian basin in 2025? | wrong_number | Said 11.3 Bcf/d; actual daily rate is about 30.9 Bcf/d |
| q12: Which region produced the most marketed gas in 2025, and how much? | wrong_number | Headline said 16.8 Bcf per day before correcting |

By category: wrong_number 4, wrong_conclusion 1
