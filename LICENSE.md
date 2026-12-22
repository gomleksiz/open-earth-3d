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
| `globe.jpg` | NASA Blue Marble | Free to reuse; NASA asks for credit and no implied endorsement |
| `places.json` | Natural Earth | Public domain |
| `three.module.min.js`, `GLTFLoader.js`, `BufferGeometryUtils.js` | three.js | MIT; keep its notice |

`city/*.jpg` and `lm/*-1.jpg` were upscaled 4x with Real-ESRGAN (model BSD-3).

Landmark note: CC0 covers these 3D models, not rights that others may hold in the real structures or their names. Some modern ones (for example the Atomium, Burj Khalifa, Petronas Towers, Space Needle, Empire State Building, Sydney Opera House) have trademarks or design rights in some countries. Check before using a name or likeness as a brand or on merchandise.

Do not add Google Earth/Maps, Bing or similar imagery: their terms do not allow redistribution.
