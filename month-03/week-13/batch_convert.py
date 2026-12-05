"""Batch-convert coordinate CSV files to GeoPackages with run logging.

The Egbeda fix is deliberate: derive the area from the complete filename stem,
normalise separators and case, then preserve the correct spelling "Egbeda".
The old approach used a shortened/stale name and produced an incorrect label.
"""
from __future__ import annotations

import argparse
import csv
import logging
import re
from pathlib import Path

import geopandas as gpd
import pandas as pd


def normalise_area_name(path: Path) -> str:
    """Turn a filename into a readable layer name, including the Egbeda fix."""
    key = re.sub(r"[^a-z0-9]+", "_", path.stem.lower()).strip("_")
    if key == "egbeda":  # Step 4 fix: retain the correct place name.
        return "Egbeda"
    return "_".join(part.capitalize() for part in key.split("_"))


def find_column(columns: list[str], *names: str) -> str | None:
    lowered = {column.strip().lower(): column for column in columns}
    for name in names:
        if name in lowered:
            return lowered[name]
    return None


def convert_one(input_path: Path, output_dir: Path) -> tuple[str, str, int, str]:
    """Convert one CSV and return filename, status, feature count, message."""
    frame = pd.read_csv(input_path)
    lon = find_column(list(frame.columns), "longitude", "lon", "x")
    lat = find_column(list(frame.columns), "latitude", "lat", "y")
    if not lon or not lat:
        raise ValueError("missing coordinate columns: expected longitude/latitude")
    if frame[[lon, lat]].isna().any().any():
        raise ValueError("empty coordinate value")

    points = gpd.GeoDataFrame(
        frame,
        geometry=gpd.points_from_xy(frame[lon], frame[lat]),
        crs="EPSG:4326",
    )
    layer = normalise_area_name(input_path)
    output_path = output_dir / f"{input_path.stem}.gpkg"
    output_dir.mkdir(parents=True, exist_ok=True)
    points.to_file(output_path, layer=layer, driver="GPKG")
    return input_path.name, "success", len(points), f"{output_path.name} layer={layer}"


def run_batch(input_dir: Path, output_dir: Path, summary_path: Path, log_path: Path) -> int:
    """Process all CSVs and continue after a deliberate or accidental failure."""
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("batch_convert")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    handler = logging.FileHandler(log_path, mode="w", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)

    rows: list[dict[str, object]] = []
    for input_path in sorted(input_dir.glob("*.csv")):
        try:
            filename, status, count, message = convert_one(input_path, output_dir)
            logger.info("SUCCESS file=%s features=%s %s", filename, count, message)
            rows.append({"file": filename, "status": status, "features": count, "message": message})
        except Exception as exc:  # one bad file must not stop the batch
            logger.error("FAILURE file=%s error=%s", input_path.name, exc)
            rows.append({"file": input_path.name, "status": "failure", "features": 0, "message": str(exc)})

    with summary_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["file", "status", "features", "message"])
        writer.writeheader()
        writer.writerows(rows)
    logger.info("BATCH COMPLETE files=%s successes=%s failures=%s", len(rows), sum(r["status"] == "success" for r in rows), sum(r["status"] == "failure" for r in rows))
    return sum(r["status"] == "failure" for r in rows)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("summary_csv", type=Path)
    parser.add_argument("run_log", type=Path)
    args = parser.parse_args()
    failures = run_batch(args.input_dir, args.output_dir, args.summary_csv, args.run_log)
    print(f"Batch complete: {failures} failure(s). Summary: {args.summary_csv}")


if __name__ == "__main__":
    main()
