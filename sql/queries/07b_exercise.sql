-- Query 7: Every price month since 2010 that has no Texas production row
SELECT pr.period,
       pr.henry_hub_usd_mmbtu,
       p.marketed_production_mmcf
FROM prices AS pr
LEFT JOIN production AS p
  ON p.period = pr.period
  AND p.state_code = 'TX'
WHERE p.state_code IS NULL
ORDER BY pr.period;