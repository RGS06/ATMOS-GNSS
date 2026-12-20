"""Build the training CSV from authorised NGL annual archives and the weather snapshot."""
import gzip
import zipfile
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
KEYS = ["site_code", "timestamp_utc"]
FIELDS = ["ztd_mm", "pwv_mm", "tm_k"]


def records(path, site, year):
    with zipfile.ZipFile(path) as archive:
        for name in archive.namelist():
            if not name.endswith(".trop.gz"):
                continue
            with archive.open(name) as entry, gzip.open(entry, "rt", encoding="ascii", errors="replace") as stream:
                active = False
                for line in stream:
                    if line.startswith("+TROP/SOLUTION"):
                        active = True
                    if line.startswith("-TROP/SOLUTION"):
                        break
                    if not active or not line.lstrip().startswith(site + " "):
                        continue
                    parts = line.split()
                    yy, day, second = map(int, parts[1].split(":"))
                    if yy != year % 100 or not 0 <= second < 86400 or second % 300:
                        raise ValueError(f"Unexpected epoch in {name}")
                    yield ((day - 1) * 86400 + second, float(parts[2]), float(parts[9]), float(parts[11]))


def annual_means(site, year):
    path = ROOT / "raw" / f"{site}.{year}.trop.zip"
    data = pd.DataFrame.from_records(records(path, site, year), columns=["seconds", *FIELDS])
    if data.empty or not np.isfinite(data[FIELDS].to_numpy()).all():
        raise ValueError(f"Missing or invalid observations in {path}")
    data = data.sort_values("seconds")
    groups = data.groupby(data.seconds // 3600)
    complete = (groups.size() == 12) & (groups.seconds.nunique() == 12)
    hourly = groups[FIELDS].mean().loc[complete].copy()
    hourly["site_code"] = site
    hourly["timestamp_utc"] = pd.Timestamp(f"{year}-01-01", tz="UTC") + pd.to_timedelta(hourly.index, unit="h")
    return hourly


if __name__ == "__main__":
    weather = pd.read_csv(ROOT / "weather.csv.gz", parse_dates=["timestamp_utc"])
    gnss = pd.concat([annual_means(site, year) for site in ["HYDE", "IISC", "LCK4", "SHLG"]
                      for year in range(2024, 2027)], ignore_index=True)
    merged = weather.merge(gnss, on=KEYS, how="left", validate="1:1")
    print(f"{merged.ztd_mm.count():,} complete GNSS station-hours in {len(merged):,} weather rows")
    merged.to_csv(ROOT / "hourly.csv.gz", index=False, mode="x")

