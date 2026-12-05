"""One-command Port Harcourt settlement-indicator pipeline."""
from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_bounds

from ward_tools import (
    add_raster_indicator,
    add_spatial_indicators,
    join_attributes,
    load_points,
    load_polygons,
    validate_results,
    write_outputs,
)

# Settings block: change these values for another study area or question.
ROOT = Path(__file__).resolve().parents[2]
POLYGON_PATH = ROOT / "data" / "processed" / "week11_validated_settlements.gpkg"
POLYGON_LAYER = "settlements_validated"
POINT_CSV = ROOT / "data" / "facilities.csv"
ATTRIBUTE_CSV = ROOT / "data" / "settlement_attributes.csv"
RASTER_PATH = ROOT / "data" / "port_harcourt_scene_2024-01-15.tif"
OUTPUT_DIR = ROOT / "month-03" / "week-14" / "outputs"
LOG_PATH = OUTPUT_DIR / "pipeline.log"
MAP_PATH = OUTPUT_DIR / "port_harcourt_indicators.png"
TARGET_CRS = "EPSG:32632"


def configure_logging() -> logging.Logger:
    """Create a fresh console and file logger for one pipeline run."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("week14_pipeline")
    logger.handlers.clear()
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
    file_handler = logging.FileHandler(LOG_PATH, mode="w", encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)
    return logger


def ensure_teaching_raster(polygons, logger: logging.Logger) -> None:
    """Create the ignored deterministic Week 12 teaching raster when absent."""
    if RASTER_PATH.exists():
        return
    minx, miny, maxx, maxy = polygons.total_bounds
    width, height = 180, 140
    transform = from_bounds(minx, miny, maxx, maxy, width, height)
    x = np.linspace(0, 1, width, dtype="float32")[None, :]
    y = np.linspace(0, 1, height, dtype="float32")[:, None]
    red = 0.22 + 0.06 * x + 0.02 * y
    nir = 0.52 + 0.12 * x + 0.04 * y
    RASTER_PATH.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(
        RASTER_PATH,
        "w",
        driver="GTiff",
        width=width,
        height=height,
        count=2,
        dtype="float32",
        crs=TARGET_CRS,
        transform=transform,
        nodata=-9999,
    ) as dst:
        dst.write(red, 1)
        dst.write(nir, 2)
    logger.info("RASTER prepared local deterministic teaching scene: %s", RASTER_PATH.name)


def main() -> None:
    logger = configure_logging()
    logger.info("START question=which Port Harcourt settlement blocks combine building density, facility proximity, and vegetation signal?")

    # Stage 1: load polygon, point and joined-table inputs.
    polygons = load_polygons(POLYGON_PATH, POLYGON_LAYER)
    points = load_points(POINT_CSV)
    joined = join_attributes(polygons, ATTRIBUTE_CSV)
    expected_count = len(joined)
    logger.info("INPUT polygons=%s points=%s table_rows=%s crs=%s", len(polygons), len(points), expected_count, TARGET_CRS)

    # Stage 2: create/read the raster input.
    ensure_teaching_raster(joined, logger)

    # Stage 3: spatial indicators: area, density, nearest facility, and reach.
    result = add_spatial_indicators(joined, points)
    logger.info("STAGE spatial indicators=area_ha,building_density_per_ha,nearest_facility_m,facility_within_2000m")

    # Stage 4: raster indicator: mean NDVI per settlement polygon.
    result = add_raster_indicator(result, RASTER_PATH)
    logger.info("STAGE raster indicator=mean_ndvi bands=red,nir")

    # Stage 5: checks and publication of all required outputs.
    validate_results(result, expected_count, logger)
    write_outputs(result, OUTPUT_DIR, MAP_PATH, logger)
    logger.info("COMPLETE rows=%s indicators=area_ha,building_density_per_ha,nearest_facility_m,facility_within_2000m,mean_ndvi", len(result))


if __name__ == "__main__":
    main()
