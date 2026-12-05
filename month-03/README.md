# Month 3: Geospatial Python and automation

## Question

For Port Harcourt Local Government Area, which settlement blocks combine higher building density, shorter distance to mapped facilities, and a measurable vegetation signal?

## What the pipeline does

The Week 14 pipeline connects the Month 1 GIS work with the Month 2 Python work. It loads 130 validated settlement polygons in EPSG:32632, loads three mapped facility points from a coordinate CSV, joins a settlement attribute table by `block_id`, and reads a two-band raster. It then calculates area, building density, nearest-facility distance, facility reach within 2,000 metres, and mean NDVI per settlement polygon. Finally, it checks the result, logs warnings, writes a GeoPackage and CSV, and exports a map with a legend.

The five stages are visible in `month-03/week-14/pipeline.py`: load vector and table inputs; prepare/read the raster; calculate spatial indicators; calculate the raster indicator; validate and write outputs. Reusable functions are in `ward_tools.py`, each with a short docstring.

## How to run

From the repository root:

```bash
uv run month-03/week-14/pipeline.py
```

No manual QGIS steps are needed. If the ignored local teaching raster is not present, the pipeline creates the deterministic two-band raster used for this exercise before reading it with Rasterio. No `.tif` file is committed.

## Inputs and outputs

Input provenance is listed in [data-notes.md](data-notes.md). The main inputs are the validated settlement GeoPackage, the facilities coordinate CSV, the joined settlement attributes CSV, and the local ignored teaching raster.

The required outputs are in [week-14/outputs](week-14/outputs):

- `port_harcourt_indicators.gpkg` — indicator GeoPackage;
- `port_harcourt_indicators.csv` — one row per settlement;
- `port_harcourt_indicators.png` — mean-NDVI map with legend;
- `pipeline.log` — progress and validation record.

## Findings from the current run

- 130 settlement polygons were processed and all 130 matched one attribute-table row by `block_id`.
- Settlement area ranged from 0.00 to 25.77 hectares, with a total of 352.04 hectares.
- Nearest mapped-facility distance ranged from 0.00 to 5,013.49 metres; the mean was 2,128.12 metres.
- 62 of 130 polygons were within 2,000 metres of a mapped facility.
- Mean NDVI ranged from 0.3902 to 0.4003 among valid polygon summaries, with an overall mean of 0.3938.
- 126 polygons had a valid raster summary. Four polygons had no valid raster cells and were retained with missing NDVI values; the pipeline logged a warning rather than silently replacing them.
- The joined table classified 17 blocks as large, 68 as medium, and 45 as small using the building-count thresholds documented in the input table preparation.

These results describe the mapped teaching inputs and should not be interpreted as a complete inventory of formal facilities or as a real satellite-based vegetation assessment.

## Limitations

The three facility points are mapped project points, not a verified complete municipal facility inventory. OpenStreetMap and other mapped feature coverage can be incomplete. The raster is a small deterministic teaching scene created locally when absent, so its NDVI values demonstrate the workflow but are not evidence of actual vegetation conditions. Four polygons do not overlap valid raster cells in this run. Building density can become very large for very small polygons, and the population table from Week 10 is not used because its ward names do not correspond to settlement block IDs.

## Weekly work

- [Week 10 — GeoPandas layers as tables](week-10/README.md)
- [Week 11 — CRS and spatial operations](week-11/README.md)
- [Week 12 — Rasterio and NDVI](week-12/README.md)
- [Week 13 — Batch processing and logging](week-13/README.md)
- [Week 14 — One-command indicator pipeline](week-14/README.md)
