-- Query 4: Annual marketed production by state, complete years only
SELECT state_code,
       strftime('%Y', period)        AS year,
       COUNT(*)                      AS months,
       SUM(marketed_production_mmcf) AS total_marketed_mmcf
FROM production
GROUP BY state_code, year
HAVING COUNT(*) = 12
ORDER BY state_code, year;