-- Query 9: Texas marketed production vs. the same month last year, latest 12 months
SELECT period,
       marketed_production_mmcf,
       LAG(marketed_production_mmcf, 12) OVER w AS same_month_last_year,
       ROUND(100.0 * (marketed_production_mmcf - LAG(marketed_production_mmcf, 12) OVER w)
                   / LAG(marketed_production_mmcf, 12) OVER w, 1) AS yoy_change_pct
FROM production
WHERE state_code = 'TX'
WINDOW w AS (ORDER BY period)
ORDER BY period DESC
LIMIT 12;