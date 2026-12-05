"""Reusable functions for the Port Harcourt Week 14 pipeline."""
from __future__ import annotations

import logging
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask
from rasterio.transform import from_bounds


def load_polygons(path: Path, layer: str) -> gpd.GeoDataFrame:
    """Load validated settlement polygons and set a projected CRS."""
    polygons = gpd.read_file(path, layer=layer)
    if polygons.crs is None:
        polygons = polygons.set_crs("EPSG:32632")
    return polygons.to_crs("EPSG:32632")


def load_points(path: Path) -> gpd.GeoDataFrame:
    """Load facility coordinates from CSV and convert them to EPSG:32632."""
    table = pd.read_csv(path)
    points = gpd.GeoDataFrame(
        table,
        geometry=gpd.points_from_xy(table["longitude"], table["latitude"]),
        crs="EPSG:4326",
    )
    return points.to_crs("EPSG:32632")


def join_attributes(polygons: gpd.GeoDataFrame, path: Path) -> gpd.GeoDataFrame:
    """Join the settlement attribute table to polygons by the block name."""
    attributes = pd.read_csv(path, dtype={"block_id": str})
    result = polygons.merge(attributes, on="block_id", how="left", validate="one_to_one")
    return gpd.GeoDataFrame(result, geometry="geometry", crs=polygons.crs)


def add_spatial_indicators(polygons: gpd.GeoDataFrame, points: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add area, building density, nearest facility distance and facility count."""
    result = polygons.copy()
    result["area_ha"] = result.geometry.area / 10_000
    result["building_density_per_ha"] = result["building_count"] / result["area_ha"].replace(0, np.nan)
    nearest = gpd.sjoin_nearest(
        result[["block_id", "geometry"]],
        points[["facility", "geometry"]],
        how="left",
        distance_col="nearest_facility_m",
    )
    result["nearest_facility_m"] = nearest.groupby("block_id")["nearest_facility_m"].min().reindex(result["block_id"]).to_numpy()
    joined = gpd.sjoin(result[["block_id", "geometry"]], points[["facility", "geometry"]], predicate="within", how="left")
    counts = joined.groupby("block_id").size().reindex(result["block_id"], fill_value=0)
    result["facility_count_same_polygon"] = counts.to_numpy()
    result["facility_within_2000m"] = (result["nearest_facility_m"] <= 2000).astype(int)
    return result


def add_raster_indicator(polygons: gpd.GeoDataFrame, raster_path: Path) -> gpd.GeoDataFrame:
    """Calculate mean NDVI inside each polygon from the two-band raster."""
    result = polygons.copy()
    values: list[float] = []
    with rasterio.open(raster_path) as src:
        for geometry in result.geometry:
            bands, _ = mask(src, [geometry], crop=True, filled=False)
            red_values = bands[0].astype("float32")
            nir_values = bands[1].astype("float32")
            denominator = nir_values + red_values
            ndvi = np.ma.masked_where(denominator == 0, (nir_values - red_values) / denominator)
            values.append(float(ndvi.mean()) if ndvi.count() else np.nan)
    result["mean_ndvi"] = values
    return result


def validate_results(result: gpd.GeoDataFrame, expected_count: int, logger: logging.Logger) -> None:
    """Log warnings when row counts, geometries, joins, or raster values look wrong."""
    if len(result) != expected_count:
        logger.warning("CHECK row count changed: expected=%s got=%s", expected_count, len(result))
    if result.geometry.is_empty.any() or result.geometry.isna().any():
        logger.warning("CHECK empty or missing geometry detected")
    if result["nearest_facility_m"].isna().any():
        logger.warning("CHECK nearest facility distance missing for some polygons")
    if result["mean_ndvi"].isna().any() or not result["mean_ndvi"].between(-1, 1).all():
        logger.warning("CHECK NDVI contains missing or out-of-range values")
    logger.info("CHECK complete rows=%s invalid_geometries=%s missing_ndvi=%s", len(result), int(result.geometry.is_empty.sum()), int(result.mean_ndvi.isna().sum()))


def write_outputs(result: gpd.GeoDataFrame, output_dir: Path, map_path: Path, logger: logging.Logger) -> None:
    """Write the indicator GeoPackage, CSV table, and map PNG."""
    output_dir.mkdir(parents=True, exist_ok=True)
    gpkg = output_dir / "port_harcourt_indicators.gpkg"
    result.to_file(gpkg, layer="settlement_indicators", driver="GPKG")
    result.drop(columns="geometry").to_csv(output_dir / "port_harcourt_indicators.csv", index=False)

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 8))
    result.plot(column="mean_ndvi", ax=ax, cmap="YlGn", legend=True, legend_kwds={"label": "Mean NDVI", "shrink": 0.7}, edgecolor="black", linewidth=0.15)
    logger.info("MAP indicator=mean_ndvi legend=present")
    ax.set_title("Port Harcourt settlement indicators\nMean NDVI with facility proximity")
    ax.set_axis_off()
    fig.tight_layout()
    fig.savefig(map_path, dpi=180, bbox_inches="tight")
    plt.close(fig)
    logger.info("OUTPUT gpkg=%s csv=%s map=%s", gpkg.name, (output_dir / "port_harcourt_indicators.csv").name, map_path.name)
