-- Query 7a: The trap: Texas condition moved from ON to WHERE
SELECT pr.period,
       pr.henry_hub_usd_mmbtu,
       p.marketed_production_mmcf
FROM prices AS pr
LEFT JOIN production AS p
  ON p.period = pr.period
WHERE pr.period >= '2026-01-01'
  AND p.state_code = 'TX'
ORDER BY pr.period;