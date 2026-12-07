--- Total gross withdrawwals per state in 2024, highest first, count of months
SELECT state_code,
         COUNT(*)                      AS months,
         SUM(gross_withdrawals_mmcf) AS total_gross_mmcf
FROM production
WHERE period >= '2023-01-01'
    AND period < '2024-01-01'
GROUP BY state_code
ORDER BY total_gross_mmcf DESC;