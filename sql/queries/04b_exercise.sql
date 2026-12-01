-- Query 4: Texas only, the complete years in which total gross withdrawals exceeded 10,000,000 MMcf
SELECT state_code,
       strftime('%Y', period)        AS year,
       COUNT(*)                      AS months,
       SUM(gross_withdrawals_mmcf) AS gross_withdrawals_mmcf
FROM production
WHERE state_code = 'TX'
GROUP BY state_code, year
HAVING COUNT(*) = 12
  AND SUM(gross_withdrawals_mmcf) > 10000000
ORDER BY state_code, year;