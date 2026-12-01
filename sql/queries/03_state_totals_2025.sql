-- Query 3: Total and average monthly marketed production by state, 2025
SELECT state_code,
       COUNT(*)                                AS months,
       SUM(marketed_production_mmcf)           AS total_marketed_mmcf,
       ROUND(AVG(marketed_production_mmcf), 0) AS avg_monthly_mmcf
FROM production
WHERE period >= '2025-01-01'
  AND period < '2026-01-01'
GROUP BY state_code
ORDER BY total_marketed_mmcf DESC;