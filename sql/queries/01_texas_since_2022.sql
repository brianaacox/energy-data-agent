-- Query 1: Texas monthly production since January 2022
SELECT period,
       gross_withdrawals_mmcf,
       marketed_production_mmcf
FROM production
WHERE state_code = 'TX'
  AND period >= '2022-01-01'
ORDER BY period;