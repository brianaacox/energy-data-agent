-- Query 8: Annual marketed production by region, with the average Henry Hub price
SELECT s.region,
       strftime('%Y', p.period)              AS year,
       COUNT(DISTINCT p.period)              AS months,
       SUM(p.marketed_production_mmcf)       AS total_marketed_mmcf,
       ROUND(AVG(pr.henry_hub_usd_mmbtu), 2) AS avg_price_usd_mmbtu
FROM production AS p
JOIN states AS s
  ON p.state_code = s.state_code
JOIN prices AS pr
  ON p.period = pr.period
WHERE p.period >= '2020-01-01'
GROUP BY s.region, year
HAVING COUNT(DISTINCT p.period) = 12
ORDER BY s.region, year;