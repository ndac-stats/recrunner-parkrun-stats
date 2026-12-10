# Future Work

## To do
* clean up milestones
    * correct location of import of files, functions, etc
    * better interfaces e.g. date format
    * fix export of milestone date from python and escaped backslashes
    * remove dropdown for type of milestone (only support runs)
    * decide whether date should be in milestone interface
* improve HTTP error handling
* GitHub Actions for site deployment
* website interface
    * display of monthly report for newsletter
    * display of stats
    * UI for adding/removing active members
* parkrun regions (country, state)
* yellow top tracking
* transfer of existing stats

## Boundaries
```python
import geopandas as gpd

# 1. Read the shapefile (ensure .shx and .dbf files are in the same folder)
gdf = gpd.read_file("input.shp")

# 2. Reproject to WGS 84 (lat/lon) if a CRS is defined
if gdf.crs is not None:
    gdf = gdf.to_crs(epsg=4326)

# 3. Export to GeoJSON
gdf.to_file("output.geojson", driver="GeoJSON")
```

## Improve HTTP Error Handling
```python
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def create_session() -> requests.Session:
    session = requests.Session()
    session.headers.update(HEADERS)

    retry_strategy = Retry(
        total=3,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True,
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)

    session.mount("https://", adapter)
    session.mount("http://", adapter)

    return session

session = create_session()
```