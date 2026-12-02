-- Query 6: Texas monthly marketed production alongside the Henry Hub price, since 2022
SELECT p.period,
       p.marketed_production_mmcf,
       pr.henry_hub_usd_mmbtu
FROM production AS p
JOIN prices AS pr
  ON p.period = pr.period
WHERE p.state_code = 'TX'
  AND p.period >= '2022-01-01'
ORDER BY p.period;