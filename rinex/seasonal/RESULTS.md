# Seasonal ZTD validation | 2026

RMSE in millimetres against NGL TROTOT. The target requires every station-day to score strictly below 10 mm. Station cells show raw → corrected RMSE. Pooled scores weight matched epochs equally.

**Daily target missed.** All three stations passed together on 13 of 20 dates. Eight of ten offline misses occurred in July. The July 12 Bengaluru residual standard deviation was 13.40 mm even after removing the daily mean. The July 13 gap excluded ten five-minute labels.

Shillong worsened in every five-day window. Correction turned three passing station-days into misses at Shillong on April 10 and November 6 and Lucknow on July 10. Test a rolling bias with a fallback to zero on fresh dates using only reference data released before each decision. Diagnose the July 12 variability separately.

## Offline smoothing

| Window | Fit | Bengaluru | Lucknow | Shillong | Pooled | Days under 10 before → after | Pairs |
|---|---|---:|---:|---:|---:|---:|---:|
| Winter | January | 4.32 → 4.59 | 18.89 → 4.64 | 4.93 → 6.00 | 11.54 → 5.12 | 10 → 15 / 15 | 4248 |
| Pre-monsoon | January | 6.09 → 4.93 | 17.88 → 4.69 | 5.84 → 7.58 | 11.41 → 5.88 | 10 → 14 / 15 | 4248 |
| Monsoon | January | 15.83 → 13.48 | 12.31 → 10.72 | 7.20 → 8.23 | 12.29 → 11.01 | 5 → 7 / 15 | 4238 |
| Post-monsoon | September | 14.59 → 7.10 | 20.11 → 6.41 | 6.30 → 8.40 | 14.80 → 7.35 | 6 → 14 / 15 | 4248 |
| January fit | January | 10.09 → 8.68 | 16.61 → 7.27 | 6.06 → 7.33 | 11.76 → 7.79 | 25 → 36 / 45 | 12734 |
| All | Mixed | 11.38 → 8.32 | 17.55 → 7.06 | 6.12 → 7.61 | 12.59 → 7.68 | 31 → 50 / 60 | 16982 |

Worst day was Bengaluru on 2026-07-12 at 18.96 mm. The within-day standard deviation reached or exceeded 10 mm on 1 of 60 station-days. A constant offset cannot pass in those cases.

## Forward pass

| Window | Fit | Bengaluru | Lucknow | Shillong | Pooled | Days under 10 before → after | Pairs |
|---|---|---:|---:|---:|---:|---:|---:|
| Winter | January | 7.26 → 7.90 | 17.81 → 7.35 | 7.61 → 9.15 | 11.94 → 8.17 | 9 → 11 / 15 | 4248 |
| Pre-monsoon | January | 9.11 → 7.62 | 18.33 → 4.68 | 8.11 → 9.43 | 12.71 → 7.50 | 7 → 13 / 15 | 4248 |
| Monsoon | January | 19.92 → 17.66 | 12.60 → 11.14 | 9.21 → 10.51 | 14.60 → 13.48 | 5 → 6 / 15 | 4238 |
| Post-monsoon | September | 16.51 → 9.31 | 18.84 → 7.98 | 8.41 → 8.51 | 15.26 → 8.62 | 4 → 12 / 15 | 4248 |
| January fit | January | 13.30 → 11.99 | 16.45 → 8.17 | 8.34 → 9.71 | 13.13 → 10.08 | 21 → 30 / 45 | 12734 |
| All | Mixed | 14.17 → 11.38 | 17.08 → 8.12 | 8.36 → 9.43 | 13.69 → 9.73 | 25 → 42 / 60 | 16982 |

Worst day was Bengaluru on 2026-07-12 at 29.16 mm. The within-day standard deviation reached or exceeded 10 mm on 3 of 60 station-days. A constant offset cannot pass in those cases.

## Daily offline RMSE after correction

| Date | Bengaluru | Lucknow | Shillong | Matched pairs |
|---|---:|---:|---:|---:|
| 2026-01-28 | 4.81 | 5.32 | 4.97 | 792 |
| 2026-01-29 | 3.93 | 3.80 | 6.15 | 864 |
| 2026-01-30 | 3.54 | 4.78 | 4.42 | 864 |
| 2026-01-31 | 6.48 | 5.02 | 8.40 | 864 |
| 2026-02-01 | 3.51 | 4.19 | 5.14 | 864 |
| 2026-04-10 | 6.43 | 5.02 | **13.02** | 792 |
| 2026-04-11 | 5.29 | 3.86 | 5.81 | 864 |
| 2026-04-12 | 4.38 | 6.31 | 5.52 | 864 |
| 2026-04-13 | 4.17 | 3.96 | 5.89 | 864 |
| 2026-04-14 | 4.13 | 3.81 | 5.31 | 864 |
| 2026-07-10 | **13.70** | **14.94** | 6.57 | 792 |
| 2026-07-11 | **11.69** | 8.61 | 6.41 | 864 |
| 2026-07-12 | **18.96** | **11.10** | 4.54 | 864 |
| 2026-07-13 | **11.66** | 6.33 | 6.21 | 854 |
| 2026-07-14 | 9.33 | **11.12** | **13.89** | 864 |
| 2026-11-03 | 5.22 | 6.96 | 7.29 | 792 |
| 2026-11-04 | 6.43 | 7.07 | 9.48 | 864 |
| 2026-11-05 | 8.29 | 6.60 | 7.05 | 864 |
| 2026-11-06 | 6.60 | 5.12 | **11.01** | 864 |
| 2026-11-07 | 8.32 | 6.15 | 6.11 | 864 |

Bold values miss the threshold. See [protocol and limitations](PROTOCOL.md) and [all metrics](metrics.csv).
