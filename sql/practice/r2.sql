--- Which states had more than 3,000,000 mmcf of marketed production in 2023, couting only complete years
SELECT state_code,
       strftime('%Y', period)        AS year,
       COUNT(*)                      AS months,
       SUM(marketed_production_mmcf) AS total_marketed_mmcf
FROM production
WHERE period >= '2023-01-01'
    AND period < '2024-01-01'
GROUP BY state_code, year
HAVING COUNT(*) = 12 AND total_marketed_mmcf > 3000000
ORDER BY state_code, year;