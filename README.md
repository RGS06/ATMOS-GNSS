# ATMOS-GNSS

**[Open the live Observatory](https://rgs06.github.io/ATMOS-GNSS/)** · Explore the archived results in your browser without installing Python.

ATMOS-GNSS estimates atmospheric water vapour from GNSS signal delays at four Indian reference stations. It uses the resulting precipitable water vapour (PWV) series to forecast the next 1, 3 and 6 hours and test how much information PWV adds to a rainfall classifier.

The local **Observatory** replays archived predictions, compares forecast errors, maps six weather-based estimates and shows where missing observations affect seasonal comparisons. It runs offline after installation. Developed for the CORS Hackathon 2026 Climate Research Model challenge.

## Raw GNSS validation

[Seasonal ZTD results](rinex/seasonal/RESULTS.md) cover 16,982 paired epochs at Bengaluru, Lucknow and Shillong. Historical station offsets reduced offline RMSE from **12.59 to 7.68 mm**. Daily RMSE fell below 10 mm on **50 of 60 station-days**, including 7 of 15 in July. The study used two historical fits. These delays did not feed the PWV forecasts.

See the [method and checks](rinex/seasonal/README.md) for the separate Ginan study. The original RTKLIB comparison remains available in the Observatory.

## Run the Observatory

Use Python 3.10. The dashboard reads the included results, so it needs only Plotly. No account or model download is required.

```sh
git clone https://github.com/RGS06/ATMOS-GNSS.git
cd ATMOS-GNSS
python -m venv .venv
```

Activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `source .venv/bin/activate` on macOS and Linux.

```sh
python -m pip install plotly==5.23.0
python observatory/serve.py
```

Open [localhost:8765](http://127.0.0.1:8765/) if the browser does not start. Use `--quiet` to suppress browser launch and Ctrl+C to stop the server.

Select a station and lead time in **Overview**. Move the timeline to compare a forecast with the later PWV retrieval. **Seasonality** hides monthly means below 90% coverage. **Regional map** shows estimates at Survey of India coordinates. **Validation** includes a delay-to-PWV calculator and station holdout results.

## How it works

1. `prepare.py` reads NGL troposphere archives and requires 12 distinct five-minute epochs per complete hour. It joins the resulting series to hourly weather on a UTC grid and leaves missing GNSS values empty.
2. `train.py` subtracts the pressure-dependent hydrostatic delay from total zenith delay. A four-station fit on 2024 data gives weighted mean temperature **Tm = 190.10579 + 0.3246174 Ts**, with both temperatures in kelvin. This converts wet delay to PWV in millimetres.
3. Gradient-boosted trees use weather, location, calendar features and regional PWV history. Training uses 2025 issues and targets. Forecasts require 25 consecutive hourly retrievals and start at the end of the input hour. Evaluation uses the available 2026 record through mid-November.
4. The spatial test withholds each station from both temperature calibration and model training. It estimates current PWV using weather and location without local GNSS observations.

## Results

Persistence repeats the latest PWV value. Both methods use the same test windows for each lead. Lower root mean square error (RMSE) is better.

| Lead | Test windows | Model RMSE | Persistence RMSE | Reduction |
| --- | ---: | ---: | ---: | ---: |
| 1 h | 26,105 | 0.867 mm | 1.036 mm | 16.3% |
| 3 h | 26,077 | 2.140 mm | 2.403 mm | 11.0% |
| 6 h | 26,035 | 3.312 mm | 3.653 mm | 9.3% |

- **Retrieval.** Regional PWV RMSE against NGL was 1.283 mm, compared with 1.485 mm using the Bevis temperature equation. Both share the same total delay, so this measures agreement with a related reference.
- **Rain.** Adding regional PWV increased average precision from 0.4829 to 0.5636 for at least 2 mm of archived rain during the next six hours. The classifier uses unrounded sums. Seven totals fell just below the threshold in floating-point arithmetic.
- **Spatial transfer.** RMSE increased from 6.25 mm at familiar stations to 8.91 mm at held-out stations. No local GNSS observations were available to score the six mapped estimates.

See [full metrics](results/metrics.json) for features and per-station errors. These retrospective results do not establish live forecasting skill. Archive publication latency is unknown, and the rain labels lack independent gauge verification.

## Rebuild the experiment

Work in a fresh clone. Training replaces the files in `results/`. The original Streamlit view is optional and runs with `python -m streamlit run app.py` after installing all dependencies.

```sh
python -m pip install -r requirements.txt
```

Download the 12 annual archives from the [NGL IGS20 troposphere directory](https://geodesy.unr.edu/gps_timeseries/IGS20/trop/) for **HYDE, IISC, LCK4 and SHLG**, years **2024–2026**, subject to provider terms. Place the ZIPs directly in `raw/` without extracting them. For example, [IISC.2024.trop.zip](https://geodesy.unr.edu/gps_timeseries/IGS20/trop/IISC/IISC.2024.trop.zip) belongs at `raw/IISC.2024.trop.zip`.

```sh
python prepare.py
python train.py
python verify.py
```

The original snapshot yielded 87,341 complete station-hours in 258,000 weather rows. Upstream archives can change, especially the partial 2026 files. Compare archive hashes against [the original manifest](archive_hashes.json) before expecting the same results. Preparation refuses to overwrite an existing `hourly.csv.gz`. To retain local estimators, use `python train.py --save-models` in place of the training command. Restart the dashboard after rebuilding.

## Data and attribution

- [Nevada Geodetic Laboratory](https://geodesy.unr.edu/gps_timeseries/readmes/README_trop2.txt) provides processed GNSS delays and reference values. The public replay contains regional retrievals and model outputs. Source archives and the merged training file stay local. The forecast replay uses processed NGL delays. A separate RINEX pilot evaluates independently processed delays against NGL.
- Weather by [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). `weather.csv.gz` combines hourly station extracts for 1 January 2024 through 10 December 2026 UTC. Automatic model selection means the archive may mix products.
- [Survey of India](https://cors-r2.surveyofindia.gov.in/sbc/spider-business-center) provided location metadata for BANG, UDPI, ATBM, KRSO, NASK and KCHI. The public map rounds these coordinates to two decimal places. No portal credentials or receiver files are needed.
- [Natural Earth](https://www.naturalearthdata.com/downloads/50m-gray-earth/gray-earth-with-shaded-relief/) provides the cropped shaded relief background. Map shading represents terrain.

