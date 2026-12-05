# Waste Collection Accessibility in Port Harcourt

This repository contains a place-based GIS study of access to **mapped waste-related points** in Port Harcourt Local Government Area, Rivers State, Nigeria. The proposed analysis combines GRID3 administrative and settlement data with OpenStreetMap roads and waste-related amenities.

Read the complete project brief here: [project-brief.md](project-brief.md).

Read the Week 2 dataset description here: [data-note.md](data-note.md).

Read the Week 3 preparation and quality-check note here: [week3-data-preparation.md](week3-data-preparation.md).

## Completed QGIS-style extraction

The extraction follows the QuickOSM workflow described in the brief. The same Overpass query logic can be run from QGIS QuickOSM using the following keys and values:

- `highway=` for road ways;
- `amenity=waste_disposal`;
- `amenity=recycling`;
- `amenity=waste_transfer_station`.

The GRID3 LGA boundary and settlement extent data were downloaded from their official ArcGIS feature services, and the settlement extract was clipped locally to the exact `Port-Harcourt` LGA boundary.

## Extraction results

The extraction was run on **8 September 2026** using the Port Harcourt bounding box and then clipped to the Port-Harcourt LGA boundary.

| Layer | Result |
|---|---:|
| Port-Harcourt LGA boundary | 1 feature |
| GRID3 settlement blocks after clipping | 130 features |
| OpenStreetMap road features in the wider extraction area | 47,609 ways |
| OpenStreetMap road features in the packaged LGA layer | 4,994 ways |
| OSM waste-related features in the extraction area | 1 feature |
| OSM waste-related features inside Port-Harcourt LGA | 0 features |
| Nearest-waste distance layer | Not created because there were no in-LGA points |

The one waste-related feature found in the wider extraction area was an OSM `amenity=recycling` way named **Recycline Plant**, tagged as a recycling centre. It was outside the exact Port-Harcourt LGA boundary, so it was not used as a nearest facility for the LGA analysis.

### Interpretation and limitation

There are currently **no mapped OSM waste-disposal, recycling, or waste-transfer points inside the extracted Port-Harcourt LGA boundary**. Therefore, it would be misleading to calculate or map distance to the nearest waste point from these data alone. This is a limitation of current OSM coverage, not evidence that Port Harcourt has no waste facilities.

The project should now either obtain a verified municipal or environmental-agency waste-facility dataset, or narrow the question to the wider Port Harcourt extraction area and clearly label the result as distance to the nearest **mapped** OSM waste-related point.

## GeoPackage output

The extracted and clipped layers are packaged in [port_harcourt_waste_accessibility.gpkg](port_harcourt_waste_accessibility.gpkg):

- `lga_boundary` — GRID3 Port-Harcourt LGA boundary;
- `settlements` — GRID3 settlement blocks clipped to the LGA;
- `roads_osm` — OpenStreetMap road ways clipped to the LGA;
- `waste_points_osm` — OSM waste-related points after clipping; empty in this run.

The feature counts, fields, geometry types, source links, and data-quality observations are documented in the [Week 2 data note](data-note.md). The packaged road layer contains 4,994 features after clipping; 47,609 was the count before clipping in the wider extraction area.

The Week 3 analysis-ready output is [port_harcourt_waste_accessibility_analysis_ready.gpkg](port_harcourt_waste_accessibility_analysis_ready.gpkg). All four layers use **EPSG:32632 (WGS 84 / UTM zone 32N)**, and the settlement and road layers were clipped to the Port-Harcourt LGA boundary. The full five-check quality review is documented in [week3-data-preparation.md](week3-data-preparation.md).

## Week 4 analysis

The Week 4 spatial operation created a 100-metre buffer around each of the 4,994 mapped road features. The result is [week4_roads_100m_buffer.gpkg](week4_roads_100m_buffer.gpkg), and the map is [week4_100m_road_access_buffer.png](week4_100m_road_access_buffer.png). The operation, expectations, four checks, findings, and remaining data needs are documented in [month-1-summary.md](month-1-summary.md).

A nearest-distance layer was intentionally not generated because the in-LGA waste layer is empty.

## Planned next step

i would need to Obtain a verified waste-facility dataset from the relevant Rivers State or Port Harcourt environmental authority, document its source and date, add it to the GeoPackage, and then calculate settlement-to-nearest-facility distances in a projected CRS. If no authoritative dataset is available, retain the documented zero-point limitation rather than treating missing OSM features as missing facilities.

## Data sources

- [GRID3 NGA Operational LGA Boundaries](https://data.grid3.org/datasets/GRID3::grid3-nga-operational-lga-boundaries/about)
- [GRID3 NGA Settlement Extents v4.1](https://data.grid3.org/datasets/GRID3::grid3-nga-settlement-extents-v4-1/about)
- [OpenStreetMap](https://www.openstreetmap.org/)
- [QuickOSM documentation](https://docs.3liz.org/QuickOSM/)
- [OSM `amenity=waste_disposal` tagging](https://wiki.openstreetmap.org/wiki/Tag:amenity%3Dwaste_disposal)
- [OSM `amenity=recycling` tagging](https://wiki.openstreetmap.org/wiki/Tag:amenity%3Drecycling)
- [Overpass API](https://overpass-api.de/)

## Important data note

OpenStreetMap coverage is community-maintained and may be incomplete. This project reports distance from **mapped waste-related points**, not distance from every formal waste facility.





## Month 2: preparation of environment, and early python

## -week 5: I setup python, Vs code and the terminal. hello.py runs
Week 5: `hello.py` runs successfully, with the setup shown in [screenshots/week5.png](screenshots/week5.png).



## -week 6 set up the project with uv and added pandas. 
Week 6: `pyproject.toml`, `uv.lock`, and `check.py` set up the project and print the pandas version, with the setup shown in [screenshots/week6.png](screenshots/week6.png).

## -week 7 analysed Ibadan wards with analyse.py
Uploaded `wards.csv`, `analyse.py`, and [screenshots/week7.png](screenshots/week7.png). The program classifies each ward as `large` or `small` using a 10 km² threshold.

## -week 8 inspected Port Harcourt settlement data
Week 8: `inspect_data.py` summarises `block_area_sqm` and `building_count` in `port_harcourt_settlements.csv`, with the full run shown in [screenshots/week8.png](screenshots/week8.png).

## -week 9 consolidated the data summary
Week 9: `summary.py` refactors the CSV reading and summary logic into three functions and summarises `block_area_sqm` and `building_count` from my real Port Harcourt settlement data. The full capstone run is shown in [screenshots/week9.png](screenshots/week9.png).

## Month 2 reflection

The idea that finally clicked for me this month was separating a task into small functions that each do one clear job, then combining them in a main workflow. I am still a little fuzzy about the details of Python environments and how `uv` manages packages behind the scenes. My capstone showed me that the Month 1 settlement dataset can be reused for meaningful summaries instead of being treated as a one-time GIS output. It also reminded me that the quality of any Python result depends on the quality, completeness, and meaning of the original GIS data.


## Month 3: geospatial Python and automation

- Week 10: GeoPandas. Loaded, checked, joined and mapped my Port Harcourt settlement layer in code. See the [Week 10 README](month-03/week-10/README.md).
- Week 11: CRS and spatial operations. Reprojected to EPSG:32632 and measured settlement area, nearest-road distance, and 2 km facility reach. See the [Week 11 README](month-03/week-11/README.md).
- Week 12: Rasters. Computed NDVI for Port Harcourt and summarised it per settlement polygon. See the [Week 12 README](month-03/week-12/README.md).
- Week 13: Batch processing. `my_batch.py` processes Port Harcourt settlement and facility coordinate CSVs for every file in a folder and logs each run, including a deliberate missing-coordinate failure. See the [Week 13 README](month-03/week-13/README.md).
- Week 14: Pipeline. One command builds area, building density, nearest-facility distance, facility reach, and mean NDVI indicators for Port Harcourt settlement blocks. See the [Month 3 overview](month-03/README.md).

### Month 3 reflection

The idea that finally clicked for me this month was breaking a full GIS question into small functions and then connecting those functions in one reproducible pipeline. I am still improving my confidence with raster alignment and understanding exactly why some polygons have no valid raster cells. My pipeline shows that 62 of 130 mapped settlement blocks are within two kilometres of the three mapped facilities, while four blocks need a raster-coverage warning before their NDVI can be interpreted. It also showed me that automation makes both useful results and data limitations visible in the same run.
