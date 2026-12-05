# Week 14: Port Harcourt indicator pipeline

## Question

Which Port Harcourt settlement blocks combine higher building density, shorter distance to mapped facilities, and a measurable vegetation signal?

## How to run

From the repository root, run one command:

```bash
uv run month-03/week-14/pipeline.py
```

The script reads the polygon, point, joined-table, and raster inputs, runs the five stages, writes warnings and progress to the log, and rebuilds every output without manual steps. The local teaching raster is ignored by Git and is created deterministically if it is not already on the computer.

## Outputs

All outputs are in `month-03/week-14/outputs/`:

- `port_harcourt_indicators.gpkg` — 130 settlement polygons with indicators;
- `port_harcourt_indicators.csv` — tabular indicator output;
- `port_harcourt_indicators.png` — mean-NDVI map with legend;
- `pipeline.log` — stages, checks, warnings, and output paths.

## Indicators and checks

Each polygon receives area in hectares, building density, nearest mapped-facility distance, a 0/1 flag for a facility within 2,000 metres, and mean NDVI. The pipeline checks the expected row count, geometry validity, nearest-distance completeness, and NDVI range/missing values. These checks use `logger.warning()` when a result looks wrong; the current run records a warning for four polygons that have no valid raster cells.

The pipeline uses EPSG:32632 so distances and areas are measured in metres and square metres rather than degrees.
