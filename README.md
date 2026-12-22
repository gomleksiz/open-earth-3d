# Open Earth 3D

First tile: San Francisco Civic Center, 460 x 460 m, from USGS 3DEP lidar (`CA_SanFrancisco_1_B23`).

- `models/` GLB files in metres, y up; open in Blender, Unity, Unreal or Godot
- `viewer/` serve the folder with any web server (`python3 -m http.server`)
- `pipeline/` run from a work folder containing `code/`, `sf/`, `site/`, `model/`; order:
  `fetch` (CA_SanFrancisco_1_B23 37.7793 -122.4184 330 sf/p.npy), `raster`, `build1`, `build2`, `build3`, `pack`, `glb <out>`;
  imagery: `s2`, `sr sf/s2.png sf/s2sr.png` (needs PyTorch and Real-ESRGAN x4plus weights), `wide`, `patch`

Measured: ground, roof shapes, building outlines and heights, tree positions and crown shapes.
Estimated: windows (viewer only), leaves, branches, wall colour, AI-sharpened satellite texture.
Ground and roof colour: USDA NAIP aerial photo, 18 May 2022, corrected for roof lean using measured heights.

Order for colour: `naip`, `grade`, `lean`, `sr`, `color`, `regrade`, then `pack` and `glb`.
Landmarks: `sites.py` lists position and facing (facings are approximate); `s2sites` fetches ground imagery; `opt.mjs` compresses models; `packsites` writes the viewer files.

Roadmap: San Francisco, California, USA, North America, world.
