"""Recalculate descriptive contrasts from published population-weighted rates."""
import json
from pathlib import Path

out=Path(__file__).resolve().parent
# Bloem and Villero (2024), JDE 171 article 103321, table 1, panel A.
# Rows are teens aged 15–19 and women aged 25–29, columns before and after SPP.
rates={'high_eligibility':[[70.658,57.547],[82.796,79.020]],
       'low_eligibility':[[75.751,67.110],[79.147,78.258]]}
def contrasts(group):
    (a,b),(c,d)=group
    return (b-a)-(d-c), (b/a)/(d/c)
high,h_ratio=contrasts(rates['high_eligibility'])
low,l_ratio=contrasts(rates['low_eligibility'])
result=dict(source='https://doi.org/10.1016/j.jdeveco.2024.103321',table='1A',
            source_rates=rates,absolute_triple_difference_per_1000=high-low,
            proportional_triple_difference_pct=100*(h_ratio/l_ratio-1),
            note='Descriptive computation from rounded weighted group means. Published municipality model and inference require the underlying panel.')
(out/'colombia_contrast.json').write_text(json.dumps(result,indent=2)+'\n')
print(high-low,100*(h_ratio/l_ratio-1))
