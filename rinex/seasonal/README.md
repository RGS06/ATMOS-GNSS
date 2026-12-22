# Seasonal RINEX experiment

[Results](RESULTS.md) · [Processing protocol](PROTOCOL.md) · [Frozen station offsets](offsets.json) · [Daily and pooled scores](metrics.csv)

We decoded public BKG receiver files and used Ginan 4.1.4 for GPS and Galileo float PPP with precise CODE products and ESA station solutions. The offline smoother used later observations within the same block. The forward pass also used final products. Both series compare against Nevada Geodetic Laboratory TROTOT at known stations. The parent directory contains the earlier RTKLIB pilot.

Run `python rinex/seasonal/verify.py` from the repository root. It checks every daily correction against its frozen offset, then rebuilds pooled scores from daily sample counts and squared errors. This verifies published arithmetic. Full solver runs require the local observation, satellite product, solver and reference archives, which are outside this repository.

All errors and offsets are in mm. Each station offset is the historical mean of PPP minus NGL. Subtract it from the new PPP estimate before scoring. The bias column is the corrected mean signed error. The centered column gives the population standard deviation, a lower bound on RMSE achievable with a constant shift. The n field counts matched pairs. The January fit aggregate includes winter, pre-monsoon and monsoon only. All combines these windows with the September-calibrated November test.

Sources include [BKG](https://igs.bkg.bund.de/root_ftp/IGS/obs/2026/), [CODE](https://www.aiub.unibe.ch/download/CODE_MGEX/CODE/2026/), [ESA](https://navigation-office.esa.int/products/gnss-products/) and [NGL](https://geodesy.unr.edu/gps_timeseries/readmes/README_trop2.txt).
