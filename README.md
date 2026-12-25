# Rockfall exposure in Scharnitz–Gießenbach

This project maps where buildings, roads, walking/cycling paths, and estimated residents overlap official rockfall polygons in the Scharnitz–Gießenbach settlement corridor, Tyrol, Austria. Results are summarised in 100 m cells and explored in an interactive MapLibre map.

**Live map:** [Open GitHub Pages](https://nwillemsen99.github.io/scharnitz-rockfall-exposure/web/)

![Screenshot of the interactive rockfall exposure map](images/rockfall_exposure_hillshade.png)

## Why this project?

Mapping rockfall exposure using Python-based analysis and interactive web mapping came as a natural next step after my bachelor´s thesis on rockfall-runout assessments using mostly QGIS and RAMMS::ROCKFALL. I wanted to present the exposure results clearly, helping residents and local decision-makers identify locations that may warrant closer investigation. The composite score summarises where mapped exposure is concentrated across the study area.

The Scharnitz-Gießenbach Corridor was chosen due to the close proximity of man made infrastructure to steep alpine slopes. The WLV hazard-zone data confirms that mapped rockfall areas overlap parts of the settlements. 

## The question

Where are buildings, roads, walking/cycling paths, and residents exposed to mapped rockfall areas in the Scharnitz–Gießenbach settlement corridor?

The study area is the intersection of the Scharnitz municipal boundary with a bounding box spanning 11.225–11.280° E and 47.360–47.405° N, covering approximately 15 km².

## Findings

Intersecting the rockfall polygons with the Overture extract yields an overlap of 61 building footprints, approx. 2.76 km of roads and 0.50 km of walking/cycling paths. Based on the 2021 JRC population grid, an estimated 41 residents live within those areas. 

Mapped exposure is concentrated near steep alpine slopes. The 100 m grid cell around Sportplatzweg at the western end of Scharnitz (row 13, column 24) has the highest composite exposure score (10.90%). It contains 12 exposed buildings, which is nearly 20% of all exposed buildings in the study area.

The grid cell around the intersection of Gießenbach, Sportplatzweg and the B177 (row 14, column 21) contains approx. 242 m of exposed road network - the highest road exposure share of any cell, accounting for almost 9% of the study area´s exposed road length. This finding indicates that the location ranking changes based on which asset is currently examined.

## How to use the map

- Default view shows Scharnitz-Gießenbach area with the study area outlined in blue. User can return to this zoom level by "Show whole study area" in bottom left. 
- Basemap and Rockfall polygon layer are on by default but can be toggled in the upper left controls. Buildings, roads, walking/cycling paths marked in yellow intersect the mapped rockfall polygons.
- Enable "Show exposure cells" to colour the grid by each cell´s share of study-wide mapped exposure. The asset checkboxes on the left determine what the given colors represent.
- Click the map inside the study area to get a popup with the score summary for the given 100 m grid cell. The popup also reveals the share of the individual assets. 
- Expand "Study-area exposure totals" to see totals for exposed buildings, roads, paths and estimated residents.

## Data sources

| Dataset | Source | Download / Snapshot Date | Role | 
|---|---|---|---|
| Rockfall polygons | [WLV OGC API](https://gis.lfrz.gv.at/api/geodata/i000901/ogc/features/v1/collections/i000901:wlv_gzp_bhb/items?bbox=11.225,47.360,11.280,47.405&limit=100&f=application%2Fgeo%2Bjson) | 2026-10-28 | Official mapped rockfall footprint |
| Municipal boundary | [Statistik Austria 2026-01-01 SHP ZIP](https://www.statistik.gv.at/gs-open/GEODATA/ows?service=WFS&version=1.0.0&request=GetFeature&typeName=GEODATA:STATISTIK_AUSTRIA_GEM_20260101&outputFormat=SHAPE-ZIP&format_options=CHARSET:UTF-8) | Not recorded | Defines the study boundary with the bounding box |
| Buildings and routes | [Overture Maps](https://docs.overturemaps.org/getting-data/) | Release 2026-10-21.0 | Building footprints and classified road/path lines |
| Census Population Grid 2021 (rev0726)| [JRC–ESTAT](https://data.jrc.ec.europa.eu/dataset/98336641-fd1c-4992-8c7b-c470dd5eb81e) | 2026-10-23 | Modelled residential population in 100 m cells |
| 50 cm DTM hillshade | [Tiris Maps (Land Tirol)](https://tiris.maps.arcgis.com/apps/webappviewer/index.html?id=5849fe1df5994dc8a3c1e4675682d2fd) | 2026-11-11 | Terrain context for the web map; excluded from exposure calculations |
| Grayscale basemap | [basemap.at](https://basemap.at/) | N/A (online tile service)  | Optional background context | 

## Method

### Prepare the inputs

Extract buildings and road/path network from Overture Maps using DuckDB with a predefined bounding box. The bounding box is intersected with Scharnitz municipal boundary to define the final study area. The study area is divided into 100 m reporting cells that align with the population raster which enables all four exposure measures to be summarized together. Vector lengths and areas are measured in EPSG:31287 (measurements in m/m²). Web vectors are exported in EPSG:4326 (longitude/latitude).

### Measure mapped exposure

Rockfall polygons are unioned to avoid overlappings counting twice. A building counts as exposed as soon as a positive area overlap with the rockfall polygon is given. For the road network, the line length inside the rockfall footprint is calculated. Tunnel portions have been removed from the Overture road extract before clipping, while bridges are retained. Roads and walking/cycling paths have been divided into separate categories. Population overlap is estimated by multiplying the cell´s given population by its overlap fraction, assuming residents are evenly distributed within the cell.

### Calculate the score

Each asset share is calculated as:

```text
100 × exposed amount in the reporting cell / exposed amount in the whole study area
```

The composite combines these study-wide percentage shares:

```text
0.30 × buildings + 0.30 × roads + 0.30 × residents + 0.10 × walking/cycling paths
```

For selected subsets, the original weights are rescaled to sum up to 100% preserving their relative proportions.  Each asset's shares, and the full composite, sum to 100% across the study area. The percentages describe where mapped exposure is concentrated, rather than the percentage of an individual cell that is affected.

The weighting of 30/30/30/10 was chosen because the total exposed walking/cycling network length turned out relatively small compared to normal road network. With this weighting, buildings, roads and residents are given the same priority. I explicitly made the assumption that roads in the study area are generally higher frequented than walking/cycling paths also accounting for the lower weighting. Cells dominated by walking/cycling path exposure receive less emphasis this way.

### Build the map

The Jupyter notebook exports six GeoJSON and one JSON file, with the latter being a later addition to provide a summary panel in the legend "Study-area exposure totals". Tippecanoe packages the GeoJSONs as vector tiles in one PMTiles archive, which is then read by MapLibre in a browser. The hillshade is a separate export from QGIS as XYZ PNG tiles (zoom levels 12-17). 

## Checks and limitations

The Jupyter notebook analysis performs several validation checks, e.g. Input geometries, IDs, coordinate systems, zero / missing values. Results are summed across cells to check if they match the whole-study totals. Finally asset shares and composite scores were checked for missing values, valid ranges and sums of 100%. These checks establish consistency in calculations, they do not verify source-data accuracy.

It´s worth mentioning that the population allocation assumes residents are evenly distributed within each population cell. Also comparing the Overture building extract to the hillshade/basemap reveals positional differences; their cause and accuracy were not independently verified.

Finally, mapped exposure does not measure rockfall probability, infrastructure vulnerability nor expected damage. 

## Tools and project files

| Tool | Purpose |
|---|---|
| DuckDB | Overture extraction |
| GeoPandas, Rasterio, PyArrow | Spatial preparation, analysis, and data storage |
| Matplotlib | Static figures |
| QGIS, Pillow | Hillshade preparation |
| Tippecanoe | Converts GeoJSON layers into vector tiles |
| PMTiles | Stores vector tiles in one archive |
| MapLibre GL JS | Renders and styles the interactive webmap | 
| RangeHTTPServer | Local preview with HTTP byte-range support |

- [Analysis notebook](analysis.ipynb)
- [Building extraction](extract_overture_buildings.py) and [route extraction](extract_overture_roads.py)
- [Vector tile builder](web/build_web_tiles.py) and [hillshade preparation](web/build_web_hillshade.py)
- [Web map](web/index.html), [dependencies](requirements.txt), and [project plan](PROJECT_PLAN.md)

## Run the project

### Reproduce the analysis

Tested with Python 3.12.3. From the project root in Bash on Linux/WSL:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p data/raw
```

Place required inputs in `data/raw/` using the [source links](#data-sources) and filenames in the [notebook](analysis.ipynb). Run the Overture extraction scripts, then run the notebook with `.venv` selected as its kernel.

Use the supplied [study bounding box](data/raw/study_bbox.geojson); the notebook expects it in `data/raw/`.

```bash
python extract_overture_buildings.py
python extract_overture_roads.py
```

The notebook’s static terrain figures also require the 5 m DTM and the hillshade exported from QGIS.

### Build the web-map files

With Tippecanoe installed and the notebook exports available, run this from the project root:

```bash
python web/build_web_tiles.py
```

For the background, reuse the prepared hillshade tiles. If you have a fresh QGIS tile export in `web/hillshade_tiles/`, run `python web/build_web_hillshade.py` to prepare those PNGs for the browser.

### Preview the map locally

With the virtual environment active and the web-map files built, run this from the project root:

```bash
cd web
python -m RangeHTTPServer 8080 --bind 127.0.0.1
```

Open [the local map](http://127.0.0.1:8080). Press **Ctrl+C** to stop the server.


## What I learned

This is the capstone project for the GIS-accelerator course to apply my learnings in the modern GIS stack into a real-world example. Using Codex with a PROJECT_PLAN.md and AGENTS.md it strengthened my knowledge in tools from data extraction till webmap deployment. AI-assisted coding helped me focus on spatial assumptions and the research question while still being at the helm of the project. In this case, the AGENTS.md file deliberately slowed down Codex on my command to aid learning, exchanging about 700 messages while working through the PROJECT_PLAN.md and changing the process along the way. This is in strong contrast to my current projects, e.g. bachelor thesis, which was without AI assistance.  

Letting Codex handle the syntax gave me space to focus on spatial thoughts and some meaningful changes from the original plan:
 1. Switching from measuring the percentage of roads, paths and buildings exposed within each cell to measuring each cell’s share of the study-wide exposed total for each asset, changing what the score measures to **where is exposure concentrated?** Before, a cell could have a high percentage of exposed infrastructure but only little infrastructure to begin with.
 2. A weighting choice was made by me when the weight for walking / cycling paths was lowered to 10%. I assumed that roads in the study area are higher frequented than walking paths. I did not have data on traffic or path use: the analysis only showed that more road length than path length overlapped mapped rockfall area.
 3. Last but not least the most manual process in this project was creating my own hillshade tiles. The API request to TIRIS delivered a resolution too coarse for my webmap. Since higher resolutions were available via the download of individual "Blätter", I manually imported 30 rasters into QGIS to merge them into one mosaic and export as XYZ tiles with different zoom levels. This also involved experimenting with exporting different zoom levels to find a balance between file size and web map detail: The next zoom level needs roughly four times as many tiles as the previous level for the same area.
 
## What I would improve

The final webmap can flag places for closer investigation but is not yet suitable for risk assessment. When data on infrastructure vulnerability and rockfall probability / intensity would be available as input data, a more applicable risk assessment could be made.

The workflow in this project was deliberately slowed down to understand underlying processes. For future projects or when expanding this webmap, I would let Codex execute more autonomously, e.g. by building the entire index.html at once and not element by element, to focus myself on real-world implementation and applicability, e.g. by making results even easier to understand from looking at the map.

## Author

Niels Willemsen - [GitHub](https://github.com/nwillemsen99) | [Portfolio](https://sites.google.com/view/nielswillemsen/gis) | [LinkedIn](https://www.linkedin.com/in/niels-willemsen/)

## Licence and attribution

The project code is licensed under the [MIT License](LICENSE). This does not cover third-party datasets or map tiles. See [Data sources](#data-sources) for the datasets used in the analysis.

- Buildings and routes: © OpenStreetMap contributors, Overture Maps Foundation ([licensing and attribution](https://docs.overturemaps.org/attribution/)).
- Basemap: [basemap.at](https://basemap.at/) (CC BY 4.0).
- Rockfall polygons: Wildbach- und Lawinenverbauung (WLV / BMLUK).
- Municipal boundary: Statistik Austria.
- Population grid: European Commission, Joint Research Centre and Eurostat (JRC–ESTAT Census Population Grid 2021).
- Terrain data: Land Tirol (tiris); hillshade derived from the terrain data.