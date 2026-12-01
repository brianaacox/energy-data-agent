-- Query 3: Average Henry Hub price for each year from 2020 on
SELECT strftime('%Y', period) AS year,
       COUNT(*)                                AS months,
       ROUND(AVG(henry_hub_usd_mmbtu), 2) AS avg_price_usd_mmbtu
FROM prices
WHERE period >= '2020-01-01'
GROUP BY year
ORDER BY year ASC;