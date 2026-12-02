-- Query 5: Total marketed production by region, 2025
SELECT s.region,
       COUNT(DISTINCT p.state_code)    AS states,
       COUNT(*)                        AS state_months,
       SUM(p.marketed_production_mmcf) AS total_marketed_mmcf
FROM production AS p
JOIN states AS s
  ON p.state_code = s.state_code
WHERE p.period >= '2025-01-01'
  AND p.period < '2026-01-01'
GROUP BY s.region
ORDER BY total_marketed_mmcf DESC;