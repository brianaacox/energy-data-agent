-- Query 1: Pennsylvania and West Virginia monthly production in January 2019
SELECT period, state_code,
       gross_withdrawals_mmcf,
       marketed_production_mmcf
FROM production
WHERE state_code IN ('PA', 'WV')
  AND period >= '2019-01-01'
  AND period < '2020-01-01'
ORDER BY state_code,period;