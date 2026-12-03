-- Query 10b: The #2 state by marketed production in each complete year
WITH ranked as (
SELECT strftime('%Y', period)        AS year,
       state_code,
       SUM(marketed_production_mmcf) AS total_marketed_mmcf,
       RANK() OVER (PARTITION BY strftime('%Y', period)
                    ORDER BY SUM(marketed_production_mmcf) DESC) AS rank_in_year
FROM production
WHERE period >= '2010-01-01'
    AND period < '2026-01-01'
GROUP BY year, state_code)
SELECT year, state_code, total_marketed_mmcf
FROM ranked
WHERE rank_in_year = 2
ORDER BY year;
