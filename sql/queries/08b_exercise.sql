-- Query 8b: Total 2025 marketed production by basin, largest first
SELECT s.main_basin,
       SUM(p.marketed_production_mmcf) AS total_marketed_mmcf
FROM production AS p
JOIN states AS s
  ON p.state_code = s.state_code
WHERE p.period >= '2025-01-01'
  AND p.period < '2026-01-01'
GROUP BY s.main_basin
ORDER BY total_marketed_mmcf DESC;