# PROJECT_PLAN — Rockfall exposure in Scharnitz–Gießenbach

## Purpose and agreed scope

Build a learning-focused GIS portfolio project answering:

**Where are buildings, roads, walking and cycling paths, and residents exposed to mapped rockfall areas in the Scharnitz–Gießenbach settlement corridor?**

Use existing official rockfall polygons to measure four types of mapped exposure: buildings, road network, walking and cycling paths, and estimated residents. Show each type separately and combine their study-wide shares into a weighted score. Create static maps and a MapLibre web map served from PMTiles.

Start with rockfall only. Later, the same exposure workflow may be adapted to avalanche or debris-flow datasets after checking their classifications and coverage.

Follow the applicable global and project `AGENTS.md` instructions. This file defines the project to build; the milestones describe the intended outcome. Guide me through the remaining work according to my learning preferences.

## Study area

The study area is the intersection of this WGS84 bounding box with the official Scharnitz municipal boundary:

| Boundary | Coordinate |
|---|---:|
| West | 11.225° E |
| East | 11.280° E |
| South | 47.360° N |
| North | 47.405° N |

The resulting corridor is approximately 15 km². The exact boundary is saved as a reusable project input.

Use **100 m reporting cells** aligned with the JRC–ESTAT population raster's CRS and grid origin.

The course recommends approximately 200–2,000 styleable choropleth polygons. This refers to reporting areas, not to the number of hazard polygons or exposed assets. Do not change the boundary or cell size solely to increase exposure counts.

### Completed input check

The notebook checks the saved WLV polygons, Statistik Austria boundary, JRC–ESTAT population raster, and Overture buildings and routes. It validates coverage, geometry, CRS, and mapped overlaps before calculating exposure.

## Data sources

| Dataset | Source used | Role |
|---|---|---|
| Rockfall polygons | WLV OGC API; saved as `data/raw/wlv_rockfall_bbox.geojson` | Mapped rockfall footprint |
| Municipal boundary | Statistik Austria; saved as `data/raw/STATISTIK_AUSTRIA_GEM_20260101.shp` | Scharnitz study-area boundary |
| Buildings and routes | Overture Maps; saved as separate building and road extracts | Assets measured against the rockfall footprint |
| Population | JRC–ESTAT Census Population Grid 2021 | Estimated residents in 100 m cells |
| Terrain | Land Tirol digital terrain model | Hillshade map context; excluded from the exposure calculation |

For each input, record the download date, source/version, licence, CRS, geometry or raster type, relevant fields and missing values. Inspect actual field names before writing queries.

Specific checks:

- Check that the saved WLV polygons represent rockfall, and retain their original attributes. Do not interpret polygon overlap as rockfall probability or severity.
- Use Overture building footprints rather than building parts. Keep stable IDs and deduplicate records.
- Check Overture route classes and tunnel flags. Analyse the road network and walking/cycling paths as separate groups; remove tunnel portions before clipping and keep bridges.
- Population represents **2021 residential estimates**, not current occupancy or daytime visitors. Its 100 m values were modelled from coarser census counts using residential building information.

## Analysis method

### Geometry, grid and coordinate systems

Keep raw inputs unchanged. Use bounding-box intersection filters for extraction, followed by the exact study boundary.

Check CRS units before measuring. Use EPSG:31287 for local vector lengths and areas. Use EPSG:3035 for the population raster and reporting grid so the 100 m cells retain the raster's alignment. Record transformations between them. Export web-map vectors in EPSG:4326.

Validate geometries and unique IDs. Dissolve the selected rockfall polygons into a combined footprint for exposure calculations, while retaining the individual source polygons for display. This prevents overlapping hazard polygons from counting an asset twice.

Terrain provides hillshade map context; it does not enter the exposure score. Local slope beneath an asset does not determine whether rockfall can reach it.

### Four study-wide exposure shares

For each reporting cell, calculate what percentage of the study area's mapped exposure for each asset type falls in that cell.

| Share | Calculation |
|---|---|
| Buildings | 100 × exposed buildings in cell / exposed buildings in study area |
| Road network | 100 × exposed road length in cell / exposed road length in study area |
| Residents | 100 × estimated exposed residents in cell / estimated exposed residents in study area |
| Walking and cycling paths | 100 × exposed path length in cell / exposed path length in study area |

Keep the raw total and exposed amounts for each cell. Each asset's shares sum to 100% across the study area.

**Buildings:** select footprints overlapping the study area and assign each building to one reporting cell using a representative point inside its study-area portion. Count a building as exposed when its footprint has a positive-area overlap with the combined rockfall footprint. A boundary touch with zero overlap area does not count. Keep the overlap area and count each building once.

**Routes:** remove only tunnel-flagged portions from each full original Overture line before clipping; keep bridge portions. Exclude unknown classes. Group primary, secondary, tertiary, residential, unclassified, service, and track as the road network; group path, footway, steps, and cycleway as walking and cycling paths. Clip the retained lines to the study area and reporting cells, then measure their length inside the combined rockfall footprint.

**Population:** estimate residents in the study area and mapped rockfall footprint by multiplying each 100 m raster cell's count by the fraction of its area inside each boundary. Use the same area-based method for reporting cells, and check that their sums match the whole-area estimates. This assumes residents are evenly distributed within each raster cell. Treat NoData separately from zero residents, keep fractional estimates during calculation, and round only for presentation.

### Composite exposure score

The final score combines each cell's four study-wide exposure shares:

`weighted_exposure_score = 0.30 × building_share_pct + 0.30 × road_network_share_pct + 0.30 × population_share_pct + 0.10 × walking_cycling_paths_share_pct`

The weights give buildings, roads, and estimated residents priority while retaining walking and cycling paths. They are project choices, not measured differences in danger or damage. Buildings and residents are partly related.

A cell receives zero for an asset type when none of that type's mapped exposure falls in the cell. Missing source data must be identified, not treated as zero. Since each asset's shares sum to 100% across the study area, the weighted scores also sum to 100%.

The score shows where mapped exposure is concentrated. It does not measure rockfall probability or expected damage. Keep the four individual shares and raw exposed amounts so readers can see what makes up each cell's score.

An equal-weight score was calculated as a comparison. Changing the weights altered the ranking of the highest-scoring cells; the 30/30/30/10 score is the chosen result.

## Workflow and milestones

Use DuckDB to extract Overture data, then Python with GeoPandas and Rasterio to calculate exposure and create figures. Tippecanoe and MapLibre are planned for the web map.

Reuse the project's existing Python environment where suitable. Record dependencies in one appropriate environment file.

### 1. Confirm feasibility and inputs

Inspect the repository and environment. Save source subsets and inspect the study boundary, rockfall polygons, buildings, routes, and population. Check dates, categories, coverage, CRS, geometries, and missing values. Visually review mapped overlaps.

**Outcome:** a documented boundary and inputs, previews, and checks supporting the four asset measures. Record the grid alignment and missing-value policy.

### 2. Prepare reproducible data

Save source snapshots, extract the exact area, check IDs and geometries, and prepare the reporting grid. Record source versions, filters, and transformations. Obtain a terrain subset for map context before creating the final maps.

**Outcome:** reusable inputs and prepared layers, with raw data preserved.

### 3. Calculate exposure

Calculate vector and population exposure in the notebook. Combine results by a stable `grid_id`. Keep a single authoritative result table.

**Outcome:** per-cell raw total and exposed amounts, four study-wide shares, and the chosen weighted score. Export the authoritative result to GeoParquet and CSV.

### 4. Validate and interpret

Check that exposed counts, lengths, and population never exceed their totals; shares and scores must lie within 0–100. Compare grid sums with independently calculated whole-area totals. Review boundary overlaps, population allocation, concentrated path exposure, and weight sensitivity.

**Outcome:** supported findings with documented assumptions and limitations.

### 5. Create maps

Produce a static figure and a MapLibre map using GeoJSON → Tippecanoe → PMTiles.

Include controls for viewing each of the four asset shares and the final weighted score when all four are selected, plus a toggleable rockfall layer, clear legends, and source attribution. For any selection of two or three asset types, calculate the sum of their study-wide exposure shares multiplied by their chosen weights, then divide by the sum of those selected weights. Selecting one type shows its share; selecting all four reproduces the 30/30/30/10 score; selecting none hides the grid. Popups should show raw exposed amounts, the four shares, and the displayed score. Label zero values as no mapped overlap rather than as proof of safety.

Use suitable zoom levels and check numeric properties and source-layer names. Keep terrain raster handling separate from vector tiling.

For the web hillshade, export the QGIS hillshade derived from the 50 cm DTM as XYZ PNG tiles at zoom levels 12–17 into `web/hillshade_tiles/` with the TMS option off. Then run `web/build_web_hillshade.py` using the project `.venv` to save the tiles as browser-compatible grayscale PNGs while retaining transparency. MapLibre loads these PNG tiles as a raster source below the exposure layers. Set the raster source bounds to the study bounding box to avoid requests outside the available coverage. The terrain resolution affects map detail only; it does not change the 100 m reporting grid or exposure calculations.

**Implemented map and controls — November 2026:**

- `web/build_web_tiles.py` packages five vector layers into `web/rockfall_exposure.pmtiles`: exposure grid, rockfall polygons, study boundary, buildings, and classified routes. Vector tiles cover zoom levels 12–15 and are reused at higher zoom levels.
- Overture building outlines, roads, and dashed walking/cycling paths are displayed from zoom 12. They remain visible for context when the scoring selection changes.
- Rockfall areas use transparent red diagonal hatching and a dark red outline. One checkbox toggles both layers, with a matching hatch symbol beside its label.
- A separate checkbox toggles the basemap.at grayscale basemap. Hillshade opacity is 0.4 with the basemap visible and 1 with it hidden.
- Zero-score cells have transparent fills and remain clickable. Selecting no assets hides the exposure grid and its legend.
- A reusable popup shows cell row and column, raw exposed amounts, individual shares, and the relevant scores. Changing the scoring selection closes the popup to prevent outdated scores remaining visible.
- Navigation buttons, a metric scale, and a “Show whole study area” button support navigation. The overview button restores the bounding box, north orientation, and flat view without changing the asset selection.

The asset-selection and popup behaviour was checked in the browser: zero-value transparency, closing popups when selections change, updated selected scores, and hiding the grid and legend when no assets are selected.

For local preview, activate the existing project `.venv`, change into `web/`, and run `python -m RangeHTTPServer 8080 --bind 127.0.0.1`. Open `http://127.0.0.1:8080/`. This server supports HTTP byte-range requests for PMTiles. Recording the server dependency and completing the README and deployment checks remain part of milestone 6.

### 6. Document and publish

**README writing — complete.** The README covers the question, data, methods, results, limitations and reproduction steps, and includes the static figure and the author's reflections. A header screenshot of the final interactive map is optional polish; add the live-map link after deployment.

Prepare the static web map for GitHub Pages or equivalent hosting; verify PMTiles delivery and attribution before deployment.

## Main outputs

- Saved study boundary and reporting grid.
- Saved source subsets and prepared layers; a terrain raster for map context.
- `analysis.ipynb` and the Overture extraction scripts, with SQL kept in those scripts.
- A scored grid containing `grid_id`, raw total and exposed amounts, the four study-wide shares, `weighted_exposure_score`, and geometry; retain `exposure_score` for the equal-weight comparison.
- Static figures in `images/`.
- MapLibre HTML and PMTiles under `web/`.
- README, dependency record and source/version notes.

Keep large raw downloads, caches, and credentials out of Git. Completion means the analysis is repeatable, all four asset measures and the weighted score are checked, the maps communicate their meaning clearly, and the documented findings can be reproduced from the saved inputs.

