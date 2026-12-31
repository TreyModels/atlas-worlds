# Earlier Chinese provincial enrolment tables

The 2015–20 regional tables use vocational admissions excluding technical schools. Their national figures equal Ministry of Education totals after subtracting technical schools. They are comparable with the 2021–24 provincial series. The old vocational admission field is the third numerical column and the stock is the seventh. From 2021 the corresponding columns are fourth and fifth. No values were filled from national totals.

I downloaded and verified eleven historical tables. Each has all 31 provincial rows and one national total. The sum of provinces agrees with every extracted field, the national admissions and graduates match the full national series, and the grade counts reconcile to the reported rolls. Junior and vocational enrolment has a fourth-grade category in the older series. School counts are institutions reporting ordinary senior-high provision and first-grade classes are operating sections. They do not measure empty places or buildings constructed.

The missing provincial tables returned access errors or redirects. The original links are in sources.csv. The 2019 junior table is listed in the [regional index](https://hudong.moe.gov.cn/jyb_sjzl/moe_560/jytjsj_2019/gd/index_1.html). There are complete 2015 ordinary, vocational and junior tables for all provinces. Other confirmed provincial columns are ordinary in 2016, 2017 and 2020, junior in 2018 and 2020, vocational in 2018 and 2019 and school and first-grade class counts in 2016 and 2017. These files cannot support an annual provincial pre-2021 trend. National data are complete for all years.

## Ordinary share among ordinary and nontechnical vocational admissions

The national linear slope was +0.437 percentage points per year in 2015–20 and +2.087 in 2021–24. The ordinary share rose 6.319 points from 2021 to 2024, compared with 1.311 points implied by the earlier annual slope. The level at the beginning of each comparison is separate from its slope.

The province sensitivity uses the 2015 and 2021 endpoints to estimate the earlier average annual change and four annual observations to fit the 2021–24 slope. In 28 of 31 provinces, the later slope exceeds the earlier endpoint slope. The exceptions are Beijing, Guizhou and Qinghai. The median acceleration was 1.74 percentage points per year. This is a two-date benchmark extending through 2021. It cannot reveal the shape of the earlier trend between the two endpoints.

The data and scripts are local. parse.py validates the published tabular copies in tables against the earlier country-level records. trends.py joins the available regional records with the current china-provinces files and the national admissions series. The outputs are moe.csv, panel.csv, shares.csv and trend.csv. fetch.py and fetch_en.py retrieve public table copies when accessible.
