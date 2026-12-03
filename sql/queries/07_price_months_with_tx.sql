-- Query 7: Every 2026 price month, with Texas production where it exists
SELECT pr.period,
       pr.henry_hub_usd_mmbtu,
       p.marketed_production_mmcf
FROM prices AS pr
LEFT JOIN production AS p
  ON p.period = pr.period
 AND p.state_code = 'TX'
WHERE pr.period >= '2026-01-01'
ORDER BY pr.period;