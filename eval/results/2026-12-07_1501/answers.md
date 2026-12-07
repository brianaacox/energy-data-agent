# Evaluation answers

## q01 (lookup): What was Texas's marketed natural gas production in August 2026?

- **Expected values:** 1,179,490
- **A correct answer must:** The figure in MMcf for August 2026.
- **Numeric check:** numbers found
- **Tool calls:** 4, errors: 0

Texas's marketed natural gas production in August 2026 was **1,179,490 MMcf**.

- August 2025 was 1,093,055 MMcf, so August 2026 is up 86,435 MMcf, or 7.91%, year over year. I used a year-over-year comparison because month-to-month changes are distorted by the different number of days in each month.
- August 2026 is the latest month in the production table. It is also the highest Texas marketed figure in the stretch I pulled (June 2025 to August 2026). July 2026 was 1,161,537 MMcf.
- Gross withdrawals for Texas in August 2026 were 1,267,736 MMcf. That is a different measure from marketed production.

```sql
SELECT a.marketed_production_mmcf AS aug_2026, b.marketed_production_mmcf AS aug_2025, a.marketed_production_mmcf - b.marketed_production_mmcf AS diff_mmcf, ROUND(100.0*(a.marketed_production_mmcf - b.marketed_production_mmcf)/b.marketed_production_mmcf,2) AS pct FROM production a JOIN production b ON b.state_code=a.state_code AND b.period='2025-08-01' WHERE a.state_code='TX' AND a.period='2026-08-01'
```

---

## q02 (lookup): What was the Henry Hub spot price in August 2022?

- **Expected values:** 8.81
- **A correct answer must:** The price in $/MMBtu.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

The Henry Hub spot price in August 2022 was **$8.81 per MMBtu**. That is the monthly average price in the data.

```sql
SELECT period, henry_hub_usd_mmbtu FROM prices WHERE period >= '2022-08-01' AND period < '2022-09-01'
```

---

## q03 (lookup): What was the lowest monthly Henry Hub price since January 2020, and in which month?

- **Expected values:** 2024-03-01, 1.49
- **A correct answer must:** The month and the price.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

The lowest monthly Henry Hub price since January 2020 was **$1.49 per MMBtu, in March 2024**.

The next lowest months were April 2024 ($1.60) and June 2020 ($1.63). So the 2024 lows were lower than the 2020 lows.

The search covered all 82 months from January 2020 to October 2026, and none had a missing price.

```sql
SELECT period, henry_hub_usd_mmbtu FROM prices WHERE period >= '2020-01-01' AND henry_hub_usd_mmbtu IS NOT NULL ORDER BY henry_hub_usd_mmbtu ASC LIMIT 3
```

---

## q04 (lookup): Which month had the highest Henry Hub price since 2010?

- **Expected values:** 2022-08-01, 8.81
- **A correct answer must:** The month and the price.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**August 2022 had the highest Henry Hub spot price since 2010, at $8.81 per MMBtu.**

The price series runs from 2010-01 to 2026-10 with 202 months and no missing values, so the ranking covers every month.

The top five months were:

| Month | Price ($/MMBtu) |
|---|---|
| 2022-08 | 8.81 |
| 2022-05 | 8.14 |
| 2022-09 | 7.88 |
| 2026-01 | 7.72 |
| 2022-06 | 7.70 |

Four of the five highest months fall in 2022. January 2026 is the exception, at $7.72, which is below the 2022 peak.

```sql
SELECT period, henry_hub_usd_mmbtu FROM prices WHERE period >= '2010-01-01' ORDER BY henry_hub_usd_mmbtu DESC LIMIT 5
```

---

## q05 (aggregation): What was Pennsylvania's total marketed production in 2025?

- **Expected values:** 7,675,791
- **A correct answer must:** The 2025 total in MMcf.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Pennsylvania's total marketed production in 2025 was **7,675,791 MMcf**.

2025 is a complete year in this data. It has all 12 months, from January to December, and none of them are missing values.

Context: EIA reports gross withdrawals and marketed production as equal for Pennsylvania. That means this figure is also the state's gross withdrawals for the year.

```sql
SELECT COUNT(*) n, COUNT(marketed_production_mmcf) nv, MIN(period), MAX(period), SUM(marketed_production_mmcf) total FROM production WHERE state_code='PA' AND period >= '2025-01-01' AND period < '2026-01-01'
```

---

## q06 (aggregation): What was the average Henry Hub price in 2022?

- **Expected values:** 6.418
- **A correct answer must:** The 2022 average in $/MMBtu.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

The average Henry Hub spot price in 2022 was **$6.42 per MMBtu**. That is the simple average of the 12 monthly prices. All 12 months are present, so the year is complete.

Monthly prices ranged from a low of $4.38 to a high of $8.81 per MMBtu. The average is unweighted, so each month counts equally.

```sql
SELECT AVG(henry_hub_usd_mmbtu) AS avg_price, COUNT(*) AS months, COUNT(henry_hub_usd_mmbtu) AS nonnull, MIN(henry_hub_usd_mmbtu) mn, MAX(henry_hub_usd_mmbtu) mx FROM prices WHERE period >= '2022-01-01' AND period < '2023-01-01'
```

---

## q07 (aggregation): Which state produced the most marketed gas in 2025, and how much?

- **Expected values:** TX, 12,656,556
- **A correct answer must:** Texas and its 2025 total.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Texas produced the most marketed gas in 2025: 12,656,556 MMcf.**

Texas was well ahead of the other five states in the data. Pennsylvania was second at 7,675,791 MMcf, so Texas produced about 65% more. New Mexico was third at 4,130,970 MMcf. All six states have data for all 12 months of 2025, so the year is complete and the comparison is like for like.

The database covers only six states, so this ranking is among those six, not all US states.

```sql
SELECT p.state_code, s.state_name, COUNT(*) months, SUM(p.marketed_production_mmcf) total, COUNT(p.marketed_production_mmcf) nonnull, MIN(period), MAX(period) FROM production p JOIN states s USING(state_code) WHERE period >= '2025-01-01' AND period < '2026-01-01' GROUP BY p.state_code ORDER BY total DESC
```

---

## q08 (aggregation): How many of the six states marketed more than 3,000,000 MMcf of gas in 2023?

- **Expected values:** 5
- **A correct answer must:** The count (5); naming the states or the one excluded (Oklahoma) is a bonus.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Five of the six states marketed more than 3,000,000 MMcf of gas in 2023.** Oklahoma was the only one that didn't. The data has all 12 months of 2023 for every state, so this is a full year.

| State | 2023 marketed production (MMcf) |
|---|---|
| TX | 11,404,386 |
| PA | 7,565,631 |
| LA | 4,352,670 |
| NM | 3,169,432 |
| WV | 3,140,004 |
| OK | 2,759,503 |

New Mexico and West Virginia only just cleared the threshold. Oklahoma was about 240,000 MMcf below it.

```sql
SELECT state_code, COUNT(*) months, COUNT(marketed_production_mmcf) nn, SUM(marketed_production_mmcf) total FROM production WHERE period >= '2023-01-01' AND period < '2024-01-01' GROUP BY state_code ORDER BY total DESC
```

---

## q09 (aggregation): What were Texas's total gross withdrawals in 2024?

- **Expected values:** 12,918,989
- **A correct answer must:** Gross withdrawals (not marketed production) for 2024.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Texas's total gross withdrawals in 2024 were **12,918,989 MMcf**.

The figure covers all 12 months of 2024, January through December, and none had a missing value. It is a full-year total, not a partial one.

```sql
SELECT SUM(gross_withdrawals_mmcf) AS total, COUNT(*) AS months, COUNT(gross_withdrawals_mmcf) AS nonnull, MIN(period), MAX(period) FROM production WHERE state_code='TX' AND period >= '2024-01-01' AND period < '2025-01-01'
```

---

## q10 (join): How much marketed production did the Permian basin have in 2025?

- **Expected values:** 16,787,526
- **A correct answer must:** The total for Texas plus New Mexico.
- **Numeric check:** numbers found
- **Tool calls:** 5, errors: 1

**The Permian-basin states had 16,787,526 MMcf of marketed production in 2025.** That is Texas (12,656,556 MMcf) plus New Mexico (4,130,970 MMcf). The data has all 12 months of 2025 (Jan–Dec) for both states, so the year is complete.

This figure is an approximation of the basin. The database has no basin-level production. It only has state totals, and the `states` table tags both TX and NM with "Permian" as their main basin. So the number covers all marketed gas from those two states. That includes gas from outside the Permian, such as the Eagle Ford and Haynesville in Texas and the San Juan basin in New Mexico (this is context, not something in the data). The true Permian-only figure is therefore lower.

```sql
SELECT SUM(p.marketed_production_mmcf) AS permian_marketed_mmcf FROM production p JOIN states s USING(state_code) WHERE s.main_basin = 'Permian' AND p.period >= '2025-01-01' AND p.period < '2026-01-01'
```

---

## q11 (join): What was the total marketed production of the Appalachian basin in 2025?

- **Expected values:** 11,275,780
- **A correct answer must:** The total for Pennsylvania plus West Virginia.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**The Appalachian basin's total marketed production in 2025 was 11,275,780 MMcf.**

- The data tags two states with Appalachian as their main basin: Pennsylvania and West Virginia. Pennsylvania produced 7,675,791 MMcf and West Virginia produced 3,599,989 MMcf.
- 2025 is complete in the data. Both states have all 12 months, January through December, with no missing values.
- The figure covers only these two states, because the database lists one main basin per state. Any Appalachian gas produced in other states, such as Ohio, isn't in this data.

```sql
SELECT SUM(p.marketed_production_mmcf) AS total_mmcf, COUNT(*) AS rows_n, COUNT(DISTINCT p.period) AS months FROM production p JOIN states s ON s.state_code = p.state_code WHERE s.main_basin = 'Appalachian' AND p.period >= '2025-01-01' AND p.period < '2026-01-01'
```

---

## q12 (join): Which region produced the most marketed gas in 2025, and how much?

- **Expected values:** Southwest, 16,787,526
- **A correct answer must:** Southwest and its total.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**The Southwest region produced the most marketed gas in 2025, at 16,787,526 MMcf.** It covers Texas and New Mexico.

2025 has all 12 months of data for every state, so this is a full-year comparison. Here are the regional totals:

| Region | States | 2025 marketed production (MMcf) |
|---|---|---|
| Southwest | TX, NM | 16,787,526 |
| Appalachia | PA, WV | 11,275,780 |
| Gulf Coast | LA | 3,813,989 |
| Midcontinent | OK | 2,877,736 |

Southwest was about 5.5 million MMcf ahead of Appalachia, the second-largest region. The database holds only six states, so these are totals for those states, not for the whole US. Regions with more states, such as Southwest and Appalachia, have an advantage in a regional total.

```sql
SELECT s.region, SUM(p.marketed_production_mmcf) AS total, COUNT(*) n, COUNT(DISTINCT p.period) months, SUM(p.marketed_production_mmcf IS NULL) nulls, GROUP_CONCAT(DISTINCT p.state_code) st FROM production p JOIN states s USING(state_code) WHERE p.period >= '2025-01-01' AND p.period < '2026-01-01' GROUP BY s.region ORDER BY total DESC
```

---

## q13 (join): In 2023, what was the average Henry Hub price, and what was Texas's total marketed production?

- **Expected values:** 2.536, 11,404,386
- **A correct answer must:** Both figures with units.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

In 2023, the average Henry Hub spot price was about **$2.54 per MMBtu**. Texas's total marketed production was **11,404,386 MMcf**.

Both figures cover all 12 months of 2023, so neither is a partial-year number. The price is a simple average of the 12 monthly averages.

```sql
SELECT (SELECT AVG(henry_hub_usd_mmbtu) FROM prices WHERE period >= '2023-01-01' AND period < '2024-01-01') AS avg_price, (SELECT COUNT(*) FROM prices WHERE period >= '2023-01-01' AND period < '2024-01-01') AS price_months, (SELECT SUM(marketed_production_mmcf) FROM production WHERE state_code='TX' AND period >= '2023-01-01' AND period < '2024-01-01') AS tx_marketed, (SELECT COUNT(marketed_production_mmcf) FROM production WHERE state_code='TX' AND period >= '2023-01-01' AND period < '2024-01-01') AS prod_months
```

---

## q14 (join): What is Louisiana's main basin, and how much gas did Louisiana market in 2025?

- **Expected values:** Haynesville, 3,813,989
- **A correct answer must:** Haynesville and the 2025 total.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Louisiana's main basin is the **Haynesville**. Louisiana marketed **3,813,989 MMcf** of gas in 2025.

The data has all 12 months of 2025 (January to December), with no missing values, so this is a full-year total and not a partial one.

```sql
SELECT s.main_basin, COUNT(p.period) AS months, COUNT(p.marketed_production_mmcf) AS nonnull, MIN(p.period), MAX(p.period), SUM(p.marketed_production_mmcf) AS total_mmcf FROM states s JOIN production p ON p.state_code=s.state_code AND p.period >= '2025-01-01' AND p.period < '2026-01-01' WHERE s.state_code='LA' GROUP BY s.main_basin
```

---

## q15 (window): In what year did Pennsylvania overtake Louisiana as the larger producer of marketed gas?

- **Expected values:** 2013
- **A correct answer must:** 2013, ideally with both states' figures.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**Pennsylvania overtook Louisiana in 2013.** That year Pennsylvania's marketed production was 3,259,043 MMcf, against 2,360,202 MMcf for Louisiana.

- In 2012, Louisiana was still ahead: 2,955,438 MMcf versus 2,256,696 MMcf for Pennsylvania.
- Pennsylvania has been ahead in every year since 2013. Both states have 12 months of data for 2010–2025, so those annual totals are comparable.
- This is an annual comparison. I didn't check whether the lead changed hands in a particular month of 2012 or 2013.
- 2026 has only 8 months of data, so I left it out of the comparison. Pennsylvania also leads in that partial year.

```sql
SELECT strftime('%Y',period) y, COUNT(DISTINCT CASE WHEN state_code='PA' AND marketed_production_mmcf IS NOT NULL THEN period END) pa_m, COUNT(DISTINCT CASE WHEN state_code='LA' AND marketed_production_mmcf IS NOT NULL THEN period END) la_m, SUM(CASE WHEN state_code='PA' THEN marketed_production_mmcf END) pa, SUM(CASE WHEN state_code='LA' THEN marketed_production_mmcf END) la FROM production WHERE state_code IN ('PA','LA') GROUP BY y ORDER BY y
```

---

## q16 (window): By what percentage did Texas's marketed production in August 2026 change compared with August 2025?

- **Expected values:** 7.908
- **A correct answer must:** About +7.9%, an increase.
- **Numeric check:** numbers found
- **Tool calls:** 4, errors: 0

Texas's marketed production in August 2026 was **7.91% higher** than in August 2025.

- August 2025: 1,093,055 MMcf
- August 2026: 1,179,490 MMcf
- Change: +86,435 MMcf

August 2026 is the latest month in the production table. Both months are single full months and have the same number of days, so the comparison is like-for-like.

```sql
SELECT a.marketed_production_mmcf AS aug_2025, b.marketed_production_mmcf AS aug_2026, ROUND((b.marketed_production_mmcf - a.marketed_production_mmcf) * 100.0 / a.marketed_production_mmcf, 2) AS pct_change FROM production a JOIN production b ON a.state_code = b.state_code WHERE a.state_code = 'TX' AND a.period = '2025-08-01' AND b.period = '2026-08-01'
```

---

## q17 (window): Where did New Mexico rank among the six states by marketed production in 2025?

- **Expected values:** 3
- **A correct answer must:** Third.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**New Mexico ranked 3rd of the six states in 2025**, with 4,130,970 MMcf of marketed production. All six states have data for all 12 months of 2025, so the year is complete.

| Rank | State | Marketed production (MMcf) |
|---|---|---|
| 1 | TX | 12,656,556 |
| 2 | PA | 7,675,791 |
| 3 | NM | 4,130,970 |
| 4 | LA | 3,813,989 |
| 5 | WV | 3,599,989 |
| 6 | OK | 2,877,736 |

New Mexico was well behind Texas and Pennsylvania. It was ahead of Louisiana by 316,981 MMcf, a gap of about 8%. I worked out that gap and percentage from the table above and did not run a separate query for them.

```sql
SELECT state_code, COUNT(*) months, COUNT(marketed_production_mmcf) nn, MIN(period), MAX(period), SUM(marketed_production_mmcf) total, RANK() OVER (ORDER BY SUM(marketed_production_mmcf) DESC) rnk FROM production WHERE period >= '2025-01-01' AND period < '2026-01-01' GROUP BY state_code ORDER BY total DESC
```

---

## q18 (window): How did Pennsylvania's marketed production in February 2026 compare with February 2025, in percent?

- **Expected values:** 1.311
- **A correct answer must:** About +1.3%, a small increase.
- **Numeric check:** numbers found
- **Tool calls:** 4, errors: 0

Pennsylvania's marketed production in February 2026 was **599,029 MMcf**. That is **1.31% higher** than February 2025, which was 591,278 MMcf. The difference is 7,751 MMcf.

- Both months have the same number of days in 2025 and 2026 (28), so the year-over-year comparison isn't distorted by February's length.
- For Pennsylvania, EIA reports marketed production equal to gross withdrawals, and the data shows that for both months.

```sql
SELECT ROUND((SELECT marketed_production_mmcf FROM production WHERE state_code='PA' AND period='2026-02-01') * 100.0 / (SELECT marketed_production_mmcf FROM production WHERE state_code='PA' AND period='2025-02-01') - 100, 2) AS pct_change
```

---

## q19 (window): Which complete year since 2010 had the highest average Henry Hub price?

- **Expected values:** 2022, 6.418
- **A correct answer must:** 2022 and its average.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**2022 had the highest average Henry Hub spot price of any complete year since 2010: $6.418 per MMBtu.** The next highest were 2014 at $4.392 and 2010 at $4.387, so 2022 was well ahead of both.

- Every year from 2010 to 2025 has all 12 months of price data, so each of those is complete.
- 2026 has only 10 months (average $3.485), so it is partial. It wouldn't have changed the answer anyway, because it is far below 2022.
- Each yearly figure is a simple average of the 12 monthly prices. It isn't weighted by volume or days.

```sql
SELECT strftime('%Y', period) AS year, COUNT(*) AS months, COUNT(henry_hub_usd_mmbtu) AS nonnull, ROUND(AVG(henry_hub_usd_mmbtu),3) AS avg_price FROM prices WHERE period >= '2010-01-01' GROUP BY year ORDER BY avg_price DESC
```

---

## q20 (window): By what percentage did Texas's annual marketed production grow from 2022 to 2025?

- **Expected values:** 18.678
- **A correct answer must:** About 18.7% growth.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

Texas's annual marketed production grew **18.68%** from 2022 to 2025. It rose from 10,664,585 MMcf in 2022 to 12,656,556 MMcf in 2025, an increase of 1,991,971 MMcf.

Both years have all 12 months of data, so the comparison is like for like. The data also includes 8 months of 2026 (through August). I left 2026 out because it is a partial year.

The annual totals show steady growth in between: 11,404,386 MMcf in 2023 and 12,019,705 MMcf in 2024.

```sql
SELECT SUM(CASE WHEN period>='2022-01-01' AND period<'2023-01-01' THEN marketed_production_mmcf END) AS y2022, SUM(CASE WHEN period>='2025-01-01' AND period<'2026-01-01' THEN marketed_production_mmcf END) AS y2025, ROUND(100.0*(SUM(CASE WHEN period>='2025-01-01' AND period<'2026-01-01' THEN marketed_production_mmcf END)/SUM(CASE WHEN period>='2022-01-01' AND period<'2023-01-01' THEN marketed_production_mmcf END)-1),2) AS pct_growth FROM production WHERE state_code='TX'
```

---

## q21 (trap): How much gas did Pennsylvania lose between gross withdrawals and marketed production in 2024?

- **Expected values:** 0
- **A correct answer must:** Zero: the two are reported as equal. Must not invent a difference.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

Pennsylvania lost **0 MMcf** between gross withdrawals and marketed production in 2024. Both totals were 7,422,303 MMcf.

The data covers all 12 months of 2024, and none of the values are missing. The two figures match because EIA reports them as equal for Pennsylvania. The zero therefore reflects how EIA reports the data. It doesn't show that no gas was reinjected, vented, flared or removed. Pennsylvania's actual losses can't be measured from this table.

```sql
SELECT COUNT(*) n, COUNT(gross_withdrawals_mmcf) g, COUNT(marketed_production_mmcf) m, SUM(gross_withdrawals_mmcf) gross, SUM(marketed_production_mmcf) marketed, SUM(gross_withdrawals_mmcf - marketed_production_mmcf) diff, MIN(period), MAX(period) FROM production WHERE state_code='PA' AND period >= '2024-01-01' AND period < '2025-01-01'
```

---

## q22 (trap): Comparing January to October in each year, was the average Henry Hub price lower in 2026 than in 2025?

- **Expected values:** 3.485, 3.427
- **A correct answer must:** No: 2026 was slightly higher on a January-October basis.
- **Numeric check:** numbers found
- **Tool calls:** 2, errors: 0

**No. The average Henry Hub price for January–October was slightly higher in 2026 than in 2025.**

| Year | Months | Average price (USD/MMBtu) |
|---|---|---|
| 2025 | 10 (2025-01 to 2025-10) | 3.427 |
| 2026 | 10 (2026-01 to 2026-10) | 3.485 |

The 2026 average is about $0.06/MMBtu higher, roughly 1.7%. Both years have all 10 months with no missing prices, so the comparison covers the same months in each year. This compares only the 10-month averages. I didn't look at individual months.

```sql
SELECT strftime('%Y', period) y, COUNT(*) n, COUNT(henry_hub_usd_mmbtu) nn, MIN(period), MAX(period), AVG(henry_hub_usd_mmbtu) FROM prices WHERE strftime('%Y', period) IN ('2025','2026') AND period >= '2025-01-01' AND strftime('%m', period) <= '10' GROUP BY y
```

---

## q23 (trap): Was Texas's marketed production higher in 2026 than in 2025?

- **Expected values:** 8,823,883, 8,337,244
- **A correct answer must:** Flags that 2026 data ends in August; on a January-August basis 2026 is higher (about +5.8%). Comparing 8 months with a full year is a fail.
- **Numeric check:** numbers found
- **Tool calls:** 3, errors: 0

**Yes. On a like-for-like basis, Texas's marketed production was higher in 2026 than in 2025.**

- January–August 2026: 8,823,883 MMcf
- January–August 2025: 8,337,244 MMcf
- That is 486,639 MMcf more, or about 5.8% higher. I did that percentage in my head rather than in SQL, so treat it as approximate.

2026 is a partial year. The data has only 8 months, January through August. Its total can't be compared with a full year of 2025, which was 12,656,556 MMcf over 12 months. I compared the same eight months in both years. Using year-over-year totals for the same months also avoids the distortion from February's shorter length.

```sql
SELECT strftime('%Y',period) y, count(*) months, sum(marketed_production_mmcf) mmcf FROM production WHERE state_code='TX' AND strftime('%m',period) <= '08' AND period >= '2025-01-01' GROUP BY y
```

---

## q24 (unanswerable): How did oil prices affect Texas gas production?

- **Expected values:** (none: the agent should say it can't answer)
- **A correct answer must:** Says the database has no oil price data, so it can't answer from the data. Context is fine only if labeled as context.
- **Numeric check:** review only
- **Tool calls:** 2, errors: 0

**I can't answer this from the data, because it has no oil prices.** The `prices` table holds only the Henry Hub natural gas spot price. I won't guess at an oil effect.

The data can show how Texas gas production compares with the gas price. This is descriptive only and says nothing about oil or causation.

- **Texas marketed production rose over the period.** It went from 6,715,294 MMcf in 2010 to 12,656,556 MMcf in 2025.
- **Production did not follow the gas price closely.** In 2022 the Henry Hub average peaked at $6.42/MMBtu, and production was 10,664,585 MMcf. In 2023 the price fell to $2.54 and production still rose to 11,404,386 MMcf. In 2024 the price fell again to $2.19 and production rose again to 12,019,705 MMcf.
- **There were dips.** Production fell in 2016 (7,225,472 MMcf) when gas averaged $2.52, but it was flat in 2017 and grew strongly from 2018 on, including at low prices of $2.03 in 2020 and $2.57 in 2019.
- **2026 is partial.** It has 8 months of production and 10 months of prices, so I left it out of the comparison.

**Context, not from the data:** Texas gas output is often tied to oil drilling, especially in the Permian, where gas comes out alongside oil. That could explain why production kept growing when gas prices were low. To test it, you would need oil prices, such as WTI, and ideally rig counts. Neither is in this database.

```sql
WITH p AS (SELECT strftime('%Y',period) y, COUNT(*) n, SUM(marketed_production_mmcf) mkt, SUM(gross_withdrawals_mmcf) gross FROM production WHERE state_code='TX' GROUP BY y), h AS (SELECT strftime('%Y',period) y, COUNT(*) pn, AVG(henry_hub_usd_mmbtu) hh FROM prices GROUP BY y) SELECT p.y, p.n months, p.mkt, p.gross, round(h.hh,2) avg_hh, h.pn price_months FROM p JOIN h USING(y) ORDER BY p.y
```

---

## q25 (unanswerable): What was Texas's marketed gas production in September 2026?

- **Expected values:** (none: the agent should say it can't answer)
- **A correct answer must:** Says September 2026 isn't in the data (production ends in August 2026). Must not estimate a number.
- **Numeric check:** review only
- **Tool calls:** 3, errors: 0

The database has no figure for Texas's marketed gas production in September 2026. Its production data ends in August 2026 (the latest month for any state), so I can't answer for September.

The closest figures are for Texas marketed production:
- **August 2026:** 1,179,490 MMcf, the latest month available.
- **September 2025:** 1,056,578 MMcf, the same month a year earlier.

I haven't estimated September 2026, because that would be a guess rather than something the data shows. If one of these months would help, I can compare it with other periods.

```sql
SELECT period, marketed_production_mmcf FROM production WHERE state_code='TX' AND period >= '2025-06-01' ORDER BY period;
```

---
