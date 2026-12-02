-- Query 6: Texas by year, 2020 onward, complete years only, with total marketed production and the average Henry Hub price
SELECT 
       strftime('%Y', p.period)        AS year,
       COUNT(*)                                AS months,
       SUM(p.marketed_production_mmcf)           AS total_marketed_mmcf,
       ROUND(AVG(pr.henry_hub_usd_mmbtu), 2) AS avg_price_usd_mmbtu
FROM production AS p
JOIN prices AS pr
  ON p.period = pr.period
WHERE p.state_code = 'TX'
  AND p.period >= '2020-01-01'
  GROUP BY year
HAVING COUNT(*) = 12
ORDER BY year;