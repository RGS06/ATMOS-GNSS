"""Export only the Observatory's public assets and data for GitHub Pages."""
from pathlib import Path
import sys
from serve import P, files

output = Path(sys.argv[1] if len(sys.argv) == 2 else "_site")
output.mkdir(parents=True, exist_ok=False)
for name in ("precision.json", "app.js", "index.html", "style.css", "terrain.png"):
    (output / name).write_bytes((P / name).read_bytes())

expected = {"stations.json", "regions.json", "monthly.json", "metrics.json",
            "IISC.json", "HYDE.json", "SHLG.json", "LCK4.json", "plotly.js",
            "monthly.csv", "replay.csv", "estimated.csv", "sites.geojson"}
if set(files) != {"/" + name for name in expected}:
    raise ValueError("Unexpected dashboard routes. Review the public file list.")
for name in sorted(expected):
    (output / name).write_bytes(files["/" + name][1])
print(f"Exported {len(expected) + 5} files to {output}")
