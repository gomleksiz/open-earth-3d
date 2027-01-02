# Open Earth 3D

**Every mapped building on Earth, in 3D.** Zoom in on any country, press *See every building here in 3D*, or search an address, a city or coordinates. The viewer streams the buildings, streets, lakes and ground heights around that point from open map archives, and builds the next 2 km as you move on. Building outlines, streets and land use are mapped. Fronts, shops, most roof shapes, lamps, crossings and parked cars are drawn to suit the region. In France and the 48 joined US states a finer aerial photo follows the viewer. Zooming in from the globe stays under your pointer: newer Sentinel-2 photos load and are sharpened on the way down, then the buildings appear. This part is still beta.

A free 3D globe. So far: 75 detailed city tiles (central San Francisco, the Golden Gate, Alcatraz, Angel Island) with measured buildings and trees, moving traffic and street view; 34 landmarks around the world; 215 countries and places as 3D relief, with a 3D town of real buildings and trees in 211 of them; live weather and air quality from NOAA forecasts; search by address, place or coordinates; and a night side that follows the real sun.

Paris has a 2 x 2 km town around the Eiffel Tower, from the French mapping agency's open laser scan, building map and aerial photo: 4,376 buildings (98% with laser-measured heights), trees, the Seine and its bridges. Attic shapes, stone fronts, windows, balconies and bridge arches are drawn. One block by the river is blurred in the official photo, and stays that way here.

In Paris, streets, pavements, lawns and crossings are drawn sharp close up over the photo. *Layers > Traffic colours on the map* shows a typical week from the city's road counters (59 stretches of road), by hour, with the city's own levels; the moving cars there follow the counts. It is an average, not live, and the cars themselves are drawn. Streets without a counter get a few made-up cars and no colour.

Each of the nine places has one 3D town (2 x 2 km) with buildings, trees and street view: Squamish, Kitty Hawk, Sitka, Tizimín, Ollantaytambo, Shirakawa-go, Trinidad, Nassau and Key West. Outlines and trees are mapped from real data. Laser scans give roofs, heights and trees in Squamish, Kitty Hawk and Key West. In Cuba, Peru, Mexico and the Bahamas most heights are measured from satellites. In Sitka about a quarter are estimated, and in Shirakawa-go nearly all. Wall colours, windows, doors and small roof parts are drawn. Traffic, boats and people are drawn too, not live. `pipeline/towns/` builds them.

201 more countries and territories have a town made automatically from the same kind of data (`pipeline/world-towns/`), 2 x 2 km each. These are the ready-made ones, with tree and height measurements; live places cover the rest. Outlines, streets and trees are mapped. Heights are measured from satellites in 94 of them (Google Open Buildings); elsewhere they come from OpenStreetMap or are estimated from size. Roof shapes, colours and windows are drawn in a regional style. The ground is a 10 m satellite photo sharpened 4x with Real-ESRGAN, so it is still soft close up.

Live places (`viewer/live.js`) show every building in Overture Maps (OpenStreetMap, Microsoft, Google and others). Places nobody has mapped yet stay empty. Heights are mapped where the data has them, taken from the number of floors, or estimated from size. In mainland France IGN's laser map (LiDAR HD) gives the heights, to near the top of the roof, unless somebody mapped a height by hand; roofs, windows and colours are drawn in a regional style. In mainland France every tree stands where IGN's laser map (LiDAR HD) has a treetop, with its measured height and width, and wears the colours of the aerial photo; on phones, and in dense woods, only a part is drawn. Elsewhere trees are mapped, or placed on dark green spots in the photo and inside mapped woods. The photo is the clearest recent Sentinel-2 image (10 m), sharpened 4x in your browser with Real-ESRGAN; the added detail is a guess, the colours are kept. In France it is the IGN aerial photo and in the United States the USGS one, when their servers answer. In the Netherlands, Switzerland and 446 cities and wards of Japan, `viewer/real.js` swaps the drawn boxes nearest to you for official measured 3D models with their real roof shapes, up to a size limit so that it still loads; windows and wall colours are drawn.

Some places are built by hand instead of from plain blocks (`viewer/own.js`, `viewer/stadium.js`): the Las Vegas Strip with its hotels, Sphere, big wheel and dancing fountains, the Empire State Building, and about 25 famous stadiums. Every other mapped stadium gets stands, a facade and its field from its own outline. Their shapes follow maps, photos and published sizes, but details are simplified.

Helsinki, Melbourne, Prague, Auckland, the Sunshine Coast, Nancy, Geneva, Potsdam, Lyon, Cergy-Pontoise, most of the German state of Brandenburg and a campus in Norfolk (Virginia) are shown as whole cities made from aerial photos (`viewer/mesh3d.js`, a small loader for 3D Tiles and I3S scene layers; the list is `viewer/mesh3d.json`). They stream from the cities' own servers. Their colours are graded, moving cars, people, boats and lamps stand on the photo ground, and Helsinki Cathedral is a real 3D model inside the mesh (`viewer/cathedral.js`). In street view you walk on the photo ground.

The Great Pacific Garbage Patch (`viewer/gpgp.js`, *Layers > Great Pacific Garbage Patch*, off at first) is a haze on the globe about 1.6 million square kilometers big, with nets, floats, bottles and small plastic bits floating close to the sea. They are drawn closer together than in real life. Size and make-up: Lebreton and others 2018, *Scientific Reports*, https://doi.org/10.1038/s41598-018-22939-w.

The camera rises over buildings instead of going through them (`viewer/solid.js`), except where someone added a room. Close to the ground, grass and flowers grow on green ground (`viewer/plants.js`, models in `viewer/plants/`). Traffic lights, stop signs and give-way signs come from OpenStreetMap (`viewer/signs3d.js`), and the lights hang over the lanes. Cars drive from street to street (`viewer/drive.js`): they turn at crossings, queue, wait at red lights and stop at stop signs. Where a crossing of four streets has no mapped light or sign, a likely one is made up. The cars, their turns and the timing of the lights are made up too.

People (`viewer/walk.js`) keep to the pavements, go around corners and cross at the crossings. At traffic lights they wait for the walking person on the pedestrian light; elsewhere cars stop for them. Motorways and their ramps have no pavements. `viewer/highway.js` puts up overhead signs, route signs, speed limits and toll plazas: routes, exit numbers, destinations, speed limits and toll booths are read from OpenStreetMap (through Overture), the exact spot of each sign is worked out. A toll plaza gets one gate for every lane, and a booth between the lanes; every car stops, pays and waits for the gate. The roof and the booths are a model, not a copy of the real plaza. `viewer/rail.js` lays tracks where OpenStreetMap has railways, on bridges where they are mapped; tunnels and disused lines are left out. Trains stop at mapped platforms, and cars wait at level crossings. `viewer/worker.js` draws building workers entirely by code (no scan, no photo; free to use and sell like the rest of the code). They dig, walk and check a clipboard on construction sites that OpenStreetMap has mapped; the people are made up, and a mapped site may be finished by now. Which trains run, and when, is made up, and so are the people and the cars. Streets on bridges are still drawn flat on the ground. *Ride along* (`viewer/ride.js`) gives you a seat in a train or next to the driver of a car; the seats and drivers are made up. Switches: *Layers > Trains and tracks*, *Layers > Highway signs and toll plazas*.

*Layers > Real photo buildings* lists buildings made from hundreds of drone photos each (photogrammetry), standing in their real streets, and the Brandenburg Gate on Pariser Platz. The list is `viewer/photo3d.json`; `pipeline/photos/` paints a scanned shape from its photos (`one.sh`), `pipeline/brandenburg.py` builds the gate. The hand-built landmarks (`viewer/lm/`) also stand in the live streets, where the drawn building is left out: `hide` names the ground pieces of the model that are not needed there, `r` clears drawn buildings around it, and `"in":1` keeps it out of the list, so a search still opens the landmark by itself. The basilica of Fourvière in Lyon is drawn by code (`viewer/fourviere.js`) from its laser-measured outline and heights. Places with `js` in the list are drawn by a module of the same name (`mod` names another one): Crupet Castle, the church of Aegina, and the Korean villages Yangdong and Hahoe, where every mapped house is rebuilt (`vill`: the ground stays as it is). A place with `room` has a *Go inside* button that opens imagined rooms you can walk in (`viewer/inside.js`). Places with `walk` are ready-made drone models (makers in `LICENSE.md`): in street view people stand on the model's own ground, `at` is a good spot to start (metres east and north of the middle), and `one` means phones use the same file. `pipeline/photos/match.py` finds turn, size and spot of such a model from the building outlines, `lighter.py` makes it small and paints it again. `gr` is a small height grid for places on hills (`GR=8` for `glb.py`): the town's ground follows it, and no drawn streets or cars are put there.
- *Layers > Theme park rides and crowds* (`viewer/fun.js`): coasters, wheels and small rides move, and people stand, walk, lie on the beach and swim. `pipeline/rides.py DIR OUT` makes `viewer/rides.bin` from five Overpass answers saved in DIR: `track` (`roller_coaster=track`, geom), `station`, `wheel` and `wgeo` (`attraction=big_wheel`, the second with geom), `more` (`carousel`, `drop_tower`, `swing_carousel`), and `rivers.json`, which `pipeline/rivers.py DIR` makes from `lazy` (lazy rivers around Orlando). Tracks get room where they cross; `live.js` then takes away or lowers buildings and trees in the way of a track, or lifts the track over a big building. Antarctica and the inside of Greenland are always white (`icy` in `index.html`)
- Seaside neighborhood (`viewer/ph/baja.glb`, Baja California, Mexico): 610 of Esri's free drone photos, COLMAP and OpenMVS, then `objraw.py`, `lighter.py` and `glb.py` (`half.py` thins the depth maps when joining them needs too much memory)
- Airport Control Tower (`viewer/ph/buchanan.glb`, Concord, California): made from Esri's free drone photos with COLMAP and OpenMVS, then `pipeline/photos/fromobj.py` and `glb.py`

Airports everywhere get painted runways, taxiways, control towers, parked planes with jet bridges, and service vehicles that drive around them. *Layers > Planes and airport vehicles* also shows planes landing and taking off, and flights around the globe. These are examples, and the credit line says so. Real flights are an option, *Layers > Live flights*, off at first. They need a small free relay: [relay/README.md](relay/README.md).

*Layers > Snowy mountains* paints high mountains white. It is an estimate from height, latitude and the time of year, not a measurement. *Layers > 3D weather* draws clouds, rain and snow in 3D where the NOAA forecast has them now, and can fly to a place where it rains or snows. When it snows, towns turn white and the cars stop; when it rains, fewer people are out and they carry umbrellas. The menu can also pretend rain, a storm or snow, and says so. *Layers > Planes and satellites at real size* draws them at their true size; dots show where the small ones are.

*Play together* lets up to 8 people walk the same streets with a game ID (`viewer/together.js`). `fast-room.js` joins each game over two roads at once: straight from browser to browser with PeerJS (`peer-room.js`, quick) and through a small relay on the makers' website (`site-room.js`, works in every network). Whoever has the ID is in. Open games (`open.js`) never show their ID: visitors ask, and get it locked to their own key after a yes. There are no typed names. The chat only has ready-made words (`SAY` in `together.js`): what is sent is a number, so nobody can type, and a player can be muted.

*Layers > Time* shows the towns at any hour: the real place of the sun, sunset, street lamps, lit windows and stars. Which windows are lit is made up. *Layers > Blur your house* hides a place behind coarse blocks. It is saved in the visitor's own browser, so others still see the place; places in `viewer/blur.json` (`{"places": [{"y": 0, "x": 0, "r": 20}]}`) are blurred for everyone, but that file is public. The same panel can blur prisons, military places and nuclear plants, found with OpenStreetMap's Overpass service when switched on.

**Traffic.** Cars drive on the correct side, follow one-way streets and speed limits, and their number follows the hour. Finland is live (road counters, minutes old). Norway uses the counts of the same hour last week. Paris uses its own counters (typical week). Everywhere else it is a typical day at the local time, because no free live source covers the whole world.

**Space.** Zoom out to see about 230 satellites where they are now (orbits from CelesTrak), and follow the Space Station, Hubble or any other. *Layers > Upcoming rockets* lists the next launches (Launch Library 2, The Space Devs), with each rocket on its pad at real size. When a rocket really launches, *Watch* shows the flight in real time: lift-off, stage separation, nose cone, booster landing and orbit. It follows the published launch time and a typical flight of that rocket family; it is not data from the rocket.

**Flags, border and war models.** A few flagpoles at real size (at most three in a town) carry the flag of the country. The Washington Monument has its ring of 50, and a real-size Liberty Bell stands outdoors in Philadelphia with 13 (our own idea: the real bell hangs inside the hall beside it). Guards on the South Korean side of the border, and tanks and aircraft in countries at war (`wars.json`), are **made up**: random places on every visit, no real positions, numbers or markings. They are life size, so they only show in the 3D places; a button in the country view takes you to them.

**Scanned houses, shelters and trees.** Four buildings and four trees made from drone photos stand in the live towns (`viewer/aerial_homes.js`, `viewer/aerial_trees.js`; the light versions are made by `pipeline/aerial2.mjs`). In the USA and Canada a house takes the place of a mapped one when its outline has the same size and shape, at the mapped spot and turned the same way; a picnic shelter does so worldwide in parks. So the outline and the place are real, but the roof, walls and windows belong to another house. About one in three round trees has a crown shaped and coloured after a scanned tree.

**Inside buildings.** In street view, look at a building and keep walking: you glitch through the wall into its rooms. A tap on the building or *Go inside* does the same (`viewer/rooms.js`, opened by `viewer/inside.js`). There are 16 kinds: houses, flats, shops, supermarkets, offices, hotels, schools, hospitals, churches, mosques, other houses of prayer, stations, warehouses, garages, barns and sports halls. What the map knows is real: the kind and name of the building, its size and height, and the view from the windows, which is the town itself drawn from just outside that wall. Where the map does not say what a building is, its size decides. The rooms and furniture are made up, and the screen says so; the same building always gets the same rooms. Military buildings and prisons have no rooms.

**Your own photos.** *Layers > Your photos and 3D models* adds a photo, a 360 photo or a GLB model, from a file or straight from the phone's camera. Every item needs the coordinates of the filmed area: from the photo's GPS, *Find my location*, a saved place, or typed in. A flat photo turns into a 3D scene by itself (`depth.js`, a small AI model that runs in the browser); it shows only the side the camera saw. Tick *This is an inside photo* for a room: it is not shown outdoors, and *Step inside* opens it. Photos, saved places and location stay in the visitor's browser and are never uploaded. For a full model you can walk around, use many photos and a free photogrammetry program such as Meshroom, COLMAP or RealityScan, and save it as GLB.

**Community photos.** Visitors can share a photo with everyone, but only after the owner approves it, and a face only shows with that person's permission. It is off until you set up the free service in `community/`.

No account of any kind is needed to use the map.

Trees stand where the map has them and where the satellite or aerial photo shows green crowns.

Open it: https://gomleksiz.github.io/open-earth-3d/

## Add it to your project

Open *Layers*, press *Add to your project* in the viewer to copy a snippet for the place you are looking at. Everything streams from the site; there is nothing to install.

Any web page:

```html
<iframe src="https://gomleksiz.github.io/open-earth-3d/viewer/?embed=1&town=germany" title="Open Earth 3D" width="100%" height="480" style="border:0" allowfullscreen loading="lazy"></iframe>
```

A three.js scene (1 unit is 1 metre, y is up):

```js
import * as THREE from 'three';
import { list, town, country, anywhere } from 'https://gomleksiz.github.io/open-earth-3d/viewer/stream.js';
scene.add((await town(THREE, 'germany')).group);
scene.add((await country(THREE, 'nepal', { tall: 3 })).group);
scene.add((await anywhere(THREE, -23.5505, -46.6333)).group); // every mapped building around any point
console.log(await list()); // every country and town
```

Links: `?town=ID`, `?country=ID`, `?town=ID&v=x,y,distance,turn,tilt`, `?country=ID&at=lat,lon,distance`, `?live=lat,lon`; add `embed=1` to hide the menus. For heavy traffic, copy the `viewer/` folder to your own server. Keep the credits in [LICENSE.md](LICENSE.md).

## Your own copy

Nothing you do in your game or page changes this project. Each visitor loads the scenery into their own page: move it, repaint it or delete parts of it, and only your version changes. The site has no way to save changes back to the original files.

Streamed places do get the updates made here. To edit the files themselves, or to keep a version that never changes, make your own copy:

1. Press [Fork](https://github.com/gomleksiz/open-earth-3d/fork) (free GitHub account), or [download everything](https://github.com/gomleksiz/open-earth-3d/archive/refs/heads/main.zip) (large) and put it on your own server.
2. In your fork, open *Settings*, *Pages*, choose *Deploy from a branch*, then `main` and `/ (root)`.
3. Your copy is at `https://YOUR-NAME.github.io/open-earth-3d/`. Use that address in place of the one in the examples above; the snippets in your copy's *Add to your project* panel already do.

Changes in a fork stay in the fork. They reach this project only if the owner accepts a pull request.

## Files

- `index.html` the home screen with its slideshow (pictures in `home/`), `browse.html` the list of places to use in a project
- `viewer/` serve this folder with any web server (`python3 -m http.server`) and open it
- [`models/`](https://github.com/gomleksiz/open-earth-3d/tree/models/models) (on the branch `models`, so the website stays small) GLB files in metres, y up; open in Blender, Unity, Unreal or Godot. Buildings for the first nine tiles, vehicles, signs, houses and trains; trees for Civic Center only (run `glb.py <outdir> trees` for the rest)
- `models/vehicles/` cars, emergency vehicles, trucks, a motorcycle, a motor boat, five ships (`vessels.glb`: cruise ship, research catamaran, survey boat, fishing boat, submarine; built by `pipeline/ships.py`) and a person; `pipeline/people.mjs` builds the newer ones
- `pipeline/` the code that builds everything from public data
- `tests/` browser checks (Playwright)

## City tiles

Every tile is 460 x 460 m in one shared street grid, turned 9 degrees. Tile `0_0` is Civic Center; the first number counts tiles east, the second north. All models use the same origin (37.7793, -122.4184; zero height 19.303 m), so tiles line up when loaded together.

Run from a work folder that holds `code/` (a copy of `pipeline/`), `sf/`, `site/` and `model/`. A second area gets its own work folder with an `area.json` (see `area.py`: photo centre, lidar sets, colour, landmarks to leave out) and a `tiles.txt`:

1. `fetchtile.py i j` for each tile, and `fetchtile.py relief`: lidar from USGS 3DEP `CA_SanFrancisco_1_B23` (2023), and `ARRA-CA_GoldenGate_2010` north of the bridge. `merge.py` joins two scans, keeping the newer where it exists
2. `one.sh i_j`: buildings, trees and ground for one tile (about 20 s)
3. `naip.py`: aerial photo. `sea.py`: even sea colour, for coasts. `srblocks.py run -1`: sharpens 4x the photo blocks that the tiles use (needs PyTorch and Real-ESRGAN x4plus weights); run step 4 once before it, so it knows which blocks, and again after
4. `fin.sh i_j`: colour and packing; then `assemble.py`, `relief.py`
5. `glb.py <outdir> [trees]` inside `tiles/i_j`: GLB export

To cover more ground, add tiles; the photo area must cover them.
`first-tile/` keeps the older single-tile scripts, including the one that measured how far roofs lean in the photo.

Landmarks: `sites.py` lists position and facing (facings are approximate); `s2sites.py` fetches ground imagery; `opt.mjs` compresses models; `packsites.py` writes the viewer files.

## Country maps

215 countries, states and territories as real 3D relief on the globe.
Heights come from hand-made relief models (3 to 6 km between points on the larger maps), checked against the Copernicus DEM. Small countries use the Copernicus DEM, which is finer there. Far islands that belong to a country may fall outside its map. In Antarctica the model holds the rock under the ice, so the ice surface comes from the Copernicus DEM and the colour from NASA.
The model smooths sharp summits, so famous peaks are raised to their known height. Mountains are drawn 3 times taller by default; a switch shows the real height.
## Search

Coordinates work in any common form (`37.77, -122.42`, `37°46'29"N 122°25'10"W`, a map link). Street addresses for all of San Francisco, Sitka, Key West and Kitty Hawk are stored with the page (`pipeline/addresses/`). For the rest of the world the page offers a lookup in OpenStreetMap through Photon, and only sends the text when someone picks it.

## Building the country maps

`pipeline/land_fetch.py` gets colours and heights, `land_make.py` builds a map, `land_list.py` writes the menu (the first nine). `pipeline/world/` does the rest: `fit.py` places a relief model on the map by its border, `make.py` builds it, `south_h.py` and `south.py` do Antarctica, `list.py` writes the menu, `peaks.py` runs last.
`pipeline/world-towns/`: `ovt.py bld`, `centre.py`, then `ras.py`, `ovt.py road|water|use`, `run.sh` and `list.py`.

## What is measured and what is estimated

Measured: ground, roof shapes, building outlines and heights, tree positions and crown shapes (lidar, 2023; parts of the Marin side 2010); ground and roof colour (USDA NAIP photo, 18 May 2022).
Estimated: sea colour around the Golden Gate (sun glare in the photo is replaced), windows (viewer only), wall colour, leaves, branches, and the finest texture, which AI sharpening adds.

## Roadmap

San Francisco, California, USA, North America, world.
