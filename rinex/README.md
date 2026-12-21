# IISC raw GPS sensitivity experiment

27–29 October 2026, Bengaluru. The public dashboard contains only derived PPP estimates and aggregate comparisons. No observations, executables, credentials or reference time series are bundled.

| RMSE in mm | Original | Tighter |
|---|---:|---:|
| ZTD, 789 paired epochs | 47.07 | 16.74 |
| PWV, same epochs | 7.12 | 2.44 |

The original screened result was 47.12 mm on 790 epochs. One lacked a matching new solution. No gaps were filled. Bias fell from +31.97 to +8.63 mm. ZTD sample standard deviation fell from 35.76 to 12.66 mm versus 10.88 mm for NGL. Similar spread alone cannot establish tracking accuracy.

## Interpretation

Forward, daily GPS-only ionosphere-free static PPP. The only configuration change in the published run is stats-prntrop from 0.0001 to 0.000001. Stronger constraints can suppress real rapid changes. Formal precision is filter-dependent. Do not infer accuracy from it. Development checks included gradients, tide and antenna options, backwards processing, elevation masks and process noise. Retained the original 10 degree cutoff. The initial noise sweep used original screened times on days 300–301 (528 epochs). ZTD RMSE at 1e-5, 3e-6 and 1e-6 was 23.57, 17.84 and 17.02 mm respectively.

NGL influenced configuration selection only. No reference values enter the solver. Day 302 scored 16.15 mm after selection but had already appeared in the pilot. No independent blind validation or sub-10 mm result. Five-minute samples are correlated. Nominal NGL labels are matched to GPS labels, with the reference time convention still requiring verification. Weather uses the UTC hour after subtracting 18 seconds from GPS time. PWV inherits uncertainty from pressure, station height and the regional mean atmospheric temperature model. NGL is a comparison product. More stations, wet events and untouched dates are needed.

## Reproduce with prepared inputs

Use a fresh Windows directory with Python 3.10, pandas, the scripts here, static.conf, RTKLIB EX 2.5.1 rnx2rtkp.exe, igs20.atx and daily files 300 through 302 with .obs (IISC RINEX 3.04 at 30 s), .nav, .sp3 and .clk (IGS rapid orbit and clock products). Run python run.py once to create precision_run/solution.csv. This step needs no NGL input.

For python score.py supply the original pilot derived/comparison_5min.csv with gpst (naive GPS datetime), doy, eligible (boolean), zhd_mm, tm_k, ztd_mm, pwv_mm, ngl_ztd_mm and ngl_pwv_mm. This prepared comparison file is required and excluded from the repository. The original screen excludes the first two hours daily, requires PPP quality 6, at least five satellites, positive wet delay and formal sigma 0.01–20 mm. Repeat quality checks on the new solution and score only matched epochs. The output precision_run/precision.json corresponds to observatory/precision.json. No forecasting model or earlier result is updated.
