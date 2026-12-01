-- Query 2: The 5 cheapest months since January 2020
SELECT period,
       henry_hub_usd_mmbtu
FROM prices
WHERE period >='2020-01-01'
ORDER BY henry_hub_usd_mmbtu ASC,
         period
LIMIT 5;