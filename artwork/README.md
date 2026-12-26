Scripts behind the images in `public/`. They are not part of the site build, and paths in them point at the scratch folder they ran in.

- `magnet.py`, `kit.py`: shapes and paint (Blender as a Python module: `pip install bpy==4.5.18`, Python 3.11)
- `world.py`, `spain.py`: one function or file per country. `python world.py japan out 760 32` renders one magnet.
- `map.mjs`, `rast.cjs`: the world map
- `export.py`: site-size magnets, white-edged stickers and the stamp shape
