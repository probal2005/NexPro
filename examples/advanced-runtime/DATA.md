# COVID-19 historical snapshot provenance

`covid-snapshot.csv` is a derived educational extract of COVID-19 data
from Johns Hopkins University on behalf of its Center for Systems Science
and Engineering. Copyright Johns Hopkins University 2020. The original
dataset is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The input is the archived global confirmed time-series CSV at
[revision 4360e502](https://github.com/CSSEGISandData/COVID-19/blob/4360e50239b4eb6b22f3a1759323748f36752177/csse_covid_19_data/csse_covid_19_time_series/time_series_covid19_confirmed_global.csv).
The extract selects Bangladesh and US, sums rows by country for each of
2020-04-01, 2021-01-01, 2022-01-01 and 2023-03-09, and renames the result
columns to `country,date,confirmed`. Values are cumulative confirmed reports
at the selected historical snapshots.

The derived CSV is distributed under the source dataset's CC BY 4.0 terms.
See the [source terms of use](https://github.com/CSSEGISandData/COVID-19/tree/4360e50239b4eb6b22f3a1759323748f36752177#terms-of-use).
