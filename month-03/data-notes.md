# Month 3 data notes

| Input | Source or derivation | Role in Week 14 | CRS / notes |
|---|---|---|---|
| `data/processed/week11_validated_settlements.gpkg`, layer `settlements_validated` | Validated output created from the GRID3 settlement extents workflow in Month 1 and Week 11 | Polygon layer; 130 settlement blocks | EPSG:32632; `block_id`, `building_count`, geometry |
| `data/facilities.csv` | Small project facility coordinate table used in Week 10–11; mapped project points for the Port Harcourt study | Point input for nearest distance and 2 km reach | Coordinates supplied as longitude/latitude in EPSG:4326 and reprojected to EPSG:32632 |
| `data/settlement_attributes.csv` | Derived from the project’s own `data/week10_settlement_points.csv`; one row per `block_id`; classes are based on the existing `building_count` values | Name-keyed table joined to polygons by `block_id` | CSV table; 130 rows; not a population estimate |
| `data/port_harcourt_scene_2024-01-15.tif` | Local deterministic two-band teaching raster created by the Week 14 pipeline if absent; based on the Week 12 teaching-scene workflow | Raster input for red/NIR NDVI summaries | EPSG:32632; ignored by Git; no `.tif` is committed |

## Sources carried forward

The settlement layer originates from the official [GRID3 NGA Settlement Extents v4.1](https://data.grid3.org/datasets/GRID3::grid3-nga-settlement-extents-v4-1/about) source and the Port Harcourt boundary/data-preparation workflow described in the root [data-note.md](../data-note.md). The facility points are a small project working dataset, not a claim that all formal facilities are mapped. Week 12 documents the teaching raster convention in [week-12/README.md](week-12/README.md).

## Outputs and reproducibility

The pipeline writes the GeoPackage, CSV, map PNG, and log to `week-14/outputs/`. Generated GeoPackages and the local raster are ignored so the repository contains no `.tif` files and no unnecessary binary raster data. Running `uv run month-03/week-14/pipeline.py` recreates the raster and all outputs from the committed vector and CSV inputs.
