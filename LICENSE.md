# Licence

**3D models (`models/`, on the branch `models`) and pipeline code (`pipeline/`):** dedicated to the public domain under
[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Copy, change, sell or use them for anything; no credit needed.
The city models come only from public-domain sources: USGS 3DEP lidar and USDA NAIP aerial photography.

**Viewer (`viewer/`):** also includes material that keeps its own terms.

| File | Source | Terms |
|---|---|---|
| `lm/*.json` (33 landmarks, all but the Brandenburg Gate) | Models made with AI for this project; textures drawn by code, no photos | CC0 1.0, see the note below |
| `lm/*.jpg`, `wide.jpg` | Copernicus Sentinel-2 | Commercial use allowed; keep the notice "Contains modified Copernicus Sentinel data 2025-2026" |
| `city/*.jpg`, `mid.jpg`, `mid2.jpg`, `near.jpg` | USDA NAIP via USGS | Public domain |
| `land/*.jpg` (country maps) | ESA WorldCover Sentinel-2 composite 2021, sea and Antarctica from NASA Blue Marble | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): selling is fine, but keep the credit "© ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium" |
| `land/*.bin` (country heights) | Terrarium terrain tiles (Mapzen/Tilezen) and Copernicus DEM GLO-90 | Free to reuse and sell with the height credits below |
| `globe.jpg` | NASA Blue Marble | Free to reuse; NASA asks for credit and no implied endorsement |
| `spot/*.bin`, `spot/*.jpg` (3D towns) | Building outlines and streets: Overture Maps 2026-12 with data from OpenStreetMap, Microsoft, Google and Esri; measured heights in Peru, Mexico, Cuba, the Bahamas and the other towns whose `src` in `towns.json` says so: Google Open Buildings 2.5D Temporal; heights and trees in Squamish: Natural Resources Canada HRDEM lidar; heights and trees in Kitty Hawk and Key West: NOAA lidar 2020 and 2019 (public domain), with USDA NAIP photos (public domain); other trees: Meta and WRI Global Canopy Height Map; ground: Copernicus DEM and ESA WorldCover Sentinel-2 | Outlines and streets: [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/), credit "© OpenStreetMap contributors, Overture Maps Foundation"; selling is fine, but a changed version of the outline data must stay under ODbL. Google heights and Meta trees: CC BY 4.0, keep the credit. Squamish: contains information licensed under the [Open Government Licence - Canada](https://open.canada.ca/en/open-government-licence-canada) |
| `ph/*.glb` (real buildings from photos: Westmount City Hall, Clock Tower, Montreal City Hall, Saint Joseph's Oratory) | [Heritage3DMtl](https://zenodo.org/records/13370335) by Rucha Shende: drone photos and shapes. Changed: painted from the photos, made smaller, cut out and placed on the map | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `lm/brandenburg.json` (Brandenburg Gate) | Shape and horses: own work (`pipeline/brandenburg.py`, `pipeline/quadriga.py`). Stone and carvings cut from [Brandenburger Tor-Berlin.jpg](https://commons.wikimedia.org/wiki/File:Brandenburger_Tor-Berlin.jpg) by Tobi 87, straightened and brightened | Photo: [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) |
| `spot/france.*` (Paris) | Buildings and bridge outlines: IGN BD TOPO; roof heights, ground, trees and bridge decks: IGN LiDAR HD; photo: IGN BD ORTHO 2021, with 2018 for the south-east end of the Champ de Mars and drawn paving under the tower; streets and river outline: Overture Maps 2026-12 (OpenStreetMap) | IGN data: Licence Ouverte / Open Licence 2.0 (Etalab), credit "IGN"; streets and river: ODbL |
| `spot/france_t.json` (Paris traffic) | Ville de Paris, *Comptage routier - Données trafic issues des capteurs permanents*, averages for 1 November to 21 December 2026 | Open Database License (ODbL): credit Ville de Paris, and share changes to the data under the same licence |
| `spot/france_g.png`, street markings | Road shapes and widths: IGN BD TOPO; lawns, paths and zebra crossings: OpenStreetMap through Overture Maps | Licence Ouverte 2.0; ODbL |
| Live places (streamed, not stored here) | Buildings, streets, water, land use: Overture Maps, newest release, with OpenStreetMap, Microsoft, Google and others; ground: Terrarium tiles; photo: Copernicus Sentinel-2 L2A, USGS NAIP, or IGN BD ORTHO, as the credit line says; treetops in France: IGN LiDAR HD | Buildings, streets, water, land use: ODbL, credit "© OpenStreetMap contributors, Overture Maps Foundation"; NAIP: public domain; IGN: Licence Ouverte 2.0; Sentinel: free with the notice "Contains modified Copernicus Sentinel data" |
| Measured buildings in live places (streamed, not stored here) | Netherlands: 3DBAG by tudelft3d and 3DGI; Switzerland: swissBUILDINGS3D, © swisstopo (Federal Office of Topography); Japan: 3D city models of Project PLATEAU, Ministry of Land, Infrastructure, Transport and Tourism (MLIT) and its cities, changed: placed on the map's own ground, with drawn windows and colours | CC BY 4.0; swisstopo free geodata terms (name the source); CC BY 4.0 |
| `addr/*.json` (street addresses) | San Francisco: City of San Francisco (PDDL); Sitka and Kitty Hawk: US National Address Database; Key West: Monroe County, Florida; all through Overture Maps 2026-12 | Public domain |
| `police.json`, `van.json`, `ambulance.json`, `fire.json`, `tow.json`, `pickup.json`, `moto.json`, `walker.json`, `boat.json`, `ships.json` | Built by code for this project, after simple models from the project owner | CC0 1.0 |
| `own.js`, `stadium.js`, `planes.js`, `air.js` (Las Vegas hotels, fountains, stadiums, runways, planes and more) | Drawn by code for this project, on outlines and positions from Overture Maps and OpenStreetMap; no logos or airline names | CC0 1.0 for the models; positions: ODbL |
| `gse.json` (airport service vehicles) | Vehicles from the project owner's own airport set, packed smaller | CC0 1.0 |
| `night.jpg` | NASA "Earth's City Lights" (C. Mayhew and R. Simmon, NASA/GSFC; DMSP data from NOAA/NGDC) | Free to reuse; NASA asks for credit |
| `truck.json`, `mixer.json`, `bus.json`, `school.json`, `car.json`, `light.json`, `stop.json` | Models by the project owner, detail added by code | CC0 1.0 |
| `roads.json`, `signs.json` | DataSF street lines, signals, stop signs and speed limits (PDDL) | Public domain |
| `places.json` | Natural Earth | Public domain |
| `flags.webp`, `flags.json` | flag-icons 7.9 by Panayiotis Lipiridis | MIT |
| `orbit.js` | satellite.js 6.0.2, (c) 2013 Shashwat Kandadai, UCSC Jack Baskin School of Engineering | MIT; keep its notice |
| `zones.json` | Time zone of each place in `places.json`, from timezone-boundary-builder (OpenStreetMap) via timezonefinder | ODbL: (c) OpenStreetMap contributors |
| `cars.js` typical day | Average shape of the Paris counters in `spot/france_t.json` | ODbL: credit Ville de Paris |
| `space.js`, `launch.js`, `flags.js`, `models.js`, `photos.js` | Models of satellites, rockets, tanks and guards drawn by code for this project | Same as the project's code |
| `depth.onnx` | Depth Anything V2 Small (Lihe Yang and others), ONNX export by Fabio Milentiansen Sim, made smaller here (8-bit and 16-bit weights) | Apache License 2.0, text in `viewer/APACHE-2.0.txt` |
| `faces.onnx` | Ultra-Light-Fast-Generic-Face-Detector-1MB, Copyright (c) 2019 linzai | MIT |
| `plates.onnx` | open-image-models, YOLOv9-t licence plate model, Copyright (c) 2024 ankandrew | MIT |
| Photos shared by visitors | Their senders | CC0; not stored in this repository |
| `fourviere.js` (basilica of Fourvière, Lyon) | Own work, drawn by code; outline and heights measured from IGN LiDAR HD | CC0 1.0; measurements: Licence Ouverte 2.0, credit "IGN" |
| `crupet.js` (Crupet Castle, Belgium) | Own work, drawn by code after a CC0 photo by DimiTalen (Wikimedia Commons); outline from OpenStreetMap | CC0 1.0; outline: ODbL 1.0 |
| `aegina.js` (church of Panagitsa, Aegina) | Own work, drawn by code after CC0 photos by Jebulon (Wikimedia Commons); outline from OpenStreetMap | CC0 1.0; outline: ODbL 1.0 |
| `hanok.js`, `hanok.json` (Yangdong and Hahoe, South Korea) | Own work, drawn by code after CC0 photos by Bernard Gagnon (Wikimedia Commons); house outlines and walls from OpenStreetMap, cut into wings by `pipeline/hanok.py`. Which roofs are straw is a guess | CC0 1.0; `hanok.json`: ODbL 1.0 |
| `inside.js`, `kit3d.js` (rooms to walk in) | Own work, drawn by code. The rooms are imagined, not the real ones | CC0 1.0 |
| `tx/stone.jpg`, `tx/thatch.jpg`, `tx/walls.jpg` | Cut from CC0 photos: Crupet Castle by DimiTalen, Hahoe Folk Village by Bernard Gagnon (Wikimedia Commons), brick building by Matthew Henry (StockSnap) | CC0 1.0 |
| `fronts.js`, `tx/fronts.webp`, `tx/glass.webp` (photo walls on the drawn buildings) | Office fronts and wall surfaces from ambientCG.com (Facade001, 006, 018 to 025, Bricks074, Plaster001, Concrete034, Planks021); house fronts straightened by `pipeline/fronts.py` from photos by Sargoth, Fentriss, Bodo Kubrak and Flo Sorg (Wikimedia Commons), dlovins99 (Flickr) and Matthew Henry (StockSnap); brick house by USDAgov (Flickr). They show what such walls look like, not the real front of each building | CC0 1.0; USDAgov photo: public domain |
| other pictures in `tx/` | Own work, drawn by code | CC0 1.0 |
| `peerjs.min.js` | PeerJS 1.5.4, Copyright (c) 2015 Michelle Bu and Eric Zhang | MIT; keep its notice |
| `three.module.min.js`, `GLTFLoader.js`, `BufferGeometryUtils.js` | three.js | MIT; keep its notice |

`city/*.jpg` and `lm/*-1.jpg` were upscaled 4x with Real-ESRGAN (model BSD-3).

Landmark note: CC0 covers these 3D models, not rights that others may hold in the real structures or their names. Some modern ones (for example the Las Vegas hotels and Sphere, stadiums, the Atomium, Burj Khalifa, Petronas Towers, Space Needle, Empire State Building, Sydney Opera House) have trademarks or design rights in some countries. Check before using a name or likeness as a brand or on merchandise.

Live weather and air quality are not stored here: `weather.js` reads the NOAA GFS and GEFS-Aerosols forecasts (U.S. public domain) from NOAA's open data buckets while the page is open.

Flights: the planes on the globe and on the runways are examples, not real flights. Live flights are an option that is off at first and needs the relay in `relay/`. Only when a visitor switches it on, the map asks the relay for aircraft near the place you look at (rounded to about 10 km), and it asks [adsb.lol](https://www.adsb.lol/). Data: adsb.lol, available under the Open Database License (ODbL) 1.0. No flight data is stored here.

Photo cities (`viewer/mesh3d.json`), read from the cities' own servers while you look, not stored here: [Helsinki](https://hri.fi/data/en/dataset/helsingin-3d-kaupunkimalli) 2017, City of Helsinki (CC BY 4.0); [Melbourne](https://data.melbourne.vic.gov.au/explore/dataset/city-of-melbourne-3d-textured-mesh-photomesh-2020/) 2020, City of Melbourne (CC BY 4.0); [Prague](https://geoportalpraha.cz/en/data-and-services/articles-and-projects/3D-model/3D-mesh) 2023, data base © IPR Praha (CC BY); Auckland 2023, Auckland Light Rail, made by RECON NZ (CC BY 4.0); Sunshine Coast 2019, Sunshine Coast Council and State of Queensland (CC BY 3.0 AU); [Nancy](https://www.arcgis.com/home/item.html?id=142744ef2ca246cb9f6ad271f8a267ee) 2024, Source: Métropole du Grand Nancy, data produced with the support of FEDER and DataGrandEst (Licence Ouverte Etalab 2.0), with 19 towns around it; [Geneva](https://opendata.swiss/en/dataset/photomaillage-3d-2019) 2019, SITG, State of Geneva (opendata.swiss terms: open use); Potsdam and the rest of Brandenburg, [© GeoBasis-DE/LGB](https://geobasis-bb.de/lgb/de/geodaten/luftbilder/), dl-de/by-2-0 (https://www.govdata.de/dl-de/by-2-0), colours changed; [Lyon](https://www.data.gouv.fr/datasets/6752312729bbdda4ba8f637f) 2023, Métropole de Lyon (Licence Ouverte 2.0; `viewer/lyon.json` is a shortened copy of its index); [Cergy-Pontoise](https://www.arcgis.com/home/item.html?id=bed5873394fd4629ab22963cd20aa9ae) 2019, Communauté d'agglomération de Cergy-Pontoise, made by ATGT (Licence Ouverte 2.0); [Old Dominion University](https://www.arcgis.com/home/item.html?id=5a5b014ff83842dfb7eb21f1c8bf4ff6), Norfolk, Virginia, 2024, ODU GeoSEA (CC BY 3.0). Colours are graded in the viewer in all of them. Shown with the cars, people, boats and street lamps of the drawn town standing on the photo ground; darkened at night. Helsinki Cathedral (`viewer/cathedral.js`) is an own 3D model measured from the Helsinki mesh, shown in place of its photo copy.

Grass and flower models (`viewer/plants/`): supplied by the project owner.

Read while the page is open, not stored here: road counters of Finland (Fintraffic / digitraffic.fi, CC BY 4.0) and Norway (Statens vegvesen, NLOD); satellite orbits from CelesTrak, asked at most every 2 hours as its usage policy wants; upcoming launches from Launch Library 2 by The Space Devs. If you run a busy site, read their terms first.

World search is not stored here either: when someone picks "Search the whole world", `search.js` sends the typed text to Photon (photon.komoot.io), a free search of OpenStreetMap. Results: © OpenStreetMap contributors, ODbL. For a busy site, run your own Photon server.

Height credits for the country maps: ArcticDEM terrain data, DEM(s) created from DigitalGlobe, Inc., imagery and funded under National Science Foundation awards 1043681, 1559691 and 1542736; Canada terrain data contains information licensed under the Open Government Licence - Canada; Mexico terrain data source: INEGI, Continental relief, 2016; global ETOPO1 terrain data, U.S. National Oceanic and Atmospheric Administration; United States 3DEP and global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. Copernicus DEM: © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

Do not add Google Earth/Maps, Bing or similar imagery: their terms do not allow redistribution.

`viewer/sharp.onnx` is Real-ESRGAN's realesr-general-x4v3 model (BSD 3-Clause, Copyright (c) 2021, Xintao Wang), converted to ONNX. `viewer/ort*` is ONNX Runtime Web (MIT, Copyright (c) Microsoft Corporation). `viewer/draco.*` is Google's Draco decoder (Apache License 2.0) and `viewer/meshopt.js` is meshoptimizer's decoder (MIT, Copyright (C) 2016-2022, by Arseny Kapoulkine), both as shipped with three.js. `viewer/plateau.json` lists where the PLATEAU city models are.
