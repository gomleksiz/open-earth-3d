# Open Earth 3D

A free 3D globe. Detailed so far: central San Francisco (nine tiles, 1.38 x 1.38 km around Civic Center) and 34 landmarks around the world.

- `viewer/` serve this folder with any web server (`python3 -m http.server`) and open it
- `models/` GLB files in metres, y up; open in Blender, Unity, Unreal or Godot. Buildings for all nine tiles; trees for Civic Center only (run `glb.py <outdir> trees` for the rest)
- `pipeline/` the code that builds everything from public data
- `tests/` browser checks (Playwright)

## City tiles

Every tile is 460 x 460 m in one shared street grid, turned 9 degrees. Tile `0_0` is Civic Center; the first number counts tiles east, the second north. All models use the same origin (37.7793, -122.4184; zero height 19.303 m), so tiles line up when loaded together.

Run from a work folder that holds `code/` (a copy of `pipeline/`), `sf/`, `site/` and `model/`:

1. `fetchtile.py i j` for each tile, and `fetchtile.py relief`: lidar from USGS 3DEP `CA_SanFrancisco_1_B23`
2. `one.sh i_j`: buildings, trees and ground for one tile (about 20 s)
3. `naip.py`, `srcity.py`: aerial photo, sharpened 4x (needs PyTorch and Real-ESRGAN x4plus weights)
4. `fin.sh i_j`: colour and packing; then `assemble.py`, `relief.py`
5. `glb.py <outdir> [trees]` inside `tiles/i_j`: GLB export

To cover more ground, add tiles and set `RING` to the new outer tile number for `build3.py`; the photo area in `srcity.py` and `color.py` must grow with it.
`first-tile/` keeps the older single-tile scripts, including the one that measured how far roofs lean in the photo.

Landmarks: `sites.py` lists position and facing (facings are approximate); `s2sites.py` fetches ground imagery; `opt.mjs` compresses models; `packsites.py` writes the viewer files.

## What is measured and what is estimated

Measured: ground, roof shapes, building outlines and heights, tree positions and crown shapes (lidar, 2023); ground and roof colour (USDA NAIP photo, 18 May 2022).
Estimated: windows (viewer only), wall colour, leaves, branches, and the finest texture, which AI sharpening adds.

## Roadmap

San Francisco, California, USA, North America, world.
