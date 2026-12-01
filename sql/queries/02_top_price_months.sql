-- Query 2: The 10 months with the highest Henry Hub spot price since 2010
SELECT period,
       henry_hub_usd_mmbtu
FROM prices
ORDER BY henry_hub_usd_mmbtu DESC,
         period
LIMIT 10;