# Licence

**City and terrain 3D models (`models/`) and pipeline code (`pipeline/`):** dedicated to the public domain under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Copy, change, sell or use them for anything; no credit needed.
They come only from public-domain sources: USGS 3DEP lidar and USDA NAIP aerial photography.

**Viewer (`viewer/`):** also includes material that keeps its own terms.

| File | Source | Terms |
|---|---|---|
| `lm/*.json` (34 landmarks) | Models made with AI for this project; textures drawn by code, no photos | CC0 1.0, see the note below |
| `lm/*.jpg`, `wide.jpg` | Copernicus Sentinel-2 | Commercial use allowed; keep the notice "Contains modified Copernicus Sentinel data 2025-2026" |
| `city/*.jpg`, `mid.jpg`, `mid2.jpg`, `near.jpg` | USDA NAIP via USGS | Public domain |
| `land/*.jpg` (country maps) | ESA WorldCover Sentinel-2 composite 2021, sea from NASA Blue Marble | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): selling is fine, but keep the credit "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium" |
| `land/*.bin` (country heights) | Terrarium terrain tiles (Mapzen/Tilezen) and Copernicus DEM GLO-90 | Free to reuse and sell with the height credits below |
| `globe.jpg` | NASA Blue Marble | Free to reuse; NASA asks for credit and no implied endorsement |
| `spot/*.bin`, `spot/*.jpg` (3D towns) | Building outlines and streets: Overture Maps 2026-12 with data from OpenStreetMap, Microsoft, Google and Esri; measured heights in Peru, Mexico, Cuba and the Bahamas: Google Open Buildings 2.5D Temporal; trees: Meta and WRI Global Canopy Height Map; ground: Copernicus DEM and ESA WorldCover Sentinel-2 | Outlines and streets: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), credit "© OpenStreetMap contributors, Overture Maps Foundation"; selling is fine, but a changed version of the outline data must stay under ODbL. Heights and trees: CC BY 4.0, keep the credit |
| `night.jpg` | NASA "Earth's City Lights" (C. Mayhew and R. Simmon, NASA/GSFC; DMSP data from NOAA/NGDC) | Free to reuse; NASA asks for credit |
| `truck.json`, `mixer.json`, `bus.json`, `school.json`, `car.json`, `light.json`, `stop.json` | Models by the project owner, detail added by code | CC0 1.0 |
| `roads.json`, `signs.json` | DataSF street lines, signals, stop signs and speed limits (PDDL) | Public domain |
| `places.json` | Natural Earth | Public domain |
| `three.module.min.js`, `GLTFLoader.js`, `BufferGeometryUtils.js` | three.js | MIT; keep its notice |

`city/*.jpg` and `lm/*-1.jpg` were upscaled 4x with Real-ESRGAN (model BSD-3).

Landmark note: CC0 covers these 3D models, not rights that others may hold in the real structures or their names. Some modern ones (for example the Atomium, Burj Khalifa, Petronas Towers, Space Needle, Empire State Building, Sydney Opera House) have trademarks or design rights in some countries. Check before using a name or likeness as a brand or on merchandise.

Live weather is not stored here: `weather.js` reads the NOAA GFS forecast (U.S. public domain) from NOAA's open data bucket while the page is open.

Height credits for the country maps: ArcticDEM terrain data, DEM(s) created from DigitalGlobe, Inc., imagery and funded under National Science Foundation awards 1043681, 1559691 and 1542736; Canada terrain data contains information licensed under the Open Government Licence - Canada; Mexico terrain data source: INEGI, Continental relief, 2016; global ETOPO1 terrain data, U.S. National Oceanic and Atmospheric Administration; United States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Copernicus DEM: © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Do not add Google Earth/Maps, Bing or similar imagery: their terms do not allow redistribution.
