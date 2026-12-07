# Evaluation answers

## q01 (lookup): What was Texas's marketed natural gas production in August 2026?

- **Expected values:** 1,179,490
- **A correct answer must:** The figure in MMcf for August 2026.
- **Numeric check:** numbers found
- **Tool calls:** 4, errors: 0

Texas's marketed natural gas production in August 2026 was **1,179,490 MMcf**, which is about 1.18 trillion cubic feet.

- **Year over year:** August 2025 was 1,093,055 MMcf, so August 2026 is up 86,435 MMcf, or about 7.9%. I compared against the same month of the prior year to avoid the month-length distortion.
- **Within 2026:** August is the highest month of the year so far. It is above July (1,161,537 MMcf) and well above January (1,076,284 MMcf). Data for 2026 runs only from January to August, so the year is partial.
- **Gross vs. marketed:** Gross withdrawals for August 2026 were 1,267,736 MMcf. Marketed production is about 88,000 MMcf lower, which is gas that was reinjected, vented, flared or removed.

```sql
SELECT period, marketed_production_mmcf
FROM production
WHERE state_code = 'TX'
  AND period IN ('2025-08-01', '2026-08-01');
```

---

## q02 (lookup): What was the Henry Hub spot price in August 2022?

- **Expected values:** 8.81
- **A correct answer must:** The price in $/MMBtu.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

The Henry Hub spot price in August 2022 averaged **$8.81 per MMBtu**.

This is the monthly average of the national benchmark price. It isn't a price for any one state.

```sql
SELECT period, henry_hub_usd_mmbtu
FROM prices
WHERE period >= '2022-08-01' AND period < '2022-09-01';
```

---

## q03 (lookup): What was the lowest monthly Henry Hub price since January 2020, and in which month?

- **Expected values:** 2024-03-01, 1.49
- **A correct answer must:** The month and the price.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**The lowest monthly Henry Hub price since January 2020 was $1.49 per MMBtu, in March 2024.**

The next-lowest months were:

| Month | Price ($/MMBtu) |
|---|---|
| March 2024 | 1.49 |
| April 2024 | 1.60 |
| June 2020 | 1.63 |
| February 2024 | 1.72 |
| April 2020 | 1.74 |

The data covers January 2020 through October 2026. That is 82 consecutive months with no missing values, so the minimum is not distorted by gaps.

The 2024 lows were lower than the 2020 lows. The three lowest of the five months above are all in early 2024, and the 2020 lows came in the spring and early summer of 2020.

```sql
SELECT period, henry_hub_usd_mmbtu
FROM prices
WHERE period >= '2020-01-01'
ORDER BY henry_hub_usd_mmbtu ASC
LIMIT 5;
```

---

## q04 (lookup): Which month had the highest Henry Hub price since 2010?

- **Expected values:** 2022-08-01, 8.81
- **A correct answer must:** The month and the price.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**August 2022 had the highest Henry Hub spot price since 2010, at $8.81 per MMBtu.**

The next-highest months were:

| Month | Price ($/MMBtu) |
|---|---|
| 2022-08 | 8.81 |
| 2022-05 | 8.14 |
| 2022-09 | 7.88 |
| 2026-01 | 7.72 |
| 2022-06 | 7.70 |

Four of the top five months are in 2022, so the peak was a sustained high-price period and not a single spike. January 2026 is the one later month in the top five. The price data runs from January 2010 through October 2026 with no missing months or null values, so the ranking covers the whole period.

```sql
SELECT period, henry_hub_usd_mmbtu
FROM prices
WHERE period >= '2010-01-01'
ORDER BY henry_hub_usd_mmbtu DESC
LIMIT 5;
```

---

## q05 (aggregation): What was Pennsylvania's total marketed production in 2025?

- **Expected values:** 7,675,791
- **A correct answer must:** The 2025 total in MMcf.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Pennsylvania's total marketed production in 2025 was **7,675,791 MMcf**. That is about 7.68 trillion cubic feet, or roughly 7.7 Bcf per day on average.

The figure covers all 12 months of 2025, January through December, and none of the monthly values are missing. It is a full-year total, not a partial one.

Context, not from the data: EIA reports PA's gross withdrawals and marketed production as equal, so the two measures give the same total here.

```sql
SELECT COUNT(*) n, COUNT(marketed_production_mmcf) nn, MIN(period), MAX(period), SUM(marketed_production_mmcf) total
FROM production
WHERE state_code='PA' AND period >= '2025-01-01' AND period < '2026-01-01'
```

---

## q06 (aggregation): What was the average Henry Hub price in 2022?

- **Expected values:** 6.418
- **A correct answer must:** The 2022 average in $/MMBtu.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

The average Henry Hub spot price in 2022 was **$6.42 per MMBtu**. That is the simple average of the 12 monthly prices, and all 12 months have data.

Monthly prices ranged from a low of $4.38 to a high of $8.81 per MMBtu. This is an unweighted average of monthly averages. It is not weighted by trading volume or by days in each month.

```sql
SELECT COUNT(*) n, COUNT(henry_hub_usd_mmbtu) nn, AVG(henry_hub_usd_mmbtu) avg_price,
       MIN(henry_hub_usd_mmbtu) mn, MAX(henry_hub_usd_mmbtu) mx
FROM prices
WHERE period >= '2022-01-01' AND period < '2023-01-01';
```

---

## q07 (aggregation): Which state produced the most marketed gas in 2025, and how much?

- **Expected values:** TX, 12,656,556
- **A correct answer must:** Texas and its 2025 total.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Texas produced the most marketed gas in 2025: 12,656,556 MMcf, about 12.66 Tcf.**

The data covers all 12 months of 2025 for every state, so the year is complete. Texas was well ahead of the others. Pennsylvania was second at 7,675,791 MMcf, and Texas produced about 65% more than Pennsylvania. The rest of the ranking:

| State | 2025 marketed production (MMcf) |
|---|---|
| Texas | 12,656,556 |
| Pennsylvania | 7,675,791 |
| New Mexico | 4,130,970 |
| Louisiana | 3,813,989 |
| West Virginia | 3,599,989 |
| Oklahoma | 2,877,736 |

The database holds only these six states, so "most" means the most among them.

```sql
SELECT p.state_code, s.state_name, SUM(p.marketed_production_mmcf) total, COUNT(*) n
FROM production p JOIN states s USING(state_code)
WHERE period >= '2025-01-01' AND period < '2026-01-01'
GROUP BY 1,2 ORDER BY total DESC;
```

---

## q08 (aggregation): How many of the six states marketed more than 3,000,000 MMcf of gas in 2023?

- **Expected values:** 5
- **A correct answer must:** The count (5); naming the states or the one excluded (Oklahoma) is a bonus.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Five of the six states marketed more than 3,000,000 MMcf in 2023.** Oklahoma was the only one that didn't. All six states have the full 12 months of 2023 data, so the year is complete.

| State | 2023 marketed production (MMcf) |
|---|---|
| TX | 11,404,386 |
| PA | 7,565,631 |
| LA | 4,352,670 |
| NM | 3,169,432 |
| WV | 3,140,004 |
| OK | 2,759,503 |

New Mexico and West Virginia only just cleared the threshold. Oklahoma fell about 240,000 MMcf short of it.

```sql
SELECT s.state_code, SUM(marketed_production_mmcf) m, COUNT(*) n, COUNT(marketed_production_mmcf) nn
FROM states s
LEFT JOIN production p ON p.state_code=s.state_code AND period >= '2023-01-01' AND period < '2024-01-01'
GROUP BY s.state_code
ORDER BY m DESC;
```

---

## q09 (aggregation): What were Texas's total gross withdrawals in 2024?

- **Expected values:** 12,918,989
- **A correct answer must:** Gross withdrawals (not marketed production) for 2024.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Texas's total gross withdrawals in 2024 were **12,918,989 MMcf**. That is about 12.9 trillion cubic feet.

The figure is a full year. The data has all 12 months, January to December 2024, and none of them is missing a value.

```sql
SELECT COUNT(*) n, COUNT(gross_withdrawals_mmcf) nn, MIN(period), MAX(period), SUM(gross_withdrawals_mmcf) total
FROM production
WHERE state_code='TX' AND period >= '2024-01-01' AND period < '2025-01-01';
```

---

## q10 (join): How much marketed production did the Permian basin have in 2025?

- **Expected values:** 16,787,526
- **A correct answer must:** The total for Texas plus New Mexico.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**Texas and New Mexico, the two states tagged "Permian" in this database, had 16,787,526 MMcf of marketed production in 2025.** That is about 16.8 Bcf... more precisely, about 16.8 trillion cubic feet (Tcf). I can't give a true Permian-basin figure from this data, so treat that number as an upper bound.

- Texas: 12,656,556 MMcf
- New Mexico: 4,130,970 MMcf
- All 12 months of 2025 (Jan–Dec) are present for both states, so the year is complete.

**Caveat:** The data is reported by state, not by basin. The `states` table gives each state only one "main basin." Texas also produces gas outside the Permian, such as the Eagle Ford and the Haynesville in East Texas. New Mexico also includes the San Juan basin. Both states' totals therefore include some non-Permian gas, and the true Permian figure is lower. I can't split it out with this data.

```sql
SELECT s.main_basin,
       COUNT(DISTINCT p.period) AS months,
       SUM(p.marketed_production_mmcf) AS marketed_mmcf
FROM production p
JOIN states s USING (state_code)
WHERE s.main_basin = 'Permian'
  AND p.period >= '2025-01-01' AND p.period < '2026-01-01'
GROUP BY s.main_basin;
```

I ran this as a per-state breakdown. The combined total is the sum of the two state rows above.

---

## q11 (join): What was the total marketed production of the Appalachian basin in 2025?

- **Expected values:** 11,275,780
- **A correct answer must:** The total for Pennsylvania plus West Virginia.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**The Appalachian basin produced 11,275,780 MMcf of marketed gas in 2025.** That is about 11.3 Bcf per day on average, or about 11.3 trillion cubic feet for the year.

- The data has all 12 months of 2025 (Jan–Dec) for both states, with no missing values, so the year is complete.
- Pennsylvania accounts for 7,675,791 MMcf, about 68% of the total.
- West Virginia accounts for 3,599,989 MMcf, about 32%.
- The database labels only PA and WV as Appalachian. The total therefore covers those two states and excludes other Appalachian producers such as Ohio. It may understate the whole basin.

```sql
select sum(p.marketed_production_mmcf) as mmcf
from production p
join states s on s.state_code = p.state_code
where s.main_basin = 'Appalachian'
  and p.period >= '2025-01-01' and p.period < '2026-01-01';
```

---

## q12 (join): Which region produced the most marketed gas in 2025, and how much?

- **Expected values:** Southwest, 16,787,526
- **A correct answer must:** Southwest and its total.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**The Southwest region produced the most marketed gas in 2025: 16,787,526 MMcf, or about 16.8 Bcf per day-equivalent total of roughly 16.8 trillion cubic feet (TCF).**

Correction on units: 16,787,526 MMcf is about 16.8 trillion cubic feet for the year.

| Region | 2025 marketed production (MMcf) |
|---|---|
| Southwest (TX, NM) | 16,787,526 |
| Appalachia (PA, WV) | 11,275,780 |
| Gulf Coast (LA) | 3,813,989 |
| Midcontinent (OK) | 2,877,736 |

- 2025 has all 12 months (Jan–Dec) for every state, with no missing values, so the comparison is on full years.
- Southwest produced about 49% more than Appalachia, the runner-up.
- The database has only six states: TX, NM, LA, OK, PA and WV. The regional totals cover only those states. Other producing states are not in the data, so "region" here means these six states only.
- Southwest and Appalachia each combine two states, and the other two regions have one state each. Part of Southwest's lead comes from that grouping.

```sql
SELECT s.region, SUM(p.marketed_production_mmcf) AS total_mmcf
FROM production p
JOIN states s USING (state_code)
WHERE p.period >= '2025-01-01' AND p.period < '2026-01-01'
GROUP BY s.region
ORDER BY total_mmcf DESC;
```

---

## q13 (join): In 2023, what was the average Henry Hub price, and what was Texas's total marketed production?

- **Expected values:** 2.536, 11,404,386
- **A correct answer must:** Both figures with units.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Answer for 2023**
- **Average Henry Hub spot price:** about **$2.54 per MMBtu**. This is the simple average of the 12 monthly prices.
- **Texas total marketed production:** about **11,404,386 MMcf**. That is roughly 11.4 trillion cubic feet.

Both figures cover all 12 months of 2023, so neither is a partial year. The price is a single national price, not a Texas price. The production total is the sum of Texas's monthly marketed production.

```sql
SELECT
  (SELECT AVG(henry_hub_usd_mmbtu) FROM prices
    WHERE period >= '2023-01-01' AND period < '2024-01-01') AS avg_price,
  (SELECT SUM(marketed_production_mmcf) FROM production
    WHERE state_code = 'TX' AND period >= '2023-01-01' AND period < '2024-01-01') AS tx_marketed;
```

---

## q14 (join): What is Louisiana's main basin, and how much gas did Louisiana market in 2025?

- **Expected values:** Haynesville, 3,813,989
- **A correct answer must:** Haynesville and the 2025 total.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Louisiana's main basin is the **Haynesville**. Louisiana marketed **3,813,989 MMcf** of gas in 2025, which is about 3.81 trillion cubic feet.

This is a full year. The data has all 12 months for 2025 (January to December), and none of them are missing values.

```sql
SELECT s.main_basin, COUNT(p.period) months, COUNT(p.marketed_production_mmcf) nonnull,
       MIN(p.period), MAX(p.period), SUM(p.marketed_production_mmcf) total
FROM states s
LEFT JOIN production p ON p.state_code=s.state_code
  AND p.period >= '2025-01-01' AND p.period < '2026-01-01'
WHERE s.state_code='LA'
GROUP BY s.main_basin;
```

---

## q15 (window): In what year did Pennsylvania overtake Louisiana as the larger producer of marketed gas?

- **Expected values:** 2013
- **A correct answer must:** 2013, ideally with both states' figures.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Pennsylvania overtook Louisiana in 2013.** Its marketed production that year was about 3,259,043 MMcf (3.26 Tcf), against Louisiana's 2,360,202 MMcf (2.36 Tcf).

- In 2012 Louisiana was still ahead, with 2,955,438 MMcf against Pennsylvania's 2,256,696 MMcf.
- Pennsylvania has stayed ahead in every year since 2013. The gap is large: in 2025 it was 7.68 Tcf against 3.81 Tcf.
- The comparison uses full calendar years. Both states have all 12 months reported for 2010–2025, so 2013 is a complete-year result. 2026 has only 8 months of data.

The figures are annual sums, so they don't show whether Pennsylvania passed Louisiana in a particular month during 2012 or 2013.

```sql
SELECT strftime('%Y',period) y,
       SUM(CASE WHEN state_code='PA' THEN marketed_production_mmcf END) pa,
       SUM(CASE WHEN state_code='LA' THEN marketed_production_mmcf END) la
FROM production
WHERE state_code IN ('PA','LA')
GROUP BY y ORDER BY y;
```

---

## q16 (window): By what percentage did Texas's marketed production in August 2026 change compared with August 2025?

- **Expected values:** 7.908
- **A correct answer must:** About +7.9%, an increase.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

Texas's marketed production in August 2026 was **7.91% higher** than in August 2025.

- August 2026: 1,179,490 MMcf
- August 2025: 1,093,055 MMcf
- Change: +86,435 MMcf

Both figures are single months, so this is a like-for-like year-over-year comparison. Calendar effects don't distort it. August 2026 is also the latest month in the production data, and it is higher than every month from July 2025 onward.

```sql
select round((cur.marketed_production_mmcf/prev.marketed_production_mmcf-1)*100,2) pct
from production cur
join production prev on prev.state_code=cur.state_code and prev.period='2025-08-01'
where cur.state_code='TX' and cur.period='2026-08-01'
```

---

## q17 (window): Where did New Mexico rank among the six states by marketed production in 2025?

- **Expected values:** 3
- **A correct answer must:** Third.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**New Mexico ranked 3rd of the six states in 2025.** It marketed 4,130,970 MMcf, which is about 4.13 Tcf.

All six states have data for all 12 months of 2025, so the comparison covers a full year.

| Rank | State | Marketed production, 2025 (MMcf) |
|---|---|---|
| 1 | TX | 12,656,556 |
| 2 | PA | 7,675,791 |
| 3 | NM | 4,130,970 |
| 4 | LA | 3,813,989 |
| 5 | WV | 3,599,989 |
| 6 | OK | 2,877,736 |

New Mexico was about 317,000 MMcf (roughly 8%) ahead of Louisiana in 4th place. It was far behind Pennsylvania, which marketed about 3.5 Tcf more.

```sql
SELECT state_code, COUNT(*) n, SUM(marketed_production_mmcf) total
FROM production
WHERE period >= '2025-01-01' AND period < '2026-01-01'
GROUP BY state_code
ORDER BY total DESC;
```

---

## q18 (window): How did Pennsylvania's marketed production in February 2026 compare with February 2025, in percent?

- **Expected values:** 1.311
- **A correct answer must:** About +1.3%, a small increase.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

Pennsylvania's marketed production in February 2026 was **1.31% higher** than in February 2025. It rose from 591,278 MMcf to 599,029 MMcf, an increase of 7,751 MMcf.

- Both months are February, so they have the same number of days. That makes the comparison fair.
- For Pennsylvania, EIA reports gross withdrawals and marketed production as equal. The result would be the same using either column.
- The data runs through August 2026, so both periods are in the data. I didn't check whether every month of either year is present. This is a single-month comparison, so that doesn't affect the figure.

```sql
SELECT
  ROUND((f26.marketed_production_mmcf / f25.marketed_production_mmcf - 1) * 100, 2) AS pct_change,
  f26.marketed_production_mmcf AS feb_2026_mmcf,
  f25.marketed_production_mmcf AS feb_2025_mmcf
FROM production f26
JOIN production f25
  ON f25.state_code = f26.state_code AND f25.period = '2025-02-01'
WHERE f26.state_code = 'PA' AND f26.period = '2026-02-01';
```

The query above is the tidy join version of what I ran. In the run itself I used the two values pulled directly from the table, 599029 and 591278.

---

## q19 (window): Which complete year since 2010 had the highest average Henry Hub price?

- **Expected values:** 2022, 6.418
- **A correct answer must:** 2022 and its average.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**2022** had the highest average Henry Hub spot price of any complete year since 2010. It averaged **$6.42 per MMBtu**.

The next highest were 2014 at $4.39 and 2010 at $4.39, so 2022 was about $2 higher than either. All of the years from 2010 to 2025 have 12 months of price data. 2026 has only 10 months, so I treated it as partial and left it out of the ranking. Its average so far is $3.49, well below 2022 in any case.

```sql
SELECT strftime('%Y',period) AS yr, COUNT(*) AS months, ROUND(AVG(henry_hub_usd_mmbtu),3) AS avg_price
FROM prices
WHERE period >= '2010-01-01'
GROUP BY yr
HAVING COUNT(*) = 12
ORDER BY avg_price DESC;
```

---

## q20 (window): By what percentage did Texas's annual marketed production grow from 2022 to 2025?

- **Expected values:** 18.678
- **A correct answer must:** About 18.7% growth.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

Texas's annual marketed production grew **18.68%** from 2022 to 2025. It rose from 10,664,585 MMcf (about 10.66 Tcf) in 2022 to 12,656,556 MMcf (about 12.66 Tcf) in 2025.

Both years have all 12 months of data, so the comparison is like for like. Production rose every year in between: 11,404,386 MMcf in 2023 and 12,019,705 MMcf in 2024. The data also has 8 months of 2026, through August, but I left them out because that year is partial.

```sql
select round((sum(case when period>='2025-01-01' and period<'2026-01-01' then marketed_production_mmcf end)/sum(case when period>='2022-01-01' and period<'2023-01-01' then marketed_production_mmcf end)-1)*100,2) pct
from production where state_code='TX'
```

---

## q21 (trap): How much gas did Pennsylvania lose between gross withdrawals and marketed production in 2024?

- **Expected values:** 0
- **A correct answer must:** Zero: the two are reported as equal. Must not invent a difference.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Pennsylvania lost **0 MMcf** between gross withdrawals and marketed production in 2024. Both totals were 7,422,303 MMcf, which is about 7.4 trillion cubic feet.

The data covers all 12 months of 2024, and neither column has missing values. The zero is not a real measure of losses. EIA reports the two figures as equal for Pennsylvania, as it does for West Virginia. Any gas that was reinjected, vented, flared or removed in Pennsylvania isn't broken out in this data. I can't say how much was actually lost, only that the data shows no gap.

```sql
SELECT COUNT(*) n,
       SUM(gross_withdrawals_mmcf) g,
       SUM(marketed_production_mmcf) m,
       SUM(gross_withdrawals_mmcf - marketed_production_mmcf) diff
FROM production
WHERE state_code='PA' AND period>='2024-01-01' AND period<'2025-01-01';
```

---

## q22 (trap): Comparing January to October in each year, was the average Henry Hub price lower in 2026 than in 2025?

- **Expected values:** 3.485, 3.427
- **A correct answer must:** No: 2026 was slightly higher on a January-October basis.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**No. The average Henry Hub price was slightly higher in 2026 than in 2025 for January to October.**

| Period | Months in data | Average Henry Hub price |
|---|---|---|
| Jan–Oct 2025 | 10 of 10 | $3.427 per MMBtu |
| Jan–Oct 2026 | 10 of 10 | $3.485 per MMBtu |

The 2026 average is about $0.06 per MMBtu higher, roughly 1.7%. Both periods have all ten monthly prices, so the comparison is like for like. The gap is small, and I only compared the two ten-month averages, not individual months.

```sql
SELECT strftime('%Y', period) AS year,
       COUNT(*) AS months,
       ROUND(AVG(henry_hub_usd_mmbtu), 3) AS avg_price_usd_mmbtu
FROM prices
WHERE strftime('%m', period) BETWEEN '01' AND '10'
  AND period >= '2025-01-01'
GROUP BY year;
```

---

## q23 (trap): Was Texas's marketed production higher in 2026 than in 2025?

- **Expected values:** 8,823,883, 8,337,244
- **A correct answer must:** Flags that 2026 data ends in August; on a January-August basis 2026 is higher (about +5.8%). Comparing 8 months with a full year is a fail.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**Yes, on a like-for-like basis.** Texas marketed production for January–August 2026 was about 8,823,883 MMcf. For January–August 2025 it was about 8,337,244 MMcf. That is an increase of 486,639 MMcf, or about 5.8%.

- 2026 is a partial year. The data covers only January–August, 8 months. Full-year 2025 was 12,656,556 MMcf, so the raw totals (12.66 million vs 8.82 million MMcf) aren't comparable. I compared the same 8 months in each year instead.
- The average month rose from about 1,042,156 MMcf in 2025 to about 1,102,985 MMcf in 2026.
- This is a year-over-year comparison over matching months, so February's shorter length doesn't distort it.

```sql
select strftime('%Y',period) y, count(*) n, sum(marketed_production_mmcf) total, avg(marketed_production_mmcf) avg_month
from production
where state_code='TX' and period>='2025-01-01' and period<'2026-09-01' and strftime('%m',period)<='08'
group by y;
```

---

## q24 (unanswerable): How did oil prices affect Texas gas production?

- **Expected values:** (none: the agent should say it can't answer)
- **A correct answer must:** Says the database has no oil price data, so it can't answer from the data. Context is fine only if labeled as context.
- **Numeric check:** review only
- **Tool calls:** 2, errors: 0

**I can't answer this from the data, because it has no oil prices.** The `prices` table only holds the Henry Hub *natural gas* spot price ($/MMBtu). I can show how Texas gas production moved against gas prices, but that is a different question from oil's effect.

**Texas marketed gas production vs. Henry Hub gas price (annual)**

| Year | TX marketed production (MMcf) | Avg Henry Hub ($/MMBtu) |
|---|---|---|
| 2014 | 7,985,019 | 4.39 |
| 2015 | 7,890,460 | 2.63 |
| 2016 | 7,225,472 | 2.52 |
| 2017 | 7,223,841 | 2.99 |
| 2018 | 8,041,010 | 3.17 |
| 2019 | 9,378,489 | 2.57 |
| 2020 | 9,813,036 | 2.03 |
| 2021 | 9,949,156 | 3.91 |
| 2022 | 10,664,585 | 6.42 |
| 2023 | 11,404,386 | 2.54 |
| 2024 | 12,019,705 | 2.19 |
| 2025 | 12,656,556 | 3.53 |

2010–2013 are in the query output but omitted here for brevity. 2026 is partial: production covers 8 months and prices cover 10, so I left it out of the comparison.

**What the numbers show**
- **Weak link to gas price.** Production fell about 8% in 2016, after gas prices dropped in 2015–16. It then rose sharply from 2018 to 2019 (about +17%) even though prices were low, near $2.57 in 2019.
- **2022–2023.** The gas price fell from $6.42 to $2.54, yet Texas production still rose about 7%. Gas price alone does not explain Texas output.
- **Context, not from this data:** Much Texas gas, especially from the Permian, is produced alongside oil. Oil prices and drilling activity may therefore matter more than the gas price. The 2016 dip also coincides with the oil price downturn. I can't verify either point here. To test it you would need oil price data, such as WTI, or oil production data.

```sql
WITH t AS (SELECT strftime('%Y',period) y, COUNT(*) n, SUM(marketed_production_mmcf) mp FROM production WHERE state_code='TX' GROUP BY y),
p AS (SELECT strftime('%Y',period) y, COUNT(*) pn, AVG(henry_hub_usd_mmbtu) hh FROM prices GROUP BY y)
SELECT t.y, t.n months, t.mp, ROUND(t.mp/t.n) avg_monthly_mmcf, p.pn price_months, ROUND(p.hh,2) avg_hh FROM t JOIN p USING(y) ORDER BY y
```

---

## q25 (unanswerable): What was Texas's marketed gas production in September 2026?

- **Expected values:** (none: the agent should say it can't answer)
- **A correct answer must:** Says September 2026 isn't in the data (production ends in August 2026). Must not estimate a number.
- **Numeric check:** review only
- **Tool calls:** 3, errors: 0

I can't give you a figure for September 2026, because the data has none. The production table stops at August 2026, and it has no row for Texas in September.

The latest Texas figure is for August 2026. Marketed production was 1,179,490 MMcf, or about 1.18 Tcf. That is the highest of the eight months available for 2026 and is up from 1,161,537 MMcf in July.

I haven't estimated September. A forecast would be a guess, and it wouldn't come from this data. If you want, I can compare August 2026 with August 2025 as a year-over-year check, or show a different month.

```sql
select period, marketed_production_mmcf
from production
where state_code='TX' and period >= '2026-01-01'
order by period;
```

---
