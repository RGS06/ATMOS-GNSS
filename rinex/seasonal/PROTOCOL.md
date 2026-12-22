# Seasonal validation protocol

All dates are 2026. Each five-day block starts an independent Ginan float PPP run per receiver. The benchmark compares GNSS estimates with NGL TROTOT, another GNSS solution with potential shared systematic errors. It measures agreement at known sites. It cannot establish absolute accuracy, performance at unseen stations, or long-term seasonal reliability.

| Folder | Role | Dates | Calibration |
|---|---|---|---|
| 5 | Historical fit only | Jan 5–9 | Uncorrected |
| 26 | Winter test | Jan 28–Feb 1 | Jan 5–9 |
| 100 | Pre-monsoon test | Apr 10–14 | Jan 5–9 |
| 191 | Monsoon test | Jul 10–14 | Jan 5–9 |
| 307 | Post-monsoon test | Nov 3–7 | Sep 26–30 |

The late January block moved by two days because BKG lacked day 027 SHLG observations. The folder retains the original candidate number. The incomplete block is excluded. November uses the latest common five-day block in the local NGL archives. The earlier October validation is excluded. Dates were chosen using availability before evaluating errors. Season names refer to calendar periods. Weather regimes and monsoon onset were not independently classified.

The September coefficients cannot be tested prospectively on January, April or July of the same year. For those three windows an independent replay subtracts the station and method mean signed PPP minus NGL error from January 5–9. Neither model uses test labels. All rows in a block are evaluated with identical fixed offsets. Backtest design and solver settings were informed by previous experiments, including later calendar dates. This is retrospective temporal validation of the correction, not a blind operational trial. Product publication delays, final orbits, daily station positions and global model availability are not simulated. Seasonal effects are confounded with calibration age, equipment, processing products and weather. The combined score mixes two fits.

## Inputs and checks

The local archive records URLs and SHA-256 digests in each products.tsv. The folder numbers identify local experiments. Seven training and two winter station navigation files use combined BKG BRDC00WRD for the same date where individual navigation files were missing. Receiver observations are always site-specific. Historical Shillong loading coefficients use day 005 coordinates. November uses the original bias_test static loading model. ESA station solutions, CODE MGEX products, antenna models, ERP and geophysical models support retrospective processing. July 13 IISC has 2,775 of 2,880 receiver epochs. Never interpolate missing measurements.

The solver uses GPS and Galileo with 60-second processing. The offline RTS pass uses future observations inside each block only. The forward comparison still uses final products. Exclude the first two hours once per block. Require an observed epoch, finite paired estimates, forward sigma in (0,20] mm and a matched reference in [1000,3500] mm on nominal five-minute labels. Maximum 1,416 pairs per station per block. The first scored date in each block covers 22 hours. The timestamp convention follows bias_test without a fitted time shift. Predictions and their hashes precede reference joins. Digests are integrity checks, not independent timestamps.
