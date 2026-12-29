# What could the grade 4 starting salary buy?

In July 2015, the [government salary schedule, p. 5](https://www.dbm.gov.ph/wp-content/uploads/EO/EO-No-76.pdf#page=5) set the monthly salary at grade 4, step 1 at ₱11,181. The two [July vacancy notices](https://www.prc.gov.ph/article/prc-announcement-vacant-positions-july-24-2015/2561) gave the grade only. In October 2026, the [two vacancies, rows 14 and 29](https://prc.gov.ph/sites/default/files/CENTRAL%20OFFICE%20%28October%2028%2C%202026%29.pdf) each offered ₱17,506, the [step 1 rate for that grade, p. 8](https://www.dbm.gov.ph/wp-content/uploads/Issuances/2026/National-Budget-Circular/NATIONAL-BUDGET-CIRCULAR-NO.-601_NEW.pdf#page=8).

The monthly starting rate rose 56.6% in pesos. National consumer prices rose 51.8% over the same period. In October 2026 pesos the old rate was ₱16,972.76. The new rate bought about **3.1% more**. This compares the purchasing power of the same pay grade at two dates. The notices do not tell us how much the commission paid a particular hire or what a diploma added to earnings.

| National all-items consumer price index, 2018 = 100 | Value | Source |
|---|---:|---|
| July 2015 | 91.3043478260870 | [Philippine Statistics Authority, all-income households, table 0012M4ACP28](https://openstat.psa.gov.ph/PXWeb/pxweb/en/DB/DB__2M__PI__CPI__2018NEW/0012M4ACP28.px/), official backcast for years before the new base |
| October 2026 | 138.6 | [Bangko Sentral ng Pilipinas, table 33](https://www.bsp.gov.ph/Statistics/Prices/tab33_cpi_2018.aspx), Philippines, all items, October 2026. The adjacent September and November cells were 137.7 and 138.5. |

The July value comes from the PSA's published backcast. The calculation does not estimate missing vacancy terms. To retrieve this cell, select Philippines, all items, 2015, Jul. The codes below refer to those four labels when retrieved on 29 December 2026.

```sh
curl -fsSL -H 'Content-Type: application/json' \
  --data-binary '{"query":[{"code":"Geolocation","selection":{"filter":"item","values":["0"]}},{"code":"Commodity Description","selection":{"filter":"item","values":["0"]}},{"code":"Year","selection":{"filter":"item","values":["21"]}},{"code":"Period","selection":{"filter":"item","values":["6"]}}],"response":{"format":"json"}}' \
  'https://openstat.psa.gov.ph/PXWeb/api/v1/en/DB/2M/PI/CPI/2018NEW/0012M4ACP28.px'
```

```python
base, later = 11181, 17506
prices = 138.6 / 91.3043478260870
print(base * prices)                     # 16972.758 Oct 2026 pesos
print(100 * (prices - 1))                # 51.8% price increase
print(100 * (later / base - 1))          # 56.57% nominal increase
print(100 * (later / (base*prices) - 1)) # 3.14% real increase
```
