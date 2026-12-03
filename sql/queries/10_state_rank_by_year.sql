-- Query 10: State rankings by annual marketed production, every five years
SELECT strftime('%Y', period)        AS year,
       state_code,
       SUM(marketed_production_mmcf) AS total_marketed_mmcf,
       RANK() OVER (PARTITION BY strftime('%Y', period)
                    ORDER BY SUM(marketed_production_mmcf) DESC) AS rank_in_year
FROM production
WHERE strftime('%Y', period) IN ('2010', '2015', '2020', '2025')
GROUP BY year, state_code
ORDER BY year, rank_in_year;